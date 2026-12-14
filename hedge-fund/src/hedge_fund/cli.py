"""CLI entrypoint for the Virtual Automated Hedge Fund (`python -m hedge_fund <cmd>`)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict

from .audit import (
    check_leveraged_locks,
    check_locks,
    evaluate_satellite_gate,
    run_full_audit,
    run_leveraged_audit,
)
from .dashboard import build_fund_dashboard
from .data import BarsBySymbol, fetch_universe
from .leveraged_dashboard import build_leveraged_dashboard
from .leveraged_engine import (
    DEFAULT_LEV_CONFIG_PATH,
    DEFAULT_LEV_STATE_PATH,
    load_leveraged_config,
    load_leveraged_state,
    reconcile_leveraged_ledger,
    required_leveraged_symbols,
    run_leveraged_suite_backtest,
    save_leveraged_state,
    step_leveraged_fund,
    sync_leveraged_state_metadata,
)
from .letf_guards import pending_leveraged_dates, validate_letf_tracking
from .engine import (
    DEFAULT_CONFIG_PATH,
    DEFAULT_STATE_PATH,
    HEDGE_FUND_ROOT,
    load_config,
    load_state,
    reconcile_ledger_history,
    required_symbols,
    run_historical_backtest,
    save_state,
    step_live_fund,
)

REPO_ROOT = HEDGE_FUND_ROOT.parent
DEFAULT_DOCS_DIR = REPO_ROOT / "docs" / "fund"
DEFAULT_LEV_DOCS_DIR = DEFAULT_DOCS_DIR / "leveraged"


def _load_local_cache_bars(cache_dir: Path, universe: list[str]) -> BarsBySymbol:
    out: BarsBySymbol = {}
    for sym in universe:
        p = cache_dir / f"{sym}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing cache file {p}")
        rows = json.loads(p.read_text(encoding="utf-8"))
        out[sym] = {
            r["d"]: {
                "o": float(r["o"]),
                "h": float(r["h"]),
                "l": float(r["l"]),
                "c": float(r["c"]),
                "raw_c": float(r["c"]),
            }
            for r in rows
            if float(r["c"]) > 0
        }
    return out


def _harden_console_streams() -> None:
    """Never crash on non-ASCII output when stdout/stderr is a cp949 pipe on Korean Windows."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass


REMOTE_HELP = "Also require the lock tag to exist byte-identical on this git remote (e.g. origin); needs network"


def main() -> None:
    _harden_console_streams()
    parser = argparse.ArgumentParser(prog="hedge_fund", description="Virtual Multi-Asset Automated Hedge Fund CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_step = sub.add_parser("step", help="Fetch latest Yahoo daily bars, step virtual fund ledger, and rebuild docs/fund/")
    p_step.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_step.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)
    p_step.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS_DIR)
    p_step.add_argument("--cache-dir", type=Path, default=None, help="Optional offline Yahoo cache dir for local testing")
    p_step.add_argument("--allow-catchup", action="store_true", help="Explicitly replay >30 missed trading days chronologically")

    p_bt = sub.add_parser("backtest", help="Run exact same engine over multi-decade history and optionally store reference stats")
    p_bt.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_bt.add_argument("--start", default="2007-09-01")
    p_bt.add_argument("--cache-dir", type=Path, default=None)
    p_bt.add_argument("--save-ref-to-state", type=Path, default=None)

    p_ren = sub.add_parser("render", help="Rebuild docs/fund/ dashboard from existing state file (offline)")
    p_ren.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_ren.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)
    p_ren.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS_DIR)

    p_ver = sub.add_parser("verify", help="Verify Core SHA-256 lock (state + immutable git tag, fail-closed) and ledger NAV")
    p_ver.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)
    p_ver.add_argument("--remote", default=None, help=REMOTE_HELP)

    p_aud = sub.add_parser("audit", help="Run Stage-2 mechanical audit gate & emit Red-Team audit packet")
    p_aud.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_aud.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)
    p_aud.add_argument("--check-only", action="store_true", help="Run checks without overwriting LATEST_AUDIT_PACKET.md")
    p_aud.add_argument("--remote", default=None, help=REMOTE_HELP)
    p_aud.add_argument("--record-trial", action="store_true", help="Evaluate satellite gate & append to audit/trials.jsonl")
    p_aud.add_argument("--name", default="", help="Satellite trial identifier")
    p_aud.add_argument("--sat-sharpe", type=float, default=None)
    p_aud.add_argument("--core-sharpe", type=float, default=None)
    p_aud.add_argument("--blended-sharpe", type=float, default=None)
    p_aud.add_argument("--sat-mdd", type=float, default=-10.0)
    p_aud.add_argument("--turnover", type=float, default=5.0)
    p_aud.add_argument("--days", type=int, default=2000)
    p_aud.add_argument("--notes", default="")

    # Track #2 Leveraged 6-Sleeve Suite commands (100% isolated from Core v1.2)
    p_lstep = sub.add_parser("lev-step", help="Step Track #2 Leveraged 6-sleeve suite & rebuild docs/fund/leveraged/")
    p_lstep.add_argument("--config", type=Path, default=DEFAULT_LEV_CONFIG_PATH)
    p_lstep.add_argument("--state", type=Path, default=DEFAULT_LEV_STATE_PATH)
    p_lstep.add_argument("--core-state", type=Path, default=DEFAULT_STATE_PATH)
    p_lstep.add_argument("--docs-dir", type=Path, default=DEFAULT_LEV_DOCS_DIR)
    p_lstep.add_argument("--cache-dir", type=Path, default=None)
    p_lstep.add_argument("--allow-catchup", action="store_true")
    p_lstep.add_argument(
        "--ack-letf-residual",
        action="append",
        default=[],
        metavar="YYYY-MM-DD",
        help="Operator acknowledgement: skip the 2x/3x tracking-residual guard for this genuine extreme date",
    )
    p_lstep.add_argument(
        "--ack-price-anomaly",
        action="append",
        default=[],
        metavar="SYM:YYYY-MM-DD|LOW:SYM:YYYY-MM-DD",
        help="Scoped operator ack: 'SYM:YYYY-MM-DD' (open/close jump) or 'LOW:SYM:YYYY-MM-DD' (intraday low drop)",
    )
    p_lstep.add_argument(
        "--ack-reason",
        default="operator_verified",
        help="Audit reason persisted into state['operator_acks'] whenever an ack is exercised",
    )

    p_lmig = sub.add_parser(
        "lev-migrate",
        help="Sync config metadata (label, max_leverage, target_vol, backtest refs, optional lock hashes) into leveraged_state.json without altering ledger rows",
    )
    p_lmig.add_argument("--config", type=Path, default=DEFAULT_LEV_CONFIG_PATH)
    p_lmig.add_argument("--state", type=Path, default=DEFAULT_LEV_STATE_PATH)
    p_lmig.add_argument("--cache-dir", type=Path, default=None, help="Cache dir to refresh 16.5y backtest_reference_16_5y (required unless --keep-existing-refs)")
    p_lmig.add_argument("--keep-existing-refs", action="store_true", help="Explicitly keep existing backtest_reference_16_5y without --cache-dir")
    p_lmig.add_argument("--start", default="2010-06-01")
    p_lmig.add_argument("--refresh-hashes", action="store_true", help="Refresh strategy_hashes in state (use ONLY in atomic release commit before tagging)")

    p_lbt = sub.add_parser("lev-backtest", help="Run exact 6-sleeve leveraged suite backtest & optionally save ref")
    p_lbt.add_argument("--config", type=Path, default=DEFAULT_LEV_CONFIG_PATH)
    p_lbt.add_argument("--start", default="2010-06-01")
    p_lbt.add_argument("--cache-dir", type=Path, required=True)
    p_lbt.add_argument("--save-ref-to-state", type=Path, default=None)

    p_lren = sub.add_parser("lev-render", help="Rebuild docs/fund/leveraged/ comparison dashboard offline")
    p_lren.add_argument("--config", type=Path, default=DEFAULT_LEV_CONFIG_PATH)
    p_lren.add_argument("--state", type=Path, default=DEFAULT_LEV_STATE_PATH)
    p_lren.add_argument("--core-state", type=Path, default=DEFAULT_STATE_PATH)
    p_lren.add_argument("--docs-dir", type=Path, default=DEFAULT_LEV_DOCS_DIR)

    p_lver = sub.add_parser("lev-verify", help="Verify Track #2 SHA-256 lock, git tag (fail-closed), and 6-sleeve ledger NAV")
    p_lver.add_argument("--state", type=Path, default=DEFAULT_LEV_STATE_PATH)
    p_lver.add_argument("--remote", default=None, help=REMOTE_HELP)

    p_laud = sub.add_parser("lev-audit", help="Track #2 Stage-2 gate (lock tag, ledger, static scan, Track #2 tests)")
    p_laud.add_argument("--state", type=Path, default=DEFAULT_LEV_STATE_PATH)
    p_laud.add_argument("--remote", default=None, help=REMOTE_HELP)

    args = parser.parse_args()

    if args.cmd == "step":
        cfg = load_config(args.config)
        syms = required_symbols(cfg)
        bars = _load_local_cache_bars(args.cache_dir, syms) if args.cache_dir else fetch_universe(syms)
        existing = load_state(args.state)
        state, ran = step_live_fund(bars, cfg, state=existing, allow_catchup=args.allow_catchup)
        save_state(state, args.state)
        out_html = build_fund_dashboard(state, cfg, args.docs_dir)
        if ran:
            for r in ran:
                print(
                    f"[STEP] {r['date']} | NAV ${r['equity_usd']:,.2f} ({r['daily_ret_pct']:+.2f}% vs SPY {r['spy_daily_ret_pct']:+.2f}%) | "
                    f"Regime {r['regime']} | Risk {r['risk_state']} | Trades {r['trades_executed']}"
                )
        else:
            print(f"[NOOP] Already up to date through {state.get('last_processed_date')}; dashboard refreshed.")
        print(f"[DASH] Built {out_html}")

    elif args.cmd == "backtest":
        cfg = load_config(args.config)
        syms = required_symbols(cfg)
        if args.cache_dir:
            bars = _load_local_cache_bars(args.cache_dir, syms)
        else:
            from .data import fetch_symbol
            bars = {s: fetch_symbol(s, range_str="max") for s in syms}
        res = run_historical_backtest(bars, cfg, start_date=args.start)
        print(json.dumps(res, indent=2))
        if args.save_ref_to_state and args.save_ref_to_state.exists():
            st = load_state(args.save_ref_to_state)
            if st is not None:
                st["backtest_reference_22y"] = res
                save_state(st, args.save_ref_to_state)
                print(f"[SAVED] Stored 22y backtest reference into {args.save_ref_to_state}")

    elif args.cmd == "render":
        cfg = load_config(args.config)
        st = load_state(args.state)
        if st is None:
            raise SystemExit(f"No state file found at {args.state}")
        out_html = build_fund_dashboard(st, cfg, args.docs_dir)
        print(f"[DASH] Rebuilt {out_html}")

    elif args.cmd == "verify":
        st = load_state(args.state)
        if st is None:
            raise SystemExit(f"No state file found at {args.state}")
        lock = check_locks(state_path=args.state, remote=args.remote)
        ok_nav, nav_msg = reconcile_ledger_history(st)
        print(f"lock_ok={lock.passed} ({lock.detail}) ledger_ok={ok_nav} ({nav_msg})")
        if not lock.passed or not ok_nav:
            raise SystemExit(1)

    elif args.cmd == "audit":
        sat_gate = None
        if args.sat_sharpe is not None:
            if args.core_sharpe is None or args.blended_sharpe is None:
                raise SystemExit("--sat-sharpe requires --core-sharpe and --blended-sharpe")
            sat_gate = evaluate_satellite_gate(
                trial_name=args.name or "unnamed_satellite_trial",
                sat_sharpe=args.sat_sharpe,
                core_sharpe=args.core_sharpe,
                blended_sharpe=args.blended_sharpe,
                sat_mdd_pct=args.sat_mdd,
                turnover_x=args.turnover,
                trading_days=args.days,
                notes=args.notes,
                record_trial=args.record_trial,
            )
        all_ok, checks, packet_path = run_full_audit(
            config_path=args.config,
            state_path=args.state,
            write_packet=not args.check_only,
            sat_gate=sat_gate,
            remote=args.remote,
        )
        for c in checks:
            print(f"[{'PASS' if c.passed else 'FAIL'}] {c.name}: {c.detail}")
        if sat_gate is not None:
            print(f"\n--- Satellite Deployment Gate ({sat_gate.trial_name}) ---")
            for gc in sat_gate.checks:
                print(f"[{'PASS' if gc.passed else 'FAIL'}] {gc.name}: {gc.detail}")
            print(f"Satellite Gate Verdict: {'PASS' if sat_gate.passed else 'FAIL'} (cumulative trials={sat_gate.total_trials_logged})")
        if packet_path:
            print(f"[PACKET] Wrote Red-Team handoff packet: {packet_path}")
        if not all_ok:
            raise SystemExit(1)

    elif args.cmd == "lev-step":
        lcfg = load_leveraged_config(args.config)
        syms = required_leveraged_symbols(lcfg)
        bars = _load_local_cache_bars(args.cache_dir, syms) if args.cache_dir else fetch_universe(syms)
        existing = load_leveraged_state(args.state)
        all_dates, todo = pending_leveraged_dates(bars, syms, existing)
        n_checked = validate_letf_tracking(bars, todo, all_dates, lcfg, acknowledged=args.ack_letf_residual)
        if args.ack_letf_residual:
            print(f"[LEV-ACK] Operator acknowledged LETF residual guard skip for: {sorted(set(args.ack_letf_residual))}")
        print(f"[LEV-GUARD] LETF tracking residual OK ({n_checked} date x ETF pairs over {len(todo)} pending day(s))")
        if args.ack_price_anomaly:
            print(f"[LEV-ACK] Scoped price/low anomaly acks provided: {sorted(set(args.ack_price_anomaly))} (reason={args.ack_reason})")
        state, ran = step_leveraged_fund(
            bars,
            lcfg,
            state=existing,
            allow_catchup=args.allow_catchup,
            ack_price_anomaly=args.ack_price_anomaly,
            ack_reason=args.ack_reason,
        )
        if args.ack_letf_residual:
            run_id = os.environ.get("GITHUB_RUN_ID") or "local"
            acks_log = state.setdefault("operator_acks", [])
            seen = {(a.get("date"), a.get("symbol"), a.get("guard")) for a in acks_log}
            for d_ack in sorted(set(args.ack_letf_residual)):
                if (d_ack, "LETF", "LETF_TRACKING") not in seen:
                    acks_log.append(
                        {
                            "date": d_ack,
                            "symbol": "LETF",
                            "guard": "LETF_TRACKING",
                            "detail": "operator_ack_letf_residual",
                            "reason": args.ack_reason,
                            "run_id": str(run_id),
                        }
                    )
        save_leveraged_state(state, args.state)
        core_st = load_state(args.core_state)
        out_html = build_leveraged_dashboard(state, lcfg, args.docs_dir, core_state=core_st)
        if ran:
            for r in ran:
                print(f"[LEV-STEP] {r['date']} | Regime {r['regime']} | Total Trades {r['total_trades']}")
        else:
            print(f"[LEV-NOOP] Already up to date through {state.get('last_processed_date')}; dashboard refreshed.")
        print(f"[LEV-DASH] Built {out_html}")

    elif args.cmd == "lev-migrate":
        lcfg = load_leveraged_config(args.config)
        st = load_leveraged_state(args.state)
        if st is None:
            raise SystemExit(f"No leveraged state file found at {args.state}")
        if args.cache_dir is None and not args.keep_existing_refs:
            raise SystemExit(
                "Migration aborted (fail-closed): --cache-dir is required to refresh 16.5y backtest references "
                "and prevent stale v1.0 numbers next to v1.1 labels (pass --keep-existing-refs only if intentional)."
            )
        refs = None
        if args.cache_dir is not None:
            syms = required_leveraged_symbols(lcfg)
            bars = _load_local_cache_bars(args.cache_dir, syms)
            refs = run_leveraged_suite_backtest(bars, lcfg, start_date=args.start)
        sync_leveraged_state_metadata(st, lcfg, backtest_refs=refs, refresh_hashes=args.refresh_hashes)
        ok_nav, nav_msg = reconcile_leveraged_ledger(st)
        if not ok_nav:
            raise SystemExit(f"Migration aborted: ledger reconciliation failed ({nav_msg})")
        save_leveraged_state(st, args.state)
        print(
            f"[LEV-MIGRATE] Synced metadata to version={st['version']} "
            f"(refs={'updated' if refs else 'kept'}, hashes={'refreshed' if args.refresh_hashes else 'kept'}) | {nav_msg}"
        )

    elif args.cmd == "lev-backtest":
        lcfg = load_leveraged_config(args.config)
        syms = required_leveraged_symbols(lcfg)
        bars = _load_local_cache_bars(args.cache_dir, syms)
        res = run_leveraged_suite_backtest(bars, lcfg, start_date=args.start)
        print(json.dumps(res, indent=2))
        if args.save_ref_to_state and args.save_ref_to_state.exists():
            st = load_leveraged_state(args.save_ref_to_state)
            if st is not None:
                for sid, stats in res.items():
                    if sid in st.get("sleeves", {}):
                        st["sleeves"][sid]["backtest_reference_16_5y"] = stats
                save_leveraged_state(st, args.save_ref_to_state)
                print(f"[SAVED] Stored 16.5y backtest references into {args.save_ref_to_state}")

    elif args.cmd == "lev-render":
        lcfg = load_leveraged_config(args.config)
        st = load_leveraged_state(args.state)
        if st is None:
            raise SystemExit(f"No leveraged state file found at {args.state}")
        core_st = load_state(args.core_state)
        out_html = build_leveraged_dashboard(st, lcfg, args.docs_dir, core_state=core_st)
        print(f"[LEV-DASH] Rebuilt {out_html}")

    elif args.cmd == "lev-verify":
        st = load_leveraged_state(args.state)
        if st is None:
            raise SystemExit(f"No leveraged state file found at {args.state}")
        lock = check_leveraged_locks(state_path=args.state, remote=args.remote)
        ok_nav, nav_msg = reconcile_leveraged_ledger(st)
        print(f"lev_lock_ok={lock.passed} ({lock.detail}) ledger_ok={ok_nav} ({nav_msg})")
        if not lock.passed or not ok_nav:
            raise SystemExit(1)

    elif args.cmd == "lev-audit":
        all_ok, checks = run_leveraged_audit(state_path=args.state, remote=args.remote)
        for c in checks:
            print(f"[{'PASS' if c.passed else 'FAIL'}] {c.name}: {c.detail}")
        if not all_ok:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
