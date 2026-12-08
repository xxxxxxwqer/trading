"""Automated Stage-2 Quantitative Audit Gate for the Virtual Automated Hedge Fund.

Runs deterministic mechanical checks BEFORE any strategy or config change is handed to a
Red-Team AI Auditor (Antigravity alternate model or Claude Code):
  1. SHA-256 Strategy Integrity Lock check (virtual fund core files).
  2. Config & CIO Risk Guardrail sanity check (budgets <= 1.0, RESEARCH pods == 0%, cost >= 3bp, DD throttle valid).
  3. Static AST / Regex Look-Ahead & Live-Order Safety scan across hedge-fund/src and hedge-fund/quantconnect.
  4. Full pure-Python unit test runner (hedge-fund/tests + hedge-fund/lean_fund/tests).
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
    compute_strategy_hashes,
    load_config,
    load_state,
    reconcile_ledger_history,
    verify_strategy_integrity,
)

AUDIT_DIR = HEDGE_FUND_ROOT / "audit"
TRIALS_LOG_PATH = AUDIT_DIR / "trials.jsonl"
LATEST_PACKET_PATH = AUDIT_DIR / "LATEST_AUDIT_PACKET.md"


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


def read_latest_git_lock_tag(repo_root: Path) -> Tuple[Optional[str], Optional[Dict[str, str]]]:
    """Read immutable SHA-256 lock manifest embedded in the latest annotated `fund-lock-*` git tag."""
    try:
        proc = subprocess.run(
            ["git", "tag", "-l", "fund-lock-*", "--sort=-v:refname"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        tags = [t.strip() for t in (proc.stdout or "").splitlines() if t.strip()]
        if not tags:
            return None, None
        latest = tags[0]
        body_proc = subprocess.run(
            ["git", "for-each-ref", "--format=%(contents)", f"refs/tags/{latest}"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        body = (body_proc.stdout or "").strip()
        m = re.search(r"(\{.*\})", body, re.S)
        if not m:
            return latest, None
        return latest, json.loads(m.group(1))
    except Exception:
        return None, None


def check_locks(
    state_path: Path = DEFAULT_STATE_PATH,
    root: Path = HEDGE_FUND_ROOT,
    expected_tag_hashes: Optional[Dict[str, str]] = None,
) -> CheckResult:
    st = load_state(state_path)
    if st is None:
        return CheckResult("SHA-256 Strategy Lock", True, "No live state file yet (pre-inception)")
    ok_state, hashes = verify_strategy_integrity(st, root=root)
    if not ok_state:
        return CheckResult("SHA-256 Strategy Lock", False, f"State lock mismatch! Current={hashes}")

    # Independent anti-self-signing check against latest immutable `fund-lock-*` annotated git tag
    tag_name = "injected-tag" if expected_tag_hashes is not None else None
    tag_hashes = expected_tag_hashes
    if tag_hashes is None:
        tag_name, tag_hashes = read_latest_git_lock_tag(root.parent)

    if tag_hashes is not None:
        mismatches = [k for k, v in hashes.items() if tag_hashes.get(k) != v]
        if mismatches:
            return CheckResult(
                "SHA-256 Strategy Lock",
                False,
                f"Locked files differ from immutable git tag '{tag_name}': {mismatches}",
            )
        return CheckResult(
            "SHA-256 Strategy Lock",
            True,
            f"{len(hashes)}/4 core files verified against state AND immutable git tag '{tag_name}'",
        )
    return CheckResult(
        "SHA-256 Strategy Lock",
        True,
        f"{len(hashes)}/4 core files match state (no fund-lock-* git tag yet)",
    )


def check_ledger_reconciliation(state_path: Path = DEFAULT_STATE_PATH) -> CheckResult:
    st = load_state(state_path)
    if st is None:
        return CheckResult("Ledger NAV Reconciliation", True, "No live state file yet")
    ok, msg = reconcile_ledger_history(st)
    return CheckResult("Ledger NAV Reconciliation", ok, msg)


def run_unit_test_suites(root: Path = HEDGE_FUND_ROOT) -> CheckResult:
    test_dirs = [root / "tests", root / "lean_fund" / "tests"]
    total_run = 0
    failures: List[str] = []
    for tdir in test_dirs:
        if not tdir.exists():
            continue
        loader = unittest.TestLoader()
        suite = loader.discover(start_dir=str(tdir), pattern="test_*.py")
        result = unittest.TestResult()
        suite.run(result)
        total_run += result.testsRun
        for test, tb in result.failures + result.errors:
            failures.append(f"{test.id()}: {tb.splitlines()[-1] if tb else 'error'}")

    if failures:
        return CheckResult("Unit Tests", False, f"{len(failures)} failed / {total_run} run: {'; '.join(failures[:3])}")
    return CheckResult("Unit Tests", True, f"{total_run}/{total_run} tests passed cleanly")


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
) -> Tuple[bool, List[CheckResult], Optional[Path]]:
    cfg = load_config(config_path)
    checks = [
        check_locks(state_path=state_path, root=root),
        check_ledger_reconciliation(state_path=state_path),
        check_config_guardrails(cfg),
        scan_code_safety_and_lookahead(root=root),
        run_unit_test_suites(root=root),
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
