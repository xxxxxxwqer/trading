"""Run full 18.5y (2008-06 .. 2026-12, incl. Lehman GFC + COVID + 2022 Shock + 2022-26 High Rates)
A/B benchmark comparing Track #3 All-Weather Multi-Strategy Alpha vs Core v1.2 & SPY at 8bp and 26bp.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from dataclasses import replace
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
HEDGE_FUND_ROOT = RESEARCH_DIR.parent
sys.path.insert(0, str(RESEARCH_DIR))
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))

from hedge_fund.engine import load_config, required_symbols, run_historical_backtest
from track3_allweather_alpha import (
    ALL_SECTORS,
    CASH_SYM,
    GLOBAL_EQ,
    INVERSE_MAP,
    MACRO_TSMOM_SYMS,
    Track3Spec,
    deflated_sharpe_ratio,
    load_bars,
    run_track3_backtest,
)

CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)
OUT_JSON = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\track3_study_results.json"
)

SPECS = [
    # Individual Pods (8bp diagnostic)
    Track3Spec("pod_a_sector_dm_1x", "Pod A: 11섹터+글로벌 듀얼모멘텀 (1.0x 현금)", "pod_a_sector", 0.0, 1.0, allow_direct_short=False),
    Track3Spec("pod_b_macro_cash_1x", "Pod B: 매크로 추세추종 (현금 SH/TBF)", "pod_b_macro_cash", 0.0, 1.0, allow_direct_short=False),
    Track3Spec("pod_b_macro_ls_1x", "Pod B: 매크로 추세추종 (직접 롱숏 1.0x)", "pod_b_macro_ls", 0.0, 1.0, allow_direct_short=True),
    Track3Spec("pod_c_trend_rp_1x", "Pod C: 채권200일선 필터 리스크패리티 (1.0x)", "pod_c_rp", 0.0, 1.0, allow_direct_short=False),
    # Combined Track #3 Multi-Strategy (40% Pod A + 35% Pod B + 25% Pod C)
    Track3Spec("track3_1_0x_cash_korea", "Track #3 통합 — 1.0x 현금계좌형 (한국 복제)", "blend_cash", 0.0, 1.0, allow_direct_short=False),
    Track3Spec("track3_1_5x_ibkr_regt", "Track #3 통합 — 1.5x IBKR마진 (Reg T ≤1.85x, BIL+1.5%)", "blend_ls", 0.13, 1.85, margin_spread_ann=0.015, allow_direct_short=True),
    Track3Spec("track3_1_5x_futures_rate", "Track #3 통합 — 1.5x 선물자본효율 (BIL+0.40%)", "blend_ls", 0.13, 1.85, margin_spread_ann=0.004, allow_direct_short=True),
    Track3Spec("track3_1_8x_growth_futures", "Track #3 통합 — 고성장 1.8x 선물자본효율 (Vol16%, ≤1.95x)", "blend_ls", 0.16, 1.95, margin_spread_ann=0.004, allow_direct_short=True),
]


def eval_core_and_spy(bars: dict, start_date: str, end_date: str, cost_bps: float) -> tuple[dict, dict]:
    cfg = load_config(HEDGE_FUND_ROOT / "config.json")
    cfg = dict(cfg)
    cfg["cost_bps_per_side"] = cost_bps
    syms = required_symbols(cfg)
    core_bars = {
        s: {d: {**b, "raw_c": b["c"]} for d, b in bars[s].items() if d <= end_date}
        for s in syms
    }
    res = run_historical_backtest(core_bars, cfg, start_date=start_date)

    # SPY Buy & Hold on exact same dates
    s_dates = sorted(d for d in bars["SPY"].keys() if res["start_date"] <= d <= res["end_date"])
    px = [bars["SPY"][d]["c"] for d in s_dates]
    rets = [(px[i] / px[i - 1]) - 1.0 for i in range(1, len(px))]
    bil = bars[CASH_SYM]
    ex_rets = [rets[i - 1] - ((bil[s_dates[i]]["c"] / bil[s_dates[i - 1]]["c"]) - 1.0) for i in range(1, len(s_dates))]
    yrs = len(rets) / 252.0
    cagr = ((px[-1] / px[0]) ** (1.0 / yrs) - 1.0) * 100.0
    sr = (sum(rets) / len(rets) / statistics.stdev(rets)) * math.sqrt(252.0)
    ex_sr = (sum(ex_rets) / len(ex_rets) / statistics.stdev(ex_rets)) * math.sqrt(252.0)
    pk, mdd = px[0], 0.0
    for v in px:
        pk = max(pk, v)
        mdd = min(mdd, v / pk - 1.0)

    def sub_spy(a: str, b: str) -> dict:
        sd = [d for d in s_dates if a <= d <= b]
        sp = [bars["SPY"][d]["c"] for d in sd]
        sr_list = [(sp[i] / sp[i - 1]) - 1.0 - ((bil[sd[i]]["c"] / bil[sd[i - 1]]["c"]) - 1.0) for i in range(1, len(sd))]
        sy = (len(sd) - 1) / 252.0
        cg = ((sp[-1] / sp[0]) ** (1.0 / sy) - 1.0) * 100.0
        p2, m2 = sp[0], 0.0
        for v in sp:
            p2 = max(p2, v)
            m2 = min(m2, v / p2 - 1.0)
        xs = (sum(sr_list) / len(sr_list) / statistics.stdev(sr_list)) * math.sqrt(252.0)
        return {"ret_pct": round((sp[-1] / sp[0] - 1.0) * 100.0, 1), "cagr_pct": round(cg, 2), "ex_sr": round(xs, 2), "mdd_pct": round(m2 * 100.0, 2)}

    spy_res = {
        "name": "benchmark_spy",
        "start_date": s_dates[0],
        "end_date": s_dates[-1],
        "end_equity_usd": round(100_000.0 * px[-1] / px[0], 2),
        "cagr_pct": round(cagr, 2),
        "ann_vol_pct": round(statistics.stdev(rets) * math.sqrt(252.0) * 100.0, 2),
        "sharpe": round(sr, 2),
        "excess_sharpe": round(ex_sr, 2),
        "dsr_prob_n12": deflated_sharpe_ratio(ex_rets, n_trials=12),
        "mdd_pct": round(mdd * 100.0, 2),
        "sub_2022_2026": sub_spy("2022-01-01", "2026-12-31"),
        "sub_2022_shock": sub_spy("2022-01-01", "2022-12-31"),
        "sub_2008_gfc": sub_spy("2008-06-01", "2009-03-31"),
    }
    return res, spy_res


def main() -> None:
    syms = sorted(
        set(ALL_SECTORS) | set(GLOBAL_EQ) | set(MACRO_TSMOM_SYMS) | {CASH_SYM, "QQQ", "TIP"} | set(INVERSE_MAP.values())
    )
    bars = load_bars(CACHE_DIR, syms)
    START = "2008-06-02"
    END = "2026-12-04"

    out: dict = {"start_date": START, "end_date": END, "res_8bp": [], "res_26bp": []}

    print(f"=== 1. FULL 18.5Y COMPARISON ({START} .. {END}, 8bp/side, INCL. LEHMAN GFC + COVID + 2022-26) ===")
    for sp in SPECS:
        r = run_track3_backtest(bars, sp, start_date=START, end_date=END, n_cumulative_trials=12)
        out["res_8bp"].append(r)
        print(
            f"{sp.name:28s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:6.2f}% (Tax={r['after_tax_cagr_pct']:5.2f}%) | "
            f"Vol={r['ann_vol_pct']:5.2f}% | SR={r['sharpe']:4.2f} (Ex={r['excess_sharpe']:4.2f}, DSR={r['dsr_prob_n12']:.2f}) | "
            f"MDD={r['mdd_pct']:7.2f}% | TO={r['avg_annual_turnover_x']:4.2f}x | RegTViol={r['regt_violations_gt2x']} | "
            f"2008={r['sub_2008_gfc']['ret_pct']:+5.1f}% | 2022={r['sub_2022_shock']['ret_pct']:+5.1f}% | "
            f"22-26={r['sub_2022_2026']['cagr_pct']:+5.2f}% (ExSR {r['sub_2022_2026']['ex_sr']:+.2f})"
        )

    core_8, spy_8 = eval_core_and_spy(bars, START, END, cost_bps=8.0)
    out["core_v1_2_8bp"] = core_8
    out["spy_benchmark"] = spy_8
    print(
        f"{'Core v1.2 (1.0x baseline)':28s} | End=${core_8['end_equity_usd']:10,.0f} | CAGR={core_8['cagr_pct']:6.2f}%               | "
        f"Vol={core_8['ann_vol_pct']:5.2f}% | SR={core_8['sharpe']:4.2f}                   | "
        f"MDD={core_8['mdd_pct']:7.2f}% | TO={core_8['avg_annual_turnover_x']:4.2f}x"
    )
    print(
        f"{'BENCHMARK SPY (1x)':28s} | End=${spy_8['end_equity_usd']:10,.0f} | CAGR={spy_8['cagr_pct']:6.2f}%               | "
        f"Vol={spy_8['ann_vol_pct']:5.2f}% | SR={spy_8['sharpe']:4.2f} (Ex={spy_8['excess_sharpe']:4.2f}, DSR={spy_8['dsr_prob_n12']:.2f}) | "
        f"MDD={spy_8['mdd_pct']:7.2f}% | 2008={spy_8['sub_2008_gfc']['ret_pct']:+5.1f}% | 2022={spy_8['sub_2022_shock']['ret_pct']:+5.1f}% | "
        f"22-26={spy_8['sub_2022_2026']['cagr_pct']:+5.2f}% (ExSR {spy_8['sub_2022_2026']['ex_sr']:+.2f})"
    )

    print(f"\n=== 2. KOREAN RETAIL BASE FEE 26bp/side SURVIVAL ({START} .. {END}) ===")
    for sp in SPECS:
        if not sp.name.startswith("track3_"):
            continue
        r26 = run_track3_backtest(bars, replace(sp, cost_bps_per_side=26.0), start_date=START, end_date=END, n_cumulative_trials=12)
        out["res_26bp"].append(r26)
        print(
            f"{sp.name:28s} | End=${r26['end_equity_usd']:10,.0f} | CAGR={r26['cagr_pct']:6.2f}% (Tax={r26['after_tax_cagr_pct']:5.2f}%) | "
            f"SR={r26['sharpe']:4.2f} (Ex={r26['excess_sharpe']:4.2f}) | MDD={r26['mdd_pct']:7.2f}% | TO={r26['avg_annual_turnover_x']:4.2f}x | "
            f"22-26={r26['sub_2022_2026']['cagr_pct']:+5.2f}% (ExSR {r26['sub_2022_2026']['ex_sr']:+.2f})"
        )
    core_26, _ = eval_core_and_spy(bars, START, END, cost_bps=26.0)
    out["core_v1_2_26bp"] = core_26
    print(
        f"{'Core v1.2 (26bp baseline)':28s} | End=${core_26['end_equity_usd']:10,.0f} | CAGR={core_26['cagr_pct']:6.2f}%               | "
        f"SR={core_26['sharpe']:4.2f}             | MDD={core_26['mdd_pct']:7.2f}% | TO={core_26['avg_annual_turnover_x']:4.2f}x"
    )

    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON}")


if __name__ == "__main__":
    main()
