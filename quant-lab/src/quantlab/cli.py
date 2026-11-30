"""Command line: `quantlab run --config configs/synthetic_demo.json` or flags."""
from __future__ import annotations

import argparse
import json
import warnings

from .agent import ResearchAgent, ResearchConfig


def main(argv=None):
    p = argparse.ArgumentParser(prog="quantlab", description="Intraday research agent (no live trading).")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the research pipeline and write a report")
    r.add_argument("--config", help="JSON file with ResearchConfig fields")
    r.add_argument("--source", choices=["synthetic", "yahoo", "alpaca", "local"])
    r.add_argument("--symbols", nargs="+")
    r.add_argument("--pair", nargs=2)
    r.add_argument("--start")
    r.add_argument("--end")
    r.add_argument("--interval")
    r.add_argument("--strategies", nargs="+")
    r.add_argument("--train-days", type=int)
    r.add_argument("--test-days", type=int)
    r.add_argument("--slippage-bps", type=float)
    r.add_argument("--commission-bps", type=float, help="amount-based commission, e.g. 7 or 25 for Korean brokers")
    r.add_argument("--account", choices=["us", "kr_event", "kr_base"], help="account for the G2 feasibility check")
    r.add_argument("--tax-account", choices=["us_direct", "kr_listed_etf"], help="account type for KRW after-tax table (O33/O40)")
    r.add_argument("--capital-krw", type=float, help="starting capital in KRW for annual tax table (default 50,000,000)")
    r.add_argument("--llm", action="store_true", help="add Korean commentary written by Claude")
    sub.add_parser("list", help="list available strategies")
    m = sub.add_parser("monthly-report", help="generate deterministic monthly Korean weight/cost/KRW after-tax report")
    m.add_argument("--config", default="configs/yahoo_daily_tsmom_15.json", help="JSON ResearchConfig file")
    m.add_argument("--capital-krw", type=float, help="starting KRW capital for fee & tax simulation")
    m.add_argument("--tax-account", choices=["us_direct", "kr_listed_etf"])
    m.add_argument("--out-dir", default="reports/monthly", help="output directory for monthly markdown reports")
    a = p.parse_args(argv)

    if a.cmd == "list":
        from .strategies import REGISTRY
        for k, cls in REGISTRY.items():
            s = cls()
            print(f"{k:24s} {s.reference}")
        return

    if a.cmd == "monthly-report":
        from .agent.monthly_reporter import generate_monthly_report
        cfg = ResearchConfig.from_json(a.config)
        if a.capital_krw is not None:
            cfg.capital_krw = a.capital_krw
        if a.tax_account is not None:
            cfg.tax_account = a.tax_account
        warnings.simplefilter("ignore", category=FutureWarning)
        paths = generate_monthly_report(cfg, out_dir=a.out_dir)
        print(json.dumps({k: str(v) for k, v in paths.items()}, indent=2))
        return

    cfg = ResearchConfig.from_json(a.config) if a.config else ResearchConfig()
    overrides = {"source": a.source, "symbols": a.symbols, "pair": a.pair, "start": a.start, "end": a.end,
                 "interval": a.interval, "strategies": a.strategies, "train_days": a.train_days,
                 "test_days": a.test_days, "slippage_bps": a.slippage_bps, "commission_bps": a.commission_bps,
                 "primary_account": a.account, "tax_account": a.tax_account, "capital_krw": a.capital_krw}
    for k, v in overrides.items():
        if v is not None:
            setattr(cfg, k, v)
    if a.llm:
        cfg.llm_summary = True
    warnings.simplefilter("ignore", category=FutureWarning)
    res = ResearchAgent(cfg).run()
    print(json.dumps({r["label"]: r["verdict"] for r in res["rows"]}, indent=2))


if __name__ == "__main__":
    main()
