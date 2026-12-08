"""CLI entrypoint for the Virtual Automated Hedge Fund (`python -m hedge_fund <cmd>`)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

from .audit import evaluate_satellite_gate, run_full_audit
from .dashboard import build_fund_dashboard
from .data import BarsBySymbol, fetch_universe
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
    verify_strategy_integrity,
)

REPO_ROOT = HEDGE_FUND_ROOT.parent
DEFAULT_DOCS_DIR = REPO_ROOT / "docs" / "fund"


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


def main() -> None:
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

    p_ver = sub.add_parser("verify", help="Verify SHA-256 strategy integrity hashes")
    p_ver.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)

    p_aud = sub.add_parser("audit", help="Run Stage-2 mechanical audit gate & emit Red-Team audit packet")
    p_aud.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_aud.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)
    p_aud.add_argument("--check-only", action="store_true", help="Run checks without overwriting LATEST_AUDIT_PACKET.md")
    p_aud.add_argument("--record-trial", action="store_true", help="Evaluate satellite gate & append to audit/trials.jsonl")
    p_aud.add_argument("--name", default="", help="Satellite trial identifier")
    p_aud.add_argument("--sat-sharpe", type=float, default=None)
    p_aud.add_argument("--core-sharpe", type=float, default=None)
    p_aud.add_argument("--blended-sharpe", type=float, default=None)
    p_aud.add_argument("--sat-mdd", type=float, default=-10.0)
    p_aud.add_argument("--turnover", type=float, default=5.0)
    p_aud.add_argument("--days", type=int, default=2000)
    p_aud.add_argument("--notes", default="")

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
        ok, hashes = verify_strategy_integrity(st)
        ok_nav, nav_msg = reconcile_ledger_history(st)
        print(f"integrity_verified={ok} ledger_ok={ok_nav} ({nav_msg}) hashes={hashes}")
        if not ok or not ok_nav:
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


if __name__ == "__main__":
    main()
