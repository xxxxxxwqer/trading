"""Run comprehensive 6-variant Leverage A/B Study (Track A Cash ETFs vs Track B IBKR Margin).

Evaluates:
  1. Primary 16.5y 100% REAL ETF window (2010-06-01 .. 2026-12-04) at 8bp & 26bp.
  2. Throttle ON vs Throttle OFF sensitivity (at 8bp & 26bp).
  3. Non-Tech Universe Check (SPY/TLT/GLD only, removing QQQ/XLK) on Balanced 2.0x.
  4. Full 19.2y GFC Crisis Window (2007-09-04 .. 2026-12-04) with calibrated pre-2010 backfill.
  5. 2019-2026 comparison against real NTSX (1.5x 90/60 Return Stacking ETF).
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from dataclasses import replace
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH_DIR))
sys.path.insert(0, str(RESEARCH_DIR.parent / "src"))

from leverage_lab import (
    CASH_SYM,
    CORE_UNIVERSE,
    DEFAULT_TIERS,
    ETF_2X_MAP,
    ETF_3X_MAP,
    build_gfc_backfilled_leveraged_bars,
    load_cache_bars,
    run_leverage_backtest,
)

CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)
OUT_JSON = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\leverage_study_results.json"
)


def buy_hold_stats(bars: dict, sym: str, start_date: str, end_date: str) -> dict:
    dates = sorted(d for d in bars[sym].keys() if start_date <= d <= end_date)
    bil = bars[CASH_SYM]
    px = [bars[sym][d]["c"] for d in dates]
    rets = [(px[i] / px[i - 1]) - 1.0 for i in range(1, len(px))]
    ex_rets = [
        rets[i - 1] - ((bil[dates[i]]["c"] / bil[dates[i - 1]]["c"]) - 1.0)
        for i in range(1, len(dates))
        if dates[i] in bil and dates[i - 1] in bil
    ]
    yrs = len(rets) / 252.0
    end_eq = 100_000.0 * (px[-1] / px[0])
    cagr = ((px[-1] / px[0]) ** (1.0 / yrs) - 1.0) * 100.0
    std = statistics.stdev(rets)
    vol = std * math.sqrt(252.0) * 100.0
    sr = (sum(rets) / len(rets) / std) * math.sqrt(252.0)
    ex_sr = (sum(ex_rets) / len(ex_rets) / statistics.stdev(ex_rets)) * math.sqrt(252.0)
    pk = px[0]
    mdd = 0.0
    for v in px:
        pk = max(pk, v)
        mdd = min(mdd, (v / pk) - 1.0)
    def sub(a: str, b: str) -> dict:
        sd = [d for d in dates if a <= d <= b]
        if len(sd) < 20:
            return {"ret_pct": 0.0, "cagr_pct": 0.0, "mdd_pct": 0.0}
        sp = [bars[sym][d]["c"] for d in sd]
        ret = (sp[-1] / sp[0] - 1.0) * 100.0
        cg = ((sp[-1] / sp[0]) ** (252.0 / (len(sp) - 1)) - 1.0) * 100.0
        p2, m2 = sp[0], 0.0
        for v in sp:
            p2 = max(p2, v)
            m2 = min(m2, v / p2 - 1.0)
        return {"ret_pct": round(ret, 1), "cagr_pct": round(cg, 2), "mdd_pct": round(m2 * 100.0, 2)}

    return {
        "name": f"benchmark_{sym.lower()}",
        "label_kr": f"벤치마크 {sym} Buy&Hold",
        "end_equity_usd": round(end_eq, 2),
        "cagr_pct": round(cagr, 2),
        "ann_vol_pct": round(vol, 2),
        "sharpe": round(sr, 2),
        "excess_sharpe": round(ex_sr, 2),
        "mdd_pct": round(mdd * 100.0, 2),
        "calmar": round(cagr / abs(mdd * 100.0), 2),
        "sub_2008_gfc": sub("2008-01-01", "2009-03-31"),
        "sub_2010_2021_zirp": sub("2010-06-01", "2021-12-31"),
        "sub_2020_covid": sub("2020-02-01", "2020-05-31"),
        "sub_2022_shock": sub("2022-01-01", "2022-12-31"),
        "sub_2022_2026_highrate": sub("2022-01-01", "2026-12-31"),
    }


def main() -> None:
    syms = sorted(set(CORE_UNIVERSE) | {CASH_SYM, "NTSX"} | set(ETF_2X_MAP.values()) | set(ETF_3X_MAP.values()))
    real_bars = load_cache_bars(CACHE_DIR, syms)
    gfc_bars, calibration = build_gfc_backfilled_leveraged_bars(real_bars)

    results: dict = {
        "proxy_calibration_2010_2026": calibration,
        "real_16_5y_8bp": [],
        "real_16_5y_26bp": [],
        "real_16_5y_8bp_nothrottle": [],
        "real_16_5y_nontech_8bp": [],
        "gfc_19_2y_8bp": [],
        "ntsx_era_2018_2026_8bp": [],
    }

    END = "2026-12-04"

    print("=== 1. PRIMARY 16.5Y 100% REAL ETF WINDOW (2010-06-01 .. 2026-12-04, 8bp/side) ===")
    for t in DEFAULT_TIERS:
        r = run_leverage_backtest(real_bars, t, start_date="2010-06-01", end_date=END)
        results["real_16_5y_8bp"].append(r)
        print(
            f"{t.name:32s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:6.2f}% | "
            f"Vol={r['ann_vol_pct']:5.2f}% | SR={r['sharpe']:4.2f} (Ex={r['excess_sharpe']:4.2f}) | "
            f"MDD={r['mdd_pct']:7.2f}% | AvgLev={r['avg_eff_leverage']:4.2f}x | TO={r['avg_annual_turnover_x']:5.2f}x | "
            f"Int=${r['total_margin_interest_usd']:8,.0f} | 2022={r['sub_2022_shock']['ret_pct']:+5.1f}% | "
            f"22-26={r['sub_2022_2026_highrate']['cagr_pct']:+5.2f}%"
        )
    spy_16 = buy_hold_stats(real_bars, "SPY", "2010-06-01", END)
    results["spy_16_5y"] = spy_16
    print(
        f"{'BENCHMARK SPY':32s} | End=${spy_16['end_equity_usd']:10,.0f} | CAGR={spy_16['cagr_pct']:6.2f}% | "
        f"Vol={spy_16['ann_vol_pct']:5.2f}% | SR={spy_16['sharpe']:4.2f} (Ex={spy_16['excess_sharpe']:4.2f}) | "
        f"MDD={spy_16['mdd_pct']:7.2f}% | 2022={spy_16['sub_2022_shock']['ret_pct']:+5.1f}% | "
        f"22-26={spy_16['sub_2022_2026_highrate']['cagr_pct']:+5.2f}%"
    )

    print("\n=== 2. 16.5Y REAL ETF WINDOW AT 26bp/side (KR BASE RETAIL FEES) ===")
    for t in DEFAULT_TIERS:
        t26 = replace(t, cost_bps_per_side=26.0)
        r = run_leverage_backtest(real_bars, t26, start_date="2010-06-01", end_date=END)
        results["real_16_5y_26bp"].append(r)
        print(
            f"{t.name:32s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:6.2f}% | "
            f"SR={r['sharpe']:4.2f} | MDD={r['mdd_pct']:7.2f}% | TO={r['avg_annual_turnover_x']:5.2f}x"
        )

    print("\n=== 3. THROTTLE OFF SENSITIVITY (16.5Y REAL ETF, 8bp/side) ===")
    for t in DEFAULT_TIERS:
        t_nt = replace(t, enable_dd_throttle=False, name=t.name + "_nothrottle")
        r = run_leverage_backtest(real_bars, t_nt, start_date="2010-06-01", end_date=END)
        results["real_16_5y_8bp_nothrottle"].append(r)
        print(
            f"{t_nt.name:42s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:6.2f}% | "
            f"SR={r['sharpe']:4.2f} (Ex={r['excess_sharpe']:4.2f}) | MDD={r['mdd_pct']:7.2f}% | "
            f"AvgLev={r['avg_eff_leverage']:4.2f}x | TO={r['avg_annual_turnover_x']:5.2f}x | "
            f"22-26={r['sub_2022_2026_highrate']['cagr_pct']:+5.2f}%"
        )

    print("\n=== 4. NON-TECH UNIVERSE CHECK (SPY/TLT/GLD ONLY, 16.5Y, 8bp) ===")
    for t in DEFAULT_TIERS:
        if t.name in ("core_v1_2_baseline_1x", "cash_etf_balanced_2_0x", "ibkr_margin_balanced_2_0x"):
            t_not = replace(t, universe=("SPY", "TLT", "GLD"), name=t.name + "_nontech")
            r = run_leverage_backtest(real_bars, t_not, start_date="2010-06-01", end_date=END)
            results["real_16_5y_nontech_8bp"].append(r)
            print(
                f"{t_not.name:40s} | CAGR={r['cagr_pct']:6.2f}% | SR={r['sharpe']:4.2f} | MDD={r['mdd_pct']:7.2f}%"
            )

    print("\n=== 5. FULL 19.2Y GFC CRISIS WINDOW (2007-09-04 .. 2026-12-04, 8bp/side) ===")
    print("Proxy calibration (2010-2026 real vs proxy CAGR):")
    for k, v in sorted(calibration.items()):
        print(f"  {k:5s} (real from {v['first_real_date']}): Real={v['real_cagr_pct']:+6.2f}% vs Proxy={v['proxy_cagr_pct']:+6.2f}% (diff={v['diff_pp']:+5.2f}%p)")
    for t in DEFAULT_TIERS:
        r = run_leverage_backtest(gfc_bars, t, start_date="2007-09-04", end_date=END)
        results["gfc_19_2y_8bp"].append(r)
        print(
            f"{t.name:32s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:6.2f}% | "
            f"SR={r['sharpe']:4.2f} | MDD={r['mdd_pct']:7.2f}% | "
            f"2008GFC={r['sub_2008_gfc']['ret_pct']:+5.1f}% (MDD {r['sub_2008_gfc']['mdd_pct']:6.2f}%) | "
            f"MinEqRatio={r['min_margin_equity_ratio']:.3f} (MCalls={r['margin_call_days']})"
        )
    spy_19 = buy_hold_stats(real_bars, "SPY", "2007-09-04", END)
    results["spy_19_2y"] = spy_19
    print(
        f"{'BENCHMARK SPY (19.2y)':32s} | End=${spy_19['end_equity_usd']:10,.0f} | CAGR={spy_19['cagr_pct']:6.2f}% | "
        f"SR={spy_19['sharpe']:4.2f} | MDD={spy_19['mdd_pct']:7.2f}% | "
        f"2008GFC={spy_19['sub_2008_gfc']['ret_pct']:+5.1f}% (MDD {spy_19['sub_2008_gfc']['mdd_pct']:6.2f}%)"
    )

    print("\n=== 6. NTSX ERA COMPARISON (2018-11-01 .. 2026-12-04, 8.1y, 8bp/side) ===")
    ntsx_s = buy_hold_stats(real_bars, "NTSX", "2018-11-01", END)
    spy_8 = buy_hold_stats(real_bars, "SPY", "2018-11-01", END)
    results["ntsx_2018_2026"] = ntsx_s
    results["spy_2018_2026"] = spy_8
    for t in DEFAULT_TIERS:
        if t.name in ("core_v1_2_baseline_1x", "cash_etf_conservative_1_5x", "cash_etf_balanced_2_0x", "ibkr_margin_balanced_2_0x"):
            r = run_leverage_backtest(real_bars, t, start_date="2018-11-01", end_date=END)
            results["ntsx_era_2018_2026_8bp"].append(r)
            print(f"{t.name:32s} | CAGR={r['cagr_pct']:6.2f}% | SR={r['sharpe']:4.2f} | MDD={r['mdd_pct']:7.2f}% | 2022={r['sub_2022_shock']['ret_pct']:+5.1f}%")
    print(f"{'NTSX (1.5x 90/60 ETF)':32s} | CAGR={ntsx_s['cagr_pct']:6.2f}% | SR={ntsx_s['sharpe']:4.2f} | MDD={ntsx_s['mdd_pct']:7.2f}% | 2022={ntsx_s['sub_2022_shock']['ret_pct']:+5.1f}%")
    print(f"{'SPY (1x Equity)':32s} | CAGR={spy_8['cagr_pct']:6.2f}% | SR={spy_8['sharpe']:4.2f} | MDD={spy_8['mdd_pct']:7.2f}% | 2022={spy_8['sub_2022_shock']['ret_pct']:+5.1f}%")

    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[SAVED] Full study results -> {OUT_JSON}")


if __name__ == "__main__":
    main()
