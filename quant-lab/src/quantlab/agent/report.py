"""Markdown + JSON + PNG report for a ResearchAgent run."""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .pipeline import ACCOUNT_CRITERIA, CRITERIA  # noqa: E402


def _f(x, pct=False, nd=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:.1%}" if pct else f"{x:.{nd}f}"


def write_report(agent, rows: list[dict]) -> dict:
    out: Path = agent.out
    scored = [r for r in rows if "summary" in r]

    # ---- equity chart
    png = None
    if scored:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        for r in scored:
            r["equity"].plot(ax=ax, label=f"{r['label']} (net)")
            r["equity_gross"].plot(ax=ax, ls=":", alpha=0.6, label=f"{r['label']} (gross)")
        ax.set_title("Out-of-sample equity (walk-forward), net vs gross of costs")
        ax.set_ylabel("growth of $1")
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        png = out / "equity.png"
        fig.savefig(png, dpi=120)
        plt.close(fig)

    # ---- markdown
    cfg = agent.cfg
    L = [f"# Research report {agent.run_id}", "",
         "> Research only. No orders were sent. Results are out-of-sample walk-forward, net of costs.", "",
         f"- data: `{cfg.source}` {cfg.interval}, {cfg.start} to {cfg.end}, symbols {cfg.symbols}"
         + (f", pair {cfg.pair}" if cfg.pair else ""),
         f"- costs: ${cfg.commission_per_share}/share commission + {cfg.commission_bps} bp of amount commission "
         f"+ {cfg.slippage_bps} bp slippage per unit traded (one-way)",
         f"- account feasibility (G2) checked with `{cfg.primary_account}`; cost scenarios: {cfg.accounts}",
         f"- walk-forward: train {cfg.train_days} sessions, test {cfg.test_days} sessions, rolling", ""]
    if cfg.source == "yahoo" and cfg.interval == "1min":
        L += ["**Warning:** Yahoo 1-minute data covers only ~30 days. Treat everything below as a smoke test.", ""]
    if cfg.source == "synthetic":
        L += ["**Note:** synthetic data. Results only show whether the machinery detects (or correctly rejects) "
              "effects planted in the simulator; they say nothing about real markets.", ""]

    L += ["## Verdicts", "", "| strategy | verdict | account (G2) | OOS Sharpe | 2x cost | DSR | PBO | random pct | t-stat | "
          "break-even bp | OOS days |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "summary" not in r:
            L.append(f"| {r['label']} | {r['verdict']} | | | | | | | | | |")
            continue
        s = r["summary"]
        acct = r.get("account", {}).get("verdict", "n/a")
        L.append(f"| {r['label']} | **{r.get('verdict_display', r['verdict'])}** | {acct} | {_f(s['sharpe'])} | "
                 f"{_f(r['cost_stress']['2x'])} | {_f(r['dsr'])} | {_f(r['pbo']['pbo'])} | "
                 f"{_f(r['random_test']['percentile'], True)} | {_f(s['t_stat'])} | {_f(r['break_even_bps'])} | {s['days']} |")
    L += ["", "Thresholds: " + ", ".join(f"{k}={v}" for k, v in CRITERIA.items()),
          "", "Account thresholds (G2): " + ", ".join(f"{k}={v}" for k, v in ACCOUNT_CRITERIA.items()), ""]

    for r in rows:
        L += [f"## {r['label']}", "", f"- reference: {r['strategy']['reference']}",
              f"- rationale: {r['strategy']['rationale']}", ""]
        if r.get("reasons"):
            L += ["Why not PROMISING:" if r["verdict"] != "PROMISING" else "Notes:"]
            L += [f"- {x}" for x in r["reasons"]] + [""]
        if "summary" not in r:
            continue
        s = r["summary"]
        L += ["| metric | value |", "|---|---|",
              f"| CAGR | {_f(s['cagr'], True)} |", f"| annual vol | {_f(s['ann_vol'], True)} |",
              f"| max drawdown | {_f(s['max_drawdown'], True)} |", f"| hit rate (active days) | {_f(s['hit_rate'], True)} |",
              f"| active days | {s['active_days']} / {s['days']} |", f"| trades (position changes) | {r['n_trades']} |",
              f"| avg daily turnover | {_f(s.get('avg_daily_turnover'))} x equity |",
              f"| skew / kurtosis | {_f(s['skew'])} / {_f(s['kurtosis'])} |",
              f"| Sharpe at 0x/1x/2x/3x cost | {' / '.join(_f(v) for v in r['cost_stress'].values())} |",
              f"| trials counted for DSR | {r['n_trials_counted']} |", ""]
        if r.get("warnings"):
            L += ["Warnings:"] + [f"- {x}" for x in r["warnings"]] + [""]
        a = r.get("account")
        if a:
            L += [f"Account feasibility (G2, primary `{a['primary_account']}`, one-way {_f(a['one_way_bps'], nd=1)} bp): "
                  f"**{a['verdict']}**", "", "| cost scenario | OOS Sharpe |", "|---|---|"]
            L += [f"| {k} | {_f(v)} |" for k, v in a["sharpe_by_account"].items()]
            L += [f"| long-only (shorts removed) | {_f(a['long_only_sharpe']) if a['has_short'] else 'no shorts'} |",
                  f"| gross capped at 1x | {_f(a['capped_sharpe']) if a['levered'] else 'never above 1x'} |", ""]
            L += [f"- {x}" for x in a["reasons"]] + ([""] if a["reasons"] else [])
        g = r.get("regimes")
        if g and "table" in g:
            L += [f"Regimes ({g['variable']}, expanding terciles):", "",
                  "| regime | days | mean bp | Sharpe | hit rate | worst bp | P&L share |", "|---|---|---|---|---|---|---|"]
            L += [f"| {t['regime']} | {t['days']} | {_f(t['mean_bp'])} | {_f(t['sharpe'])} | {_f(t['hit_rate'], True)} | "
                  f"{_f(t['worst_bp'])} | {_f(t['pnl_share'], True)} |" for t in g["table"]]
            k = g["top_k"]
            L += ["", "Sharpe all days / without best 5 / without best 10: "
                  + " / ".join(_f(k.get(x)) for x in ("all", "drop_top5", "drop_top10")), ""]
        elif g:
            L += [f"Regimes: skipped ({g.get('error')})", ""]
        b = r.get("benchmark")
        if b and "alpha_t" in b:
            L += [f"Passive twin ({b.get('description', 'benchmark')}): Sharpe {_f(b['bench_sharpe'])}, "
                  f"beta {_f(b['beta'])}, alpha {_f(100 * b['alpha_ann'], nd=1)}%/yr, "
                  f"alpha t (Newey-West) {_f(b['alpha_t'])}, correlation {_f(b['corr'])}", ""]
        elif b and "error" in b:
            L += [f"Passive twin: failed ({b['error']})", ""]
        sp = r.get("subperiods")
        if sp and "rows" in sp:
            L += [f"Pre vs Post-publication split (`{sp['split_date']}`, W1/O38):", "",
                  "| period | OOS days | Sharpe | CAGR | t-stat | MDD | alpha t vs twin |", "|---|---|---|---|---|---|---|"]
            L += [f"| {x['period']} | {x['days']} | {_f(x['sharpe'])} | {_f(x['cagr'], True)} | "
                  f"{_f(x['t_stat'])} | {_f(x['max_drawdown'], True)} | {_f(x.get('alpha_t'))} |"
                  for x in sp["rows"]]
            L += [""]
        tx = r.get("tax_krw")
        if tx and "annual" in tx and tx["annual"]:
            L += [f"KRW after-tax annual P&L (reporting only, not in verdict -- G2/AF3/AI4; cost=`{tx.get('cost_account')}`, "
                  f"tax=`{tx['tax_account']}`, capital={tx['capital_krw']:,.0f} KRW, FX={tx.get('fx_source')}):", "",
                  "| year | USD ret | FX start->end | KRW pre-tax P&L | tax (KRW) | KRW after-tax P&L | after-tax ret | comp. tax (>20M) |",
                  "|---|---|---|---|---|---|---|---|"]
            for y in tx["annual"]:
                flag = "YES" if y["comprehensive_tax_flag"] else "-"
                L.append(f"| {y['year']} | {_f(y['usd_return'], True)} | {y['fx_start']:.0f}->{y['fx_end']:.0f} | "
                         f"{y['pre_tax_pnl_krw']:+,.0f} | {y['tax_krw']:,.0f} | {y['after_tax_pnl_krw']:+,.0f} | "
                         f"{_f(y['after_tax_return_krw'], True)} | {flag} |")
            L += ["",
                  f"- KRW pre-tax CAGR {_f(tx['pre_tax_cagr_krw'], True)} -> after-tax CAGR {_f(tx['after_tax_cagr_krw'], True)} "
                  f"(total tax paid: {tx['total_tax_krw']:,.0f} KRW; no loss carryforward)."]
            if tx.get("comparison"):
                L += ["", "| tax account type | end equity (KRW) | total tax (KRW) | after-tax CAGR | comp. tax years (>20M) |",
                      "|---|---|---|---|---|"]
                for k, v in tx["comparison"].items():
                    cy = ", ".join(str(yr) for yr in v["comprehensive_tax_years"]) if v["comprehensive_tax_years"] else "none"
                    L.append(f"| {k} | {v['end_after_tax_krw']:,.0f} | {v['total_tax_krw']:,.0f} | "
                             f"{_f(v['after_tax_cagr_krw'], True)} | {cy} |")
            L += [""]
        elif tx and "error" in tx:
            L += [f"KRW after-tax table: skipped ({tx['error']})", ""]
        L += [f"Rebalancing decisions out of sample: {r.get('n_decisions', 'n/a')}", ""]
        L += ["Walk-forward folds:", "", "| test window | chosen params | IS Sharpe | OOS Sharpe |", "|---|---|---|---|"]
        L += [f"| {f['test'][0]} to {f['test'][1]} | `{f['params']}` | {_f(f['is_sharpe'])} | {_f(f['oos_sharpe'])} |"
              for f in r["folds"]]
        L += [""]
    if png:
        L += ["## Equity", "", "![equity](equity.png)", ""]
    L += ["## Agent log", "", "```", *agent.log, "```"]
    md = out / "report.md"
    md.write_text("\n".join(L), encoding="utf-8")

    # ---- json (no series)
    def clean(r):
        return {k: v for k, v in r.items() if k not in ("equity", "equity_gross")}
    js = out / "report.json"
    js.write_text(json.dumps({"run_id": agent.run_id, "config": cfg.__dict__, "criteria": CRITERIA,
                              "results": [clean(r) for r in rows]}, indent=2, default=str), encoding="utf-8")
    return {"markdown": md, "json": js, "png": png}
