"""Trial #13 — Satellite Deployment Gate & Core+Macro-TSMOM Blended Ensemble Test.

Tests whether `pod_b_macro_cash` (Macro-TSMOM across SPY/TLT/IEF/GLD/DBC/UUP + SH/TBF, 100% cash-account)
passes our QUANT_AUDIT_PROTOCOL Satellite Deployment Gate when blended with Core v1.2:
  - GATE 1: Satellite Standalone Net Sharpe >= 0.50 (at 8bp)
  - GATE 2: Blended Portfolio Net Sharpe > Core-Only Sharpe AND deeper crisis/2022 protection
  - Also evaluates Low-Churn Core (No-HWM Trap + Bond 200d SMA shield) + Macro-TSMOM at 1.0x & 1.5x (Reg T <= 1.85x)
    across 8bp, 26bp, Harsh After-Tax (22% CGT), 2008 GFC, 2022 Shock, and 2022-2026 High-Rate Era.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

RESEARCH_DIR = Path(__file__).resolve().parent
HEDGE_FUND_ROOT = RESEARCH_DIR.parent
sys.path.insert(0, str(RESEARCH_DIR))
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))

from hedge_fund.engine import load_config, required_symbols, _step_one_day, init_empty_state, make_cio_from_config
from hedge_fund.pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod
from track3_allweather_alpha import (
    ALL_SECTORS,
    CASH_SYM,
    GLOBAL_EQ,
    INVERSE_MAP,
    MACRO_TSMOM_SYMS,
    Track3Spec,
    _pod_b_macro_tsmom,
    _portfolio_vol_d1,
    _estimate_rf_d1,
    _trailing_closes,
    deflated_sharpe_ratio,
    load_bars,
    run_track3_backtest,
)

CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)
OUT_JSON = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\trial13_satellite_gate.json"
)


def run_core_daily_series(bars: dict, start_date: str, end_date: str, cost_bps: float) -> Tuple[List[str], List[float], dict]:
    cfg = dict(load_config(HEDGE_FUND_ROOT / "config.json"))
    cfg["cost_bps_per_side"] = cost_bps
    syms = required_symbols(cfg)
    cbars = {s: {d: {**b, "raw_c": b["c"]} for d, b in bars[s].items() if d <= end_date} for s in syms}
    dates = sorted(set.intersection(*(set(cbars[s].keys()) for s in syms)))
    start_idx = max(65, next(i for i, d in enumerate(dates) if d >= start_date))
    st = init_empty_state(cfg)
    cio = make_cio_from_config(cfg, peak_equity=100_000.0)
    pe, pr = ETFVolParityPod(), RiskParity3Pod()
    for idx in range(start_idx, len(dates)):
        _step_one_day(st, cfg, cbars, dates, idx, pe, pr, cio)
    hist = st["equity_history"]
    ds = [h["date"] for h in hist]
    rets = [h["daily_ret_pct"] / 100.0 for h in hist]
    return ds, rets, st


def run_ensemble_engine(
    bars: dict,
    name: str,
    core_w: float,
    macro_w: float,
    start_date: str,
    end_date: str,
    cost_bps: float = 8.0,
    target_vol: float = 0.0,
    max_gross: float = 1.0,
    margin_spread: float = 0.015,
    bond_sma_shield: bool = False,
    no_hwm_trap: bool = False,
    rebalance_days: int = 10,
    no_trade_band: float = 0.04,
) -> Dict[str, Any]:
    """Unified single-account netted portfolio combining Core (ETFVolParity+RP3) + Pod B Macro-TSMOM Cash."""
    spine = ["SPY", "QQQ", "XLK", "TLT", "IEF", "GLD", "DBC", "UUP", CASH_SYM]
    dates = sorted(set.intersection(*(set(bars[s].keys()) for s in spine)))
    dates = [d for d in dates if d <= end_date]
    start_idx = max(255, next(i for i, d in enumerate(dates) if d >= start_date))

    pe, pr = ETFVolParityPod(), RiskParity3Pod()
    eq = 100_000.0
    peak = 100_000.0
    max_dd = 0.0
    held_w: Dict[str, float] = {}
    last_reb = None
    prev_regime = "MID_NEUTRAL"
    cost_rate = cost_bps * 1e-4

    daily_rets: List[float] = []
    daily_dates: List[str] = []
    curve: List[Tuple[str, float]] = []
    total_to = 0.0
    total_cost = 0.0
    total_int = 0.0
    regt_viol = 0
    min_eq_ratio = 1.0

    # Harsh annual KR CGT (22% > 2.5M KRW)
    tax_eq = 100_000.0
    yr_start = 100_000.0
    cur_yr = dates[start_idx][:4]

    for step_n, idx in enumerate(range(start_idx, len(dates))):
        d, d_prev = dates[idx], dates[idx - 1]
        is_inc = step_n == 0

        if d[:4] != cur_yr:
            g = tax_eq - yr_start
            if g > 2_500_000.0 / 1_400.0:
                tax_eq -= (g - 2_500_000.0 / 1_400.0) * 0.22
            yr_start = tax_eq
            cur_yr = d[:4]

        # Overnight gap
        gap_r = 0.0
        drifted: Dict[str, float] = {}
        for s, w in held_w.items():
            c0, o1 = bars[s][d_prev]["c"], bars[s][d]["o"]
            rg = (o1 / c0) - 1.0 if c0 > 0 and o1 > 0 else 0.0
            gap_r += w * rg
            drifted[s] = w * (1.0 + rg)
        cur_w = {s: v / max(1e-6, 1.0 + gap_r) for s, v in drifted.items() if abs(v) > 1e-6}
        eq_open = eq * (1.0 + gap_r)

        # Strictly D-1 Core signals
        closes_core = {s: [bars[s][x]["c"] for x in dates[max(0, idx - 252):idx]] for s in ("SPY", "QQQ", "TLT", "GLD", "XLK")}
        w_p1, regime = pe.compute_targets(closes_core)
        w_p2 = pr.compute_targets(closes_core)

        # Optional DD scale (only if HWM throttle enabled)
        if eq_open > peak:
            peak = eq_open
        dd_open = (eq_open / peak) - 1.0
        if no_hwm_trap:
            dd_scale = 1.0
        elif dd_open <= -0.10:
            dd_scale = 0.25
        elif dd_open <= -0.05:
            dd_scale = 0.50
        else:
            dd_scale = 1.0

        regime_flip = (not is_inc) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        cadence = is_inc or (last_reb is None) or ((step_n - last_reb) >= rebalance_days)
        day_cost = 0.0

        if cadence or regime_flip:
            # Core 60/40 block
            w_core: Dict[str, float] = {}
            for s, v in w_p1.items():
                w_core[s] = w_core.get(s, 0.0) + 0.60 * v * dd_scale
            for s, v in w_p2.items():
                w_core[s] = w_core.get(s, 0.0) + 0.40 * v * dd_scale

            # Optional 200d SMA rate-hike shield on TLT inside Core
            if bond_sma_shield and "TLT" in w_core:
                tlt_c = _trailing_closes(bars, "TLT", dates, idx, 201)
                if tlt_c and tlt_c[-1] < (sum(tlt_c[-200:]) / 200.0):
                    w_core.pop("TLT", None)

            # Satellite Pod B Macro-TSMOM Cash (100% cash-account SH/TBF)
            w_mac = _pod_b_macro_tsmom(bars, dates, idx, allow_direct_short=False) if macro_w > 0 else {}

            # Cross-pod netting!
            tgt: Dict[str, float] = {}
            for s, v in w_core.items():
                tgt[s] = tgt.get(s, 0.0) + core_w * v
            for s, v in w_mac.items():
                if d in bars.get(s, {}):
                    tgt[s] = tgt.get(s, 0.0) + macro_w * v

            # Optional continuous D-1 vol targeting (strict Reg T cap <= max_gross!)
            if target_vol > 0.0 and tgt:
                v20 = _portfolio_vol_d1(bars, dates, idx, tgt, 20)
                v60 = _portfolio_vol_d1(bars, dates, idx, tgt, 60)
                vols = [v for v in (v20, v60) if v and v > 0.02]
                pvol = max(vols) if vols else 0.07
                g_cur = max(sum(abs(v) for v in tgt.values()), 0.25)
                sc = min(max_gross / g_cur, max(0.35, target_vol / pvol))
                if regime == "HIGH_STRESS":
                    sc = min(sc, 1.0 / g_cur)  # De-lever back <=1.0x during HIGH_STRESS
                tgt = {s: v * sc for s, v in tgt.items()}

            cap_s = min(0.45, 0.35 * max(1.0, max_gross))
            tgt = {s: min(cap_s, v) for s, v in tgt.items() if v > 1e-4}
            g_t = sum(abs(v) for v in tgt.values())
            cap_g = 0.99 if max_gross <= 1.0 else max_gross
            if g_t > cap_g:
                tgt = {s: v * (cap_g / g_t) for s, v in tgt.items()}

            # No-trade band
            new_w: Dict[str, float] = {}
            for s in sorted((set(cur_w.keys()) | set(tgt.keys())) - {CASH_SYM}):
                c, t = cur_w.get(s, 0.0), tgt.get(s, 0.0)
                eff = t if (is_inc or (c > 1e-4 and t <= 1e-4) or (c <= 1e-4 and t >= 0.02) or abs(t - c) > no_trade_band) else c
                if eff > 1e-4:
                    new_w[s] = round(eff, 5)
            gr = sum(abs(v) for v in new_w.values())
            if gr > cap_g:
                new_w = {s: round(v * (cap_g / gr), 5) for s, v in new_w.items()}
                gr = sum(abs(v) for v in new_w.values())

            # BIL idle cash sweep
            idle = max(0.0, 0.99 - gr)
            cb = cur_w.get(CASH_SYM, 0.0)
            eff_b = idle if (abs(idle - cb) > 0.03 or (cb < 1e-4 and idle >= 0.02) or idle < 0.02) else min(cb, max(0.0, 0.995 - gr))
            if eff_b >= 0.02:
                new_w[CASH_SYM] = round(eff_b, 5)

            last_reb = step_n
            for s in sorted(set(cur_w.keys()) | set(new_w.keys())):
                dw = new_w.get(s, 0.0) - cur_w.get(s, 0.0)
                if abs(dw) <= 1e-4:
                    continue
                total_to += abs(dw)
                day_cost += abs(dw) * eq_open * cost_rate
        else:
            new_w = dict(cur_w)

        # Intraday
        intra_r = 0.0
        end_raw: Dict[str, float] = {}
        for s, w in new_w.items():
            o1, c1 = bars[s][d]["o"], bars[s][d]["c"]
            ri = (c1 / o1) - 1.0 if o1 > 0 and c1 > 0 else 0.0
            intra_r += w * ri
            end_raw[s] = w * (1.0 + ri)

        # Dynamic margin interest if gross > 1.0
        borrowed = max(0.0, sum(abs(v) for v in new_w.values()) - 1.0)
        rf_ann = _estimate_rf_d1(bars, dates, idx)
        m_drag = borrowed * ((rf_ann + margin_spread) / 252.0) if borrowed > 1e-5 else 0.0
        total_int += eq_open * m_drag

        day_ret = (1.0 + gap_r) * (1.0 + intra_r) - 1.0 - (day_cost / eq) - m_drag
        eq_close = max(1.0, eq * (1.0 + day_ret))
        tax_eq = max(1.0, tax_eq * (1.0 + day_ret))
        total_cost += day_cost

        if eq_close > peak:
            peak = eq_close
        max_dd = min(max_dd, (eq_close / peak) - 1.0)

        held_w = {s: v / max(1e-6, 1.0 + intra_r - m_drag) for s, v in end_raw.items() if abs(v) > 1e-5}
        eg = sum(abs(v) for s, v in held_w.items() if s != CASH_SYM)
        if eg > 2.0:
            regt_viol += 1
        if eg > 1.0:
            min_eq_ratio = min(min_eq_ratio, 1.0 / eg)

        eq = eq_close
        prev_regime = regime
        daily_rets.append(day_ret)
        daily_dates.append(d)
        curve.append((d, eq_close))

    g_fin = tax_eq - yr_start
    if g_fin > 2_500_000.0 / 1_400.0:
        tax_eq -= (g_fin - 2_500_000.0 / 1_400.0) * 0.22

    n = len(daily_rets)
    yrs = n / 252.0
    cagr = ((eq / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0
    tax_cagr = ((tax_eq / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0
    sd = statistics.stdev(daily_rets)
    sr = ((sum(daily_rets) / n) / sd) * math.sqrt(252.0)
    ex_r = [daily_rets[k] - ((bars[CASH_SYM][daily_dates[k]]["c"] / bars[CASH_SYM][daily_dates[k - 1]]["c"]) - 1.0) for k in range(1, n)]
    ex_sr = ((sum(ex_r) / len(ex_r)) / statistics.stdev(ex_r)) * math.sqrt(252.0)
    dsr = deflated_sharpe_ratio(ex_r, n_trials=13)

    def sub(a: str, b: str) -> dict:
        ii = [i for i, x in enumerate(daily_dates) if a <= x <= b]
        if len(ii) < 20:
            return {"ret_pct": 0.0, "cagr_pct": 0.0, "ex_sr": 0.0, "mdd_pct": 0.0}
        v0, v1 = curve[ii[0]][1], curve[ii[-1]][1]
        sy = len(ii) / 252.0
        cg = ((v1 / v0) ** (1.0 / sy) - 1.0) * 100.0
        pk, md = v0, 0.0
        for i in ii:
            pk = max(pk, curve[i][1])
            md = min(md, curve[i][1] / pk - 1.0)
        se = [daily_rets[i] - ((bars[CASH_SYM][daily_dates[i]]["c"] / bars[CASH_SYM][daily_dates[i - 1]]["c"]) - 1.0) for i in ii if i > 0]
        xs = ((sum(se) / len(se)) / statistics.stdev(se)) * math.sqrt(252.0) if len(se) > 10 and statistics.stdev(se) > 1e-12 else 0.0
        return {"ret_pct": round((v1 / v0 - 1.0) * 100.0, 1), "cagr_pct": round(cg, 2), "ex_sr": round(xs, 2), "mdd_pct": round(md * 100.0, 2)}

    return {
        "name": name,
        "cost_bps": cost_bps,
        "end_equity_usd": round(eq, 2),
        "cagr_pct": round(cagr, 2),
        "after_tax_cagr_pct": round(tax_cagr, 2),
        "ann_vol_pct": round(sd * math.sqrt(252.0) * 100.0, 2),
        "sharpe": round(sr, 2),
        "excess_sharpe": round(ex_sr, 2),
        "dsr_n13": dsr,
        "mdd_pct": round(max_dd * 100.0, 2),
        "to_x": round(total_to / yrs, 2),
        "margin_int_usd": round(total_int, 2),
        "regt_viol": regt_viol,
        "min_eq_ratio": round(min_eq_ratio, 3),
        "2008_gfc": sub("2008-06-02", "2009-03-31"),
        "2022_shock": sub("2022-01-01", "2022-12-31"),
        "2022_2026": sub("2022-01-01", "2026-12-04"),
        "_daily_dates": daily_dates,
        "_daily_rets": daily_rets,
    }


def corr_by_date(dates_a: List[str], rets_a: List[float], dates_b: List[str], rets_b: List[float]) -> Tuple[float, int]:
    """Compute Pearson correlation strictly on identical overlapping ISO dates (prevents off-by-one lag bugs)."""
    map_a = dict(zip(dates_a, rets_a))
    map_b = dict(zip(dates_b, rets_b))
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    if len(common) < 2:
        return 0.0, len(common)
    a = [map_a[d] for d in common]
    b = [map_b[d] for d in common]
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((a[i] - ma) * (b[i] - mb) for i in range(len(common)))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return (num / den if den > 1e-12 else 0.0), len(common)


def main() -> None:
    syms = sorted(set(ALL_SECTORS) | set(GLOBAL_EQ) | set(MACRO_TSMOM_SYMS) | {CASH_SYM, "QQQ"} | set(INVERSE_MAP.values()))
    bars = load_bars(CACHE_DIR, syms)
    START, END = "2008-06-02", "2026-12-04"

    # Compute date-aligned correlation between Core v1.2 and Pod B Macro-TSMOM Cash
    ds_core, r_core, _ = run_core_daily_series(bars, START, END, 8.0)
    sat_only = run_ensemble_engine(bars, "sat_pod_b_macro_cash", 0.0, 1.0, START, END, cost_bps=8.0, no_hwm_trap=True, rebalance_days=21, no_trade_band=0.05)
    c_val, n_overlap = corr_by_date(ds_core, r_core, sat_only["_daily_dates"], sat_only["_daily_rets"])
    print(f"Date-Aligned Correlation(Core v1.2, Pod B Macro-TSMOM Cash) = {c_val:+.3f} (overlap={n_overlap} days)\n")

    configs = [
        # 1. Exact Core v1.2 baseline (5d cadence, HWM -5/-10%)
        dict(name="0_core_v1_2_exact", core_w=1.0, macro_w=0.0, target_vol=0.0, max_gross=1.0, bond_sma_shield=False, no_hwm_trap=False, rebalance_days=5, no_trade_band=0.03),
        # 2. Satellite Gate Test: Core 70% + Pod B Macro-TSMOM Cash 30% (1.0x Cash, with HWM)
        dict(name="1_core70_macro30_1x_cash", core_w=0.70, macro_w=0.30, target_vol=0.0, max_gross=1.0, bond_sma_shield=False, no_hwm_trap=False, rebalance_days=10, no_trade_band=0.04),
        # 3. Low-Churn Upgraded Core (No-HWM Trap + Bond 200d SMA Shield, 10d cadence, 1.0x Cash)
        dict(name="2_core_nohwm_sma200_1x_cash", core_w=1.0, macro_w=0.0, target_vol=0.0, max_gross=1.0, bond_sma_shield=True, no_hwm_trap=True, rebalance_days=10, no_trade_band=0.04),
        # 4. Low-Churn Ensemble: Core-Upgraded 70% + Pod B Macro-TSMOM Cash 30% (1.0x Cash)
        dict(name="3_upgraded70_macro30_1x_cash", core_w=0.70, macro_w=0.30, target_vol=0.0, max_gross=1.0, bond_sma_shield=True, no_hwm_trap=True, rebalance_days=10, no_trade_band=0.04),
        # 5. Capital-Efficient 1.5x (IBKR Margin BIL+1.5%, strict Reg T <= 1.85x, target vol 11%)
        dict(name="4_upgraded70_macro30_1_5x_ibkr", core_w=0.70, macro_w=0.30, target_vol=0.11, max_gross=1.85, margin_spread=0.015, bond_sma_shield=True, no_hwm_trap=True, rebalance_days=10, no_trade_band=0.05),
        # 6. Capital-Efficient 1.5x (Futures Financing BIL+0.4%, strict Reg T <= 1.85x, target vol 11%)
        dict(name="5_upgraded70_macro30_1_5x_fut", core_w=0.70, macro_w=0.30, target_vol=0.11, max_gross=1.85, margin_spread=0.004, bond_sma_shield=True, no_hwm_trap=True, rebalance_days=10, no_trade_band=0.05),
        # 7. Growth 1.8x (Futures Financing BIL+0.4%, strict Reg T <= 1.95x, target vol 14%)
        dict(name="6_upgraded70_macro30_1_8x_fut", core_w=0.70, macro_w=0.30, target_vol=0.14, max_gross=1.95, margin_spread=0.004, bond_sma_shield=True, no_hwm_trap=True, rebalance_days=10, no_trade_band=0.05),
    ]

    saved = {"correlation_core_vs_macro_cash": round(c_val, 3), "8bp": [], "26bp": []}
    for bps, label in ((8.0, "8bp"), (26.0, "26bp")):
        print(f"=== TRIAL #13 ENSEMBLE MATRIX ({label}/side, {START}..{END}, 18.5y) ===")
        for kw in configs:
            r = run_ensemble_engine(bars, start_date=START, end_date=END, cost_bps=bps, **kw)
            r_clean = {k: v for k, v in r.items() if not k.startswith("_")}
            saved[label].append(r_clean)
            print(
                f"{r['name']:30s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:5.2f}% (Tax={r['after_tax_cagr_pct']:4.2f}%) | "
                f"Vol={r['ann_vol_pct']:5.2f}% | SR={r['sharpe']:4.2f} (Ex={r['excess_sharpe']:4.2f}, DSR={r['dsr_n13']:.2f}) | "
                f"MDD={r['mdd_pct']:7.2f}% | TO={r['to_x']:4.2f}x | RegT={r['regt_viol']} | "
                f"2008={r['2008_gfc']['ret_pct']:+5.1f}% | 2022={r['2022_shock']['ret_pct']:+5.1f}% | "
                f"22-26={r['2022_2026']['cagr_pct']:+5.2f}% (ExSR {r['2022_2026']['ex_sr']:+.2f})"
            )
        print()

    OUT_JSON.write_text(json.dumps(saved, indent=2), encoding="utf-8")
    print(f"[SAVED] {OUT_JSON}")


if __name__ == "__main__":
    main()
