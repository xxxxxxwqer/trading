"""Automated Stage-2 Quantitative Audit Gate for the Virtual Automated Hedge Fund.

Runs deterministic mechanical checks BEFORE any strategy or config change is handed to a
Red-Team AI Auditor (Antigravity alternate model or Claude Code):
  1. FAIL-CLOSED SHA-256 lock check: locked files must match the state hashes AND the JSON manifest of the
     newest annotated `fund-lock-*` / `fund-lev-lock-*` tag (missing, unreadable or lightweight tag = FAIL;
     optional `--remote origin` also requires the tag object to be identical on the remote).
  2. Config & CIO Risk Guardrail sanity check (budgets <= 1.0, RESEARCH pods == 0%, cost >= 3bp, DD throttle valid).
  3. Static AST / Regex Look-Ahead & Live-Order Safety scan across hedge-fund/src and hedge-fund/quantconnect.
  4. Pure-Python unit test runner, split into Core (`audit`) and Track #2 (`lev-audit`) suites.
  5. Optional Satellite Deployment Gate evaluation + persistent trials.jsonl logger (prevents p-hacking).
  6. Emits `hedge-fund/audit/LATEST_AUDIT_PACKET.md` ready for instant Red-Team review.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
import unittest
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .engine import (
    DEFAULT_CONFIG_PATH,
    DEFAULT_STATE_PATH,
    HEDGE_FUND_ROOT,
    LOCKED_RELATIVE_PATHS,
    compute_strategy_hashes,
    load_config,
    load_state,
    reconcile_ledger_history,
    verify_strategy_integrity,
)
from .leveraged_engine import (
    DEFAULT_LEV_STATE_PATH,
    LEVERAGED_LOCKED_RELATIVE_PATHS,
    compute_leveraged_hashes,
    load_leveraged_state,
    reconcile_leveraged_ledger,
    verify_leveraged_integrity,
)

AUDIT_DIR = HEDGE_FUND_ROOT / "audit"
TRIALS_LOG_PATH = AUDIT_DIR / "trials.jsonl"
LATEST_PACKET_PATH = AUDIT_DIR / "LATEST_AUDIT_PACKET.md"

# Track #2 tests run only in `lev-audit` so a Track #2 regression can never block the Core daily run.
TRACK2_TEST_FILES = ("test_leveraged_fund.py", "test_letf_guards.py", "test_leveraged_lock_tag.py")


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


@dataclass
class SatelliteGateResult:
    trial_name: str
    passed: bool
    checks: List[CheckResult] = field(default_factory=list)
    total_trials_logged: int = 0


def check_config_guardrails(cfg: Dict[str, Any]) -> CheckResult:
    issues: List[str] = []
    pods = cfg.get("pods") or {}
    active_sum = 0.0
    for pid, meta in pods.items():
        status = str(meta.get("status", "")).upper()
        bud = float(meta.get("budget", 0.0))
        if status == "RESEARCH" and abs(bud) > 1e-9:
            issues.append(f"RESEARCH pod '{pid}' must have budget=0.0 (found {bud})")
        if status == "ACTIVE":
            if bud < 0:
                issues.append(f"ACTIVE pod '{pid}' has negative budget {bud}")
            active_sum += bud
    if active_sum <= 0.0 or active_sum > 1.0 + 1e-6:
        issues.append(f"Sum of ACTIVE pod budgets must be in (0, 1.0] (found {active_sum:.4f})")

    cost_bps = float(cfg.get("cost_bps_per_side", 0.0))
    if cost_bps < 3.0:
        issues.append(f"cost_bps_per_side={cost_bps} < 3.0bp minimum realistic friction floor")

    cio = cfg.get("cio") or {}
    w_th = float(cio.get("dd_warn_threshold", 0.0))
    h_th = float(cio.get("dd_hard_threshold", 0.0))
    if not (h_th < w_th < 0.0):
        issues.append(f"Invalid DD thresholds: hard={h_th}, warn={w_th} (need hard < warn < 0)")
    max_single = float(cio.get("max_single_asset_weight", 1.0))
    if max_single > 0.40:
        issues.append(f"max_single_asset_weight={max_single} exceeds 0.40 concentration guardrail")

    if issues:
        return CheckResult("Config & CIO Guardrails", False, "; ".join(issues))
    return CheckResult(
        "Config & CIO Guardrails",
        True,
        f"active_budget={active_sum:.2f}, RESEARCH pods locked at 0%, cost={cost_bps:.1f}bp, DD={w_th*100:.0f}%/{h_th*100:.0f}%",
    )


def scan_code_safety_and_lookahead(root: Path = HEDGE_FUND_ROOT) -> CheckResult:
    """Scan Python strategy files for obvious look-ahead bugs, live real-money URLs, or leaked keys."""
    scan_dirs = [root / "src", root / "quantconnect", root / "lean_fund" / "pods"]
    patterns: List[Tuple[str, str]] = [
        (r"\.shift\(\s*-\d+", "Potential negative-shift look-ahead (.shift(-k))"),
        (r"https://api\.alpaca\.markets(?!.*paper)", "Non-paper live Alpaca endpoint forbidden"),
        (r"AIza[0-9A-Za-z\-_]{30,}", "Possible hardcoded Google API key"),
        (r"sk-ant-[0-9A-Za-z\-_]{20,}", "Possible hardcoded Anthropic API key"),
        (r"PK[A-Z0-9]{18,}", "Possible hardcoded Alpaca key"),
    ]
    findings: List[str] = []
    files_scanned = 0
    for sdir in scan_dirs:
        if not sdir.exists():
            continue
        for py_file in sorted(sdir.rglob("*.py")):
            if py_file.name == "audit.py":
                continue
            files_scanned += 1
            text = py_file.read_text(encoding="utf-8", errors="ignore")
            for lineno, line in enumerate(text.splitlines(), 1):
                stripped = line.strip()
                if stripped.startswith("#"):
                    continue
                for pat, msg in patterns:
                    if re.search(pat, line):
                        rel = py_file.relative_to(root)
                        findings.append(f"{rel}:{lineno} -> {msg}")

    if findings:
        return CheckResult("Static Look-Ahead & Safety Scan", False, "; ".join(findings[:8]))
    return CheckResult("Static Look-Ahead & Safety Scan", True, f"Scanned {files_scanned} Python files — 0 violations")


CORE_LOCK_TAG_PREFIX = "fund-lock-"
LEV_LOCK_TAG_PREFIX = "fund-lev-lock-"


@dataclass
class LockTag:
    """Parsed immutable lock tag. `error` is set whenever the manifest could not be trusted (fail-closed)."""

    name: Optional[str]
    manifest: Optional[Dict[str, str]]
    commit: Optional[str]
    error: Optional[str] = None

    @property
    def ok(self) -> bool:
        return self.error is None and bool(self.manifest)


def _run_git(repo_root: Path, args: List[str], timeout: float = 20.0) -> Tuple[int, str, str]:
    """Run git and decode its output as UTF-8 explicitly.

    Never rely on `text=True`: on Korean Windows the locale code page is cp949, which cannot decode the
    UTF-8 em dash inside the lock tag messages and used to make the lock check silently pass.
    """
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(repo_root),
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return 127, "", f"{type(exc).__name__}: {exc}"
    return (
        proc.returncode,
        proc.stdout.decode("utf-8", errors="replace"),
        proc.stderr.decode("utf-8", errors="replace"),
    )


def read_lock_tag(repo_root: Path, prefix: str) -> LockTag:
    """Read the JSON hash manifest from the newest annotated `<prefix>*` tag. Any doubt -> LockTag.error."""
    rc, out, err = _run_git(repo_root, ["tag", "-l", f"{prefix}*", "--sort=-v:refname"])
    if rc != 0:
        return LockTag(None, None, None, f"git tag listing failed (rc={rc}): {err.strip()[:160]}")
    tags = [t.strip() for t in out.splitlines() if t.strip()]
    if not tags:
        return LockTag(
            None, None, None,
            f"no '{prefix}*' git tag in this checkout (run `git fetch --tags`, or push the lock tag to origin)",
        )
    name = tags[0]

    rc, out, err = _run_git(repo_root, ["cat-file", "-t", f"refs/tags/{name}"])
    if rc != 0 or out.strip() != "tag":
        kind = out.strip() or err.strip()[:80]
        return LockTag(name, None, None, f"'{name}' is not an annotated tag object (type={kind})")

    rc, body, err = _run_git(repo_root, ["for-each-ref", "--format=%(contents)", f"refs/tags/{name}"])
    if rc != 0:
        return LockTag(name, None, None, f"cannot read message of '{name}' (rc={rc}): {err.strip()[:160]}")
    m = re.search(r"(\{.*\})", body, re.S)
    if not m:
        return LockTag(name, None, None, f"'{name}' message has no JSON hash manifest")
    try:
        manifest = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        return LockTag(name, None, None, f"'{name}' manifest is not valid JSON: {exc}")
    if (
        not isinstance(manifest, dict)
        or not manifest
        or not all(isinstance(k, str) and isinstance(v, str) for k, v in manifest.items())
    ):
        return LockTag(name, None, None, f"'{name}' manifest must be a non-empty {{file: hash}} map")

    # No ancestry requirement: `git pull --rebase` before the first push rewrites the tagged commit, and the
    # manifest (not the commit id) is what binds the locked files. Forged local tags are caught by --remote.
    rc, out, err = _run_git(repo_root, ["rev-parse", f"refs/tags/{name}^{{commit}}"])
    commit = out.strip()
    if rc != 0 or not commit:
        return LockTag(name, None, None, f"cannot resolve commit of '{name}': {err.strip()[:160]}")
    return LockTag(name, manifest, commit)


def verify_lock_tag_on_remote(repo_root: Path, tag_name: str, remote: str = "origin") -> Tuple[bool, str]:
    """Require the local lock tag object to exist, byte-identical, on `remote` (defeats forged local tags)."""
    rc, local_obj, err = _run_git(repo_root, ["rev-parse", f"refs/tags/{tag_name}"])
    if rc != 0:
        return False, f"cannot resolve local tag '{tag_name}': {err.strip()[:160]}"
    rc, out, err = _run_git(repo_root, ["ls-remote", "--tags", remote, f"refs/tags/{tag_name}"], timeout=60.0)
    if rc != 0:
        return False, f"`git ls-remote --tags {remote}` failed (rc={rc}): {err.strip()[:160]}"
    remote_obj = None
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == f"refs/tags/{tag_name}":
            remote_obj = parts[0]
    if remote_obj is None:
        return False, f"'{tag_name}' does not exist on remote '{remote}' (unpublished or forged local tag)"
    if remote_obj != local_obj.strip():
        return False, f"'{tag_name}' differs from remote '{remote}' ({local_obj.strip()[:8]} vs {remote_obj[:8]})"
    return True, f"identical on remote '{remote}'"


def _check_files_against_lock_tag(
    check_name: str,
    current: Dict[str, str],
    expected_files: Tuple[str, ...],
    state: Optional[Dict[str, Any]],
    state_ok: bool,
    prefix: str,
    repo_root: Path,
    expected_tag_hashes: Optional[Dict[str, str]],
    remote: Optional[str],
) -> CheckResult:
    """Fail-closed lock check: files == state hashes AND files == immutable annotated tag manifest."""
    missing = [rel for rel in expected_files if rel not in current]
    if missing:
        return CheckResult(check_name, False, f"Locked files missing from disk: {missing}")
    n = len(expected_files)

    if state is not None:
        if not state.get("strategy_hashes"):
            return CheckResult(check_name, False, "State file has no strategy_hashes (cannot verify lock)")
        if not state_ok:
            return CheckResult(check_name, False, f"State lock mismatch! Current={current}")
        state_detail = "state"
    else:
        state_detail = "no state file yet"

    if expected_tag_hashes is not None:
        tag = LockTag("injected-tag", dict(expected_tag_hashes), None)
    else:
        tag = read_lock_tag(repo_root, prefix)
    if not tag.ok:
        return CheckResult(check_name, False, f"FAIL-CLOSED: immutable lock tag not verified -> {tag.error}")

    mismatches = sorted(k for k, v in current.items() if tag.manifest.get(k) != v)  # type: ignore[union-attr]
    if mismatches:
        return CheckResult(check_name, False, f"Locked files differ from immutable git tag '{tag.name}': {mismatches}")

    remote_detail = ""
    if remote and expected_tag_hashes is None:
        ok_remote, msg = verify_lock_tag_on_remote(repo_root, str(tag.name), remote)
        if not ok_remote:
            return CheckResult(check_name, False, f"FAIL-CLOSED: {msg}")
        remote_detail = f", {msg}"

    commit_detail = f" @ {tag.commit[:8]}" if tag.commit else ""
    return CheckResult(
        check_name,
        True,
        f"{n}/{n} locked files match {state_detail} AND annotated git tag '{tag.name}'{commit_detail}{remote_detail}",
    )


def check_locks(
    state_path: Path = DEFAULT_STATE_PATH,
    root: Path = HEDGE_FUND_ROOT,
    expected_tag_hashes: Optional[Dict[str, str]] = None,
    remote: Optional[str] = None,
) -> CheckResult:
    """Core v1.2 lock: 4 files vs state AND newest annotated `fund-lock-*` tag (missing/unreadable tag = FAIL)."""
    st = load_state(state_path)
    if st is not None:
        ok_state, current = verify_strategy_integrity(st, root=root)
    else:
        ok_state, current = True, compute_strategy_hashes(root)
    return _check_files_against_lock_tag(
        "SHA-256 Strategy Lock",
        current,
        LOCKED_RELATIVE_PATHS,
        st,
        ok_state,
        CORE_LOCK_TAG_PREFIX,
        root.parent,
        expected_tag_hashes,
        remote,
    )


def check_leveraged_locks(
    state_path: Path = DEFAULT_LEV_STATE_PATH,
    root: Path = HEDGE_FUND_ROOT,
    expected_tag_hashes: Optional[Dict[str, str]] = None,
    remote: Optional[str] = None,
) -> CheckResult:
    """Track #2 lock: 3 files vs leveraged state AND newest annotated `fund-lev-lock-*` tag (fail-closed)."""
    st = load_leveraged_state(state_path)
    if st is not None:
        ok_state, current = verify_leveraged_integrity(st, root=root)
    else:
        ok_state, current = True, compute_leveraged_hashes(root)
    return _check_files_against_lock_tag(
        "Track #2 SHA-256 Lock",
        current,
        LEVERAGED_LOCKED_RELATIVE_PATHS,
        st,
        ok_state,
        LEV_LOCK_TAG_PREFIX,
        root.parent,
        expected_tag_hashes,
        remote,
    )


def check_ledger_reconciliation(state_path: Path = DEFAULT_STATE_PATH) -> CheckResult:
    st = load_state(state_path)
    if st is None:
        return CheckResult("Ledger NAV Reconciliation", True, "No live state file yet")
    ok, msg = reconcile_ledger_history(st)
    return CheckResult("Ledger NAV Reconciliation", ok, msg)


def check_leveraged_ledger(state_path: Path = DEFAULT_LEV_STATE_PATH) -> CheckResult:
    st = load_leveraged_state(state_path)
    if st is None:
        return CheckResult("Track #2 Ledger NAV Reconciliation", True, "No leveraged state file yet")
    ok, msg = reconcile_leveraged_ledger(st)
    return CheckResult("Track #2 Ledger NAV Reconciliation", ok, msg)


def run_unit_test_suites(
    root: Path = HEDGE_FUND_ROOT,
    include: Optional[Tuple[str, ...]] = None,
    exclude: Tuple[str, ...] = (),
    label: str = "Unit Tests",
) -> CheckResult:
    """Run test files under hedge-fund/tests and lean_fund/tests, filtered by exact file name."""
    test_dirs = [root / "tests", root / "lean_fund" / "tests"]
    total_run = 0
    failures: List[str] = []
    for tdir in test_dirs:
        if not tdir.exists():
            continue
        for test_file in sorted(tdir.glob("test_*.py")):
            if include is not None and test_file.name not in include:
                continue
            if test_file.name in exclude:
                continue
            suite = unittest.TestLoader().discover(start_dir=str(tdir), pattern=test_file.name)
            result = unittest.TestResult()
            suite.run(result)
            total_run += result.testsRun
            for test, tb in result.failures + result.errors:
                failures.append(f"{test.id()}: {tb.splitlines()[-1] if tb else 'error'}")

    if failures:
        return CheckResult(label, False, f"{len(failures)} failed / {total_run} run: {'; '.join(failures[:3])}")
    if total_run == 0:
        return CheckResult(label, False, "0 tests discovered (fail-closed)")
    return CheckResult(label, True, f"{total_run}/{total_run} tests passed cleanly")


def evaluate_satellite_gate(
    trial_name: str,
    sat_sharpe: float,
    core_sharpe: float,
    blended_sharpe: float,
    sat_mdd_pct: float,
    turnover_x: float,
    trading_days: int,
    notes: str = "",
    record_trial: bool = False,
    trials_path: Path = TRIALS_LOG_PATH,
) -> SatelliteGateResult:
    """Enforce strict Deployment Gate for promoting a RESEARCH satellite pod to ACTIVE."""
    checks = [
        CheckResult("GATE 1: Satellite Net Sharpe >= 0.50", sat_sharpe >= 0.50, f"got {sat_sharpe:+.2f}"),
        CheckResult(
            "GATE 2: Blended Sharpe > Core-Only Sharpe",
            blended_sharpe > core_sharpe,
            f"blended {blended_sharpe:+.2f} vs core {core_sharpe:+.2f} ({blended_sharpe - core_sharpe:+.2f})",
        ),
        CheckResult("GATE 3: Satellite Max DD >= -25.0%", sat_mdd_pct >= -25.0, f"got {sat_mdd_pct:.2f}%"),
        CheckResult("GATE 4: Annual Turnover <= 15.0x/yr", turnover_x <= 15.0, f"got {turnover_x:.2f}x/yr"),
        CheckResult("GATE 5: Sample Length >= 1,000 trading days (~4y)", trading_days >= 1000, f"got {trading_days} days"),
    ]
    passed = all(c.passed for c in checks)

    prior_count = 0
    if trials_path.exists():
        prior_count = sum(1 for ln in trials_path.read_text(encoding="utf-8").splitlines() if ln.strip())

    if record_trial:
        trials_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "trial_number": prior_count + 1,
            "trial_name": trial_name,
            "sat_sharpe": round(sat_sharpe, 3),
            "core_sharpe": round(core_sharpe, 3),
            "blended_sharpe": round(blended_sharpe, 3),
            "sat_mdd_pct": round(sat_mdd_pct, 2),
            "turnover_x": round(turnover_x, 2),
            "trading_days": int(trading_days),
            "passed": passed,
            "notes": notes,
        }
        with trials_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        prior_count += 1

    return SatelliteGateResult(
        trial_name=trial_name,
        passed=passed,
        checks=checks,
        total_trials_logged=prior_count,
    )


def _git_diff_stat(repo_root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "status", "--short"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        out = (proc.stdout or "").strip()
        return out if out else "(clean working tree)"
    except Exception:
        return "(git unavailable)"


def run_full_audit(
    config_path: Path = DEFAULT_CONFIG_PATH,
    state_path: Path = DEFAULT_STATE_PATH,
    root: Path = HEDGE_FUND_ROOT,
    write_packet: bool = True,
    sat_gate: Optional[SatelliteGateResult] = None,
    remote: Optional[str] = None,
) -> Tuple[bool, List[CheckResult], Optional[Path]]:
    cfg = load_config(config_path)
    checks = [
        check_locks(state_path=state_path, root=root, remote=remote),
        check_ledger_reconciliation(state_path=state_path),
        check_config_guardrails(cfg),
        scan_code_safety_and_lookahead(root=root),
        run_unit_test_suites(root=root, exclude=TRACK2_TEST_FILES, label="Core Unit Tests"),
    ]
    all_ok = all(c.passed for c in checks) and (sat_gate.passed if sat_gate is not None else True)

    packet_path: Optional[Path] = None
    if write_packet:
        AUDIT_DIR.mkdir(parents=True, exist_ok=True)
        now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        trials_cnt = 0
        if TRIALS_LOG_PATH.exists():
            trials_cnt = sum(1 for ln in TRIALS_LOG_PATH.read_text(encoding="utf-8").splitlines() if ln.strip())

        lines = [
            "# Automated Quant Audit Packet (Stage 2 -> Stage 3 Red-Team Handoff)",
            "",
            f"- **Generated:** `{now_utc}`",
            f"- **Mechanical Gate Overall:** **{'PASS' if all_ok else 'FAIL'}**",
            f"- **Cumulative Logged Research Trials (`trials.jsonl`):** `{trials_cnt}`",
            "",
            "## 1. Stage 2 Automated Checks",
            "",
            "| Check | Status | Detail |",
            "| :--- | :---: | :--- |",
        ]
        for c in checks:
            lines.append(f"| {c.name} | **{'PASS' if c.passed else 'FAIL'}** | {c.detail} |")

        if sat_gate is not None:
            lines.extend(
                [
                    "",
                    f"## 2. Satellite Deployment Gate (`{sat_gate.trial_name}` — **{'PASS' if sat_gate.passed else 'FAIL'}**)",
                    "",
                    "| Gate Criterion | Status | Value |",
                    "| :--- | :---: | :--- |",
                ]
            )
            for gc in sat_gate.checks:
                lines.append(f"| {gc.name} | **{'PASS' if gc.passed else 'FAIL'}** | {gc.detail} |")

        st = load_state(state_path)
        if st:
            lines.extend(
                [
                    "",
                    "## 3. Live Virtual Fund Snapshot",
                    f"- Inception: `{st.get('inception_date')}` | Last Close: `{st.get('last_processed_date')}` | Days: `{st.get('trading_days_completed')}`",
                    f"- Virtual NAV: `${st.get('equity_usd', 0):,.2f}` vs SPY `${st.get('spy_equity_usd', 0):,.2f}` | Max DD: `{st.get('max_drawdown_pct')}%`",
                    f"- Regime: `{st.get('last_regime')}` | CIO Risk State: `{st.get('risk_state')}` (`{st.get('dd_scale')}x`)",
                    f"- Weights: `{json.dumps(st.get('current_weights', {}))}`",
                ]
            )

        lines.extend(
            [
                "",
                "## 4. Working Tree Status",
                "```text",
                _git_diff_stat(root.parent),
                "```",
                "",
                "## 5. Next Step -> Hand to Alternate AI Model (Red-Team Auditor)",
                "Pass this file + `hedge-fund/QUANT_AUDIT_PROTOCOL.md` to your alternate AI model (Antigravity model switch / `/boost` or Claude Code) to run the Reject-by-Default 6-point adversarial audit.",
            ]
        )
        LATEST_PACKET_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
        packet_path = LATEST_PACKET_PATH

    return all_ok, checks, packet_path


def run_leveraged_audit(
    state_path: Path = DEFAULT_LEV_STATE_PATH,
    root: Path = HEDGE_FUND_ROOT,
    remote: Optional[str] = None,
) -> Tuple[bool, List[CheckResult]]:
    """Track #2 Stage-2 gate, independent of the Core gate (its failures never block the Core daily run)."""
    checks = [
        check_leveraged_locks(state_path=state_path, root=root, remote=remote),
        check_leveraged_ledger(state_path=state_path),
        scan_code_safety_and_lookahead(root=root),
        run_unit_test_suites(root=root, include=TRACK2_TEST_FILES, label="Track #2 Unit Tests"),
    ]
    return all(c.passed for c in checks), checks
