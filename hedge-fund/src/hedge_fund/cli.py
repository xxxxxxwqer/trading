"""CLI entrypoint for the Virtual Automated Hedge Fund (`python -m hedge_fund <cmd>`)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

from .dashboard import build_fund_dashboard
from .data import BarsBySymbol, fetch_universe
from .engine import (
    DEFAULT_CONFIG_PATH,
    DEFAULT_STATE_PATH,
    HEDGE_FUND_ROOT,
    load_config,
    load_state,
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

    p_bt = sub.add_parser("backtest", help="Run exact same engine over multi-decade history and optionally store reference stats")
    p_bt.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_bt.add_argument("--start", default="2005-01-03")
    p_bt.add_argument("--cache-dir", type=Path, default=None)
    p_bt.add_argument("--save-ref-to-state", type=Path, default=None)

    p_ren = sub.add_parser("render", help="Rebuild docs/fund/ dashboard from existing state file (offline)")
    p_ren.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    p_ren.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)
    p_ren.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS_DIR)

    p_ver = sub.add_parser("verify", help="Verify SHA-256 strategy integrity hashes")
    p_ver.add_argument("--state", type=Path, default=DEFAULT_STATE_PATH)

    args = parser.parse_args()

    if args.cmd == "step":
        cfg = load_config(args.config)
        bars = _load_local_cache_bars(args.cache_dir, cfg["universe"]) if args.cache_dir else fetch_universe(cfg["universe"])
        existing = load_state(args.state)
        state, ran = step_live_fund(bars, cfg, state=existing)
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
        if args.cache_dir:
            bars = _load_local_cache_bars(args.cache_dir, cfg["universe"])
        else:
            from .data import fetch_symbol
            bars = {s: fetch_symbol(s, range_str="max") for s in cfg["universe"]}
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
        print(f"integrity_verified={ok} hashes={hashes}")
        if not ok:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
