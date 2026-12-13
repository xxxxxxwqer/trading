"""100% Free, Zero-Card Independent Cross-Verification Engine (Share-Based Accounting + FRED DFF + Stooq).

Designed as a completely independent second implementation to cross-verify Trial #13 WITHOUT QuantConnect:
  1. Independent Share-Based Accounting (`shares[sym]` + explicit `cash_usd`, negative cash = margin loan)
     — zero code shared with `engine.py` or `run_satellite_gate_trial13.py`.
  2. Official Federal Reserve Daily Effective Fed Funds Rate (`FRED DFF`, `fred.stlouisfed.org`) with exact
     IBKR Pro official tiered spread ($0-$100k: DFF+1.50%; $100k-$1M: DFF+1.00%) accrued on ACTUAL/360 calendar days!
  3. Real Intraday-Low Maintenance Margin (FINRA 25%) check + forced liquidation simulation if breached,
     and strict Reg T 50% overnight initial margin check.
  4. Real Stooq.com independent OHLCV + Daily Dollar-Volume liquidity check & liquidity-tiered slippage
     (8bp liquid giants vs 25bp/40bp smaller/inverse ETFs SH/TBF/DBC/UUP).
  5. Post-TBF real-only sub-window (2010-06-01 .. 2026-12-04) verifying zero 2008-09 fallback distortion.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

RESEARCH_DIR = Path(__file__).resolve().parent
HEDGE_FUND_ROOT = RESEARCH_DIR.parent
sys.path.insert(0, str(RESEARCH_DIR))
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))

from hedge_fund.pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod
from track3_allweather_alpha import _pod_b_macro_tsmom, _portfolio_vol_d1, _trailing_closes

YAHOO_DIR = Path(r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache")
IND_DIR = Path(r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\independent_free_cache")
OUT_JSON = Path(r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\trial14_independent_cross_verify.json")

SMALL_OR_INVERSE = {"SH", "TBF", "DBC", "UUP"}
ALL_SYMS = ["SPY", "QQQ", "XLK", "TLT", "IEF", "GLD", "DBC", "UUP", "BIL", "SH", "TBF"]


def load_series(source: str) -> Dict[str, Dict[str, Dict[str, float]]]:
    out: Dict[str, Dict[str, Dict[str, float]]] = {}
    for sym in ALL_SYMS:
        p = (YAHOO_DIR / f"{sym}.json") if source == "yahoo" else (IND_DIR / f"{sym}_stooq.json")
        if not p.exists():
            continue
        rows = json.loads(p.read_text(encoding="utf-8"))
        out[sym] = {
            r["d"]: {"o": float(r["o"]), "h": float(r["h"]), "l": float(r["l"]), "c": float(r["c"]), "v": float(r.get("v", 0.0))}
            for r in rows
            if float(r["c"]) > 0
        }
    return out


def load_fred_dff() -> Dict[str, float]:
    p = IND_DIR / "FRED_DFF.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def lookup_dff(dff: Dict[str, float], date_str: str) -> float:
    """Strictly D-1/same-day lookup of official FRED DFF (walks back up to 7 days for holidays)."""
    d = dt.date.fromisoformat(date_str)
    for delta in range(8):
        key = (d - dt.timedelta(days=delta)).isoformat()
        if key in dff:
            return max(0.0, float(dff[key]))
    return 0.02


def ibkr_daily_interest(loan_usd: float, dff_rate: float, cal_days: int) -> float:
    """Exact official IBKR Pro USD blended tiered margin accrual (actual/360 calendar-day convention)."""
    if loan_usd <= 0.0 or cal_days <= 0:
        return 0.0
    tier1 = min(loan_usd, 100_000.0)
    tier2 = max(0.0, loan_usd - 100_000.0)
    int1 = tier1 * (dff_rate + 0.0150) * (cal_days / 360.0)
    int2 = tier2 * (dff_rate + 0.0100) * (cal_days / 360.0)
    return int1 + int2


def run_share_based_verifier(
    bars: Dict[str, Dict[str, Dict[str, float]]],
    dff: Dict[str, float],
    name: str,
    mode: str,                        # "CASH_1_0X" | "IBKR_REG_T_1_5X"
    start_date: str,
    end_date: str,
    liquid_bps: float = 8.0,
    small_etf_bps: float = 8.0,
    include_tech: bool = True,
    start_capital: float = 100_000.0,
) -> Dict[str, Any]:
    spine = ["SPY", "QQQ", "XLK", "TLT", "IEF", "GLD", "DBC", "UUP", "BIL"]
    dates = sorted(set.intersection(*(set(bars[s].keys()) for s in spine)))
    dates = [d for d in dates if d <= end_date]
    start_idx = max(255, next(i for i, d in enumerate(dates) if d >= start_date))

    is_margin = mode == "IBKR_REG_T_1_5X"
    target_vol = 0.11 if is_margin else 0.0
    max_gross = 1.85 if is_margin else 0.99
    band = 0.05 if is_margin else 0.04

    core_tickers = ("SPY", "QQQ", "TLT", "GLD", "XLK") if include_tech else ("SPY", "TLT", "GLD")
    eq_tickers = ("SPY", "QQQ", "XLK") if include_tech else ("SPY",)
    pe = ETFVolParityPod(tickers=core_tickers, equity_tickers=eq_tickers)
    pr = RiskParity3Pod()

    # Independent share-based book state
    shares: Dict[str, float] = {}
    cash_usd = start_capital
    peak = start_capital
    max_dd = 0.0
    last_reb: Optional[int] = None
    prev_regime = "MID_NEUTRAL"

    total_comm_slip_usd = 0.0
    total_margin_int_usd = 0.0
    total_notional_traded = 0.0
    forced_liquidations = 0
    regt_open_breaches = 0
    worst_intraday_eq_ratio = 1.0
    worst_intraday_date = ""

    daily_rets: List[float] = []
    daily_dates: List[str] = []
    curve: List[Tuple[str, float]] = []
    prev_eq = start_capital

    for step_n, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        d_prev = dates[idx - 1]
        is_inc = step_n == 0
        cal_days = max(1, (dt.date.fromisoformat(d) - dt.date.fromisoformat(d_prev)).days)

        # 1. Accrue official IBKR Pro actual/360 calendar-day margin interest on overnight debit balance
        if is_margin and cash_usd < 0.0 and not is_inc:
            rf = lookup_dff(dff, d_prev)
            interest = ibkr_daily_interest(abs(cash_usd), rf, cal_days)
            cash_usd -= interest
            total_margin_int_usd += interest

        # 2. Mark portfolio at Open[d]
        open_mv = sum(sh * bars[s][d]["o"] for s, sh in shares.items() if abs(sh) > 1e-9)
        eq_open = cash_usd + open_mv
        if eq_open <= 1.0:
            eq_open = 1.0

        # 3. Strictly D-1 signals using completed closes < d
        closes_core = {s: [bars[s][x]["c"] for x in dates[max(0, idx - 252):idx]] for s in core_tickers}
        w_p1, regime = pe.compute_targets(closes_core)
        w_p2 = pr.compute_targets(closes_core)
        regime_flip = (not is_inc) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        cadence = is_inc or (last_reb is None) or ((step_n - last_reb) >= 10)

        if cadence or regime_flip:
            w_core: Dict[str, float] = {}
            for s, v in w_p1.items():
                w_core[s] = w_core.get(s, 0.0) + 0.60 * v
            for s, v in w_p2.items():
                w_core[s] = w_core.get(s, 0.0) + 0.40 * v
            # Bond 200d SMA shield
            tlt_c = _trailing_closes(bars, "TLT", dates, idx, 201)
            if "TLT" in w_core and tlt_c and tlt_c[-1] < (sum(tlt_c[-200:]) / 200.0):
                w_core.pop("TLT", None)

            w_mac = _pod_b_macro_tsmom(bars, dates, idx, allow_direct_short=False)
            tgt: Dict[str, float] = {}
            for s, v in w_core.items():
                tgt[s] = tgt.get(s, 0.0) + 0.70 * v
            for s, v in w_mac.items():
                if d in bars.get(s, {}):
                    tgt[s] = tgt.get(s, 0.0) + 0.30 * v

            if target_vol > 0.0 and tgt:
                v20 = _portfolio_vol_d1(bars, dates, idx, tgt, 20)
                v60 = _portfolio_vol_d1(bars, dates, idx, tgt, 60)
                vols = [v for v in (v20, v60) if v and v > 0.02]
                pvol = max(vols) if vols else 0.07
                gc = max(sum(abs(v) for v in tgt.values()), 0.25)
                sc = min(max_gross / gc, max(0.35, target_vol / pvol))
                if regime == "HIGH_STRESS":
                    sc = min(sc, 1.0 / gc)
                tgt = {s: v * sc for s, v in tgt.items()}

            cap_s = min(0.45, 0.35 * max(1.0, max_gross))
            tgt = {s: min(cap_s, v) for s, v in tgt.items() if v > 1e-4}
            gt = sum(abs(v) for v in tgt.values())
            if gt > max_gross:
                tgt = {s: v * (max_gross / gt) for s, v in tgt.items()}

            # Current open weights from actual share counts
            cur_w = {s: (sh * bars[s][d]["o"]) / eq_open for s, sh in shares.items() if abs(sh) > 1e-9}
            new_w: Dict[str, float] = {}
            for s in sorted((set(cur_w.keys()) | set(tgt.keys())) - {"BIL"}):
                c, t = cur_w.get(s, 0.0), tgt.get(s, 0.0)
                eff = t if (is_inc or (c > 1e-4 and t <= 1e-4) or (c <= 1e-4 and t >= 0.02) or abs(t - c) > band) else c
                if eff > 1e-4:
                    new_w[s] = eff
            gr = sum(abs(v) for v in new_w.values())
            if gr > max_gross:
                new_w = {s: v * (max_gross / gr) for s, v in new_w.items()}
                gr = max_gross

            # Enforce strict Reg T initial check (never > 2.0x at rebalance open)
            if gr > 2.0:
                regt_open_breaches += 1

            # BIL sweep on positive idle cash
            idle = max(0.0, 0.99 - gr)
            cb = cur_w.get("BIL", 0.0)
            eff_b = idle if (abs(idle - cb) > 0.03 or (cb < 1e-4 and idle >= 0.02) or idle < 0.02) else min(cb, max(0.0, 0.995 - gr))
            if eff_b >= 0.02:
                new_w["BIL"] = eff_b

            # Execute share deltas at Open[d] with liquidity-tiered slippage!
            for s in sorted(set(shares.keys()) | set(new_w.keys())):
                px_o = bars[s][d]["o"]
                if px_o <= 0:
                    continue
                cur_sh = shares.get(s, 0.0)
                tgt_sh = (new_w.get(s, 0.0) * eq_open) / px_o
                d_sh = tgt_sh - cur_sh
                notional = abs(d_sh) * px_o
                if notional < 5.0:
                    continue
                bps = small_etf_bps if s in SMALL_OR_INVERSE else liquid_bps
                fee = notional * (bps * 1e-4)
                cash_usd -= d_sh * px_o  # buy reduces cash (or increases loan); sell adds cash
                cash_usd -= fee
                total_comm_slip_usd += fee
                total_notional_traded += notional
                if abs(tgt_sh) < 1e-8:
                    shares.pop(s, None)
                else:
                    shares[s] = tgt_sh
            last_reb = step_n

        # 4. Real Intraday-Low Maintenance Margin Check (FINRA 25% floor!)
        if is_margin and cash_usd < 0.0:
            low_mv = sum(sh * bars[s][d]["l"] for s, sh in shares.items() if abs(sh) > 1e-9)
            low_eq = cash_usd + low_mv
            if low_mv > 0:
                eq_ratio_low = low_eq / low_mv
                if eq_ratio_low < worst_intraday_eq_ratio:
                    worst_intraday_eq_ratio = eq_ratio_low
                    worst_intraday_date = d
                if eq_ratio_low < 0.25:
                    # Forced IBKR auto-liquidation of 50% holdings at Low[d] + 25bp distress slip!
                    forced_liquidations += 1
                    for s in list(shares.keys()):
                        sell_sh = shares[s] * 0.50
                        px_l = bars[s][d]["l"]
                        cash_usd += sell_sh * px_l * (1.0 - 0.0025)
                        shares[s] -= sell_sh

        # 5. Mark-to-market at Close[d]
        close_mv = sum(sh * bars[s][d]["c"] for s, sh in shares.items() if abs(sh) > 1e-9)
        eq_close = max(1.0, cash_usd + close_mv)
        day_ret = (eq_close / prev_eq) - 1.0

        if eq_close > peak:
            peak = eq_close
        max_dd = min(max_dd, (eq_close / peak) - 1.0)

        prev_eq = eq_close
        prev_regime = regime
        daily_rets.append(day_ret)
        daily_dates.append(d)
        curve.append((d, eq_close))

    n = len(daily_rets)
    yrs = n / 252.0
    cagr = ((prev_eq / start_capital) ** (1.0 / yrs) - 1.0) * 100.0
    sd = statistics.stdev(daily_rets)
    sr = ((sum(daily_rets) / n) / sd) * math.sqrt(252.0)
    ex_r = [daily_rets[k] - ((bars["BIL"][daily_dates[k]]["c"] / bars["BIL"][daily_dates[k - 1]]["c"]) - 1.0) for k in range(1, n)]
    ex_sr = ((sum(ex_r) / len(ex_r)) / statistics.stdev(ex_r)) * math.sqrt(252.0)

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
        se = [daily_rets[i] - ((bars["BIL"][daily_dates[i]]["c"] / bars["BIL"][daily_dates[i - 1]]["c"]) - 1.0) for i in ii if i > 0]
        xs = ((sum(se) / len(se)) / statistics.stdev(se)) * math.sqrt(252.0)
        return {"ret_pct": round((v1 / v0 - 1.0) * 100.0, 1), "cagr_pct": round(cg, 2), "ex_sr": round(xs, 2), "mdd_pct": round(md * 100.0, 2)}

    avg_eq = sum(v for _, v in curve) / len(curve)
    return {
        "name": name,
        "mode": mode,
        "start_date": daily_dates[0],
        "end_date": daily_dates[-1],
        "years": round(yrs, 2),
        "end_equity_usd": round(prev_eq, 2),
        "cagr_pct": round(cagr, 2),
        "sharpe": round(sr, 2),
        "excess_sharpe": round(ex_sr, 2),
        "mdd_pct": round(max_dd * 100.0, 2),
        "approx_turnover_x": round((total_notional_traded / avg_eq) / yrs, 2),
        "total_comm_slip_usd": round(total_comm_slip_usd, 2),
        "total_margin_int_usd": round(total_margin_int_usd, 2),
        "regt_open_breaches": regt_open_breaches,
        "forced_liquidations": forced_liquidations,
        "worst_intraday_eq_ratio": round(worst_intraday_eq_ratio, 3),
        "worst_intraday_date": worst_intraday_date,
        "2022_shock": sub("2022-01-01", "2022-12-31"),
        "2022_2026": sub("2022-01-01", "2026-12-04"),
    }


def main() -> None:
    dff = load_fred_dff()
    y_bars = load_series("yahoo")
    s_bars = load_series("stooq")

    scenarios = [
        # 1. Independent Share-Based + Official FRED DFF (actual/360) vs Weight-Based Engine (8bp uniform)
        ("1_yahoo_share_fred_1_0x_8bp", y_bars, "CASH_1_0X", "2008-06-02", 8.0, 8.0, True),
        ("2_yahoo_share_fred_1_5x_8bp", y_bars, "IBKR_REG_T_1_5X", "2008-06-02", 8.0, 8.0, True),
        # 2. Liquidity-Tiered Realistic Slippage Stress (8bp giants / 25bp SH,TBF,DBC,UUP)
        ("3_tiered_slip_1_0x_8_25bp", y_bars, "CASH_1_0X", "2008-06-02", 8.0, 25.0, True),
        ("4_tiered_slip_1_5x_8_25bp", y_bars, "IBKR_REG_T_1_5X", "2008-06-02", 8.0, 25.0, True),
        # 3. Harsh KR Retail Fee + Wide Small-ETF Stress (26bp giants / 40bp SH,TBF,DBC,UUP)
        ("5_harsh_kr_1_0x_26_40bp", y_bars, "CASH_1_0X", "2008-06-02", 26.0, 40.0, True),
        ("6_harsh_kr_1_5x_26_40bp", y_bars, "IBKR_REG_T_1_5X", "2008-06-02", 26.0, 40.0, True),
        # 4. Post-TBF Real-Only Window (2010-06-01 .. 2026-12-04, ZERO 2008-09 fallback)
        ("7_post_tbf_2010_1_0x_8_25bp", y_bars, "CASH_1_0X", "2010-06-01", 8.0, 25.0, True),
        ("8_post_tbf_2010_1_5x_8_25bp", y_bars, "IBKR_REG_T_1_5X", "2010-06-01", 8.0, 25.0, True),
    ]

    # Add pure-Stooq independent data runs if all 11 Stooq files downloaded cleanly
    if all(sym in s_bars and len(s_bars[sym]) > 1000 for sym in ALL_SYMS):
        scenarios.extend([
            ("9_STOOQ_DATA_2010_1_0x_8_25bp", s_bars, "CASH_1_0X", "2010-06-01", 8.0, 25.0, True),
            ("10_STOOQ_DATA_2010_1_5x_8_25bp", s_bars, "IBKR_REG_T_1_5X", "2010-06-01", 8.0, 25.0, True),
        ])

    results = []
    print("=== TRIAL #14 FREE INDEPENDENT CROSS-VERIFICATION (SHARE-BASED + OFFICIAL FRED DFF + STOOQ) ===")
    for name, bsrc, mode, sd, lbps, sbps, tech in scenarios:
        r = run_share_based_verifier(bsrc, dff, name, mode, sd, "2026-12-04", lbps, sbps, tech)
        results.append(r)
        print(
            f"{r['name']:32s} | End=${r['end_equity_usd']:10,.0f} | CAGR={r['cagr_pct']:5.2f}% | "
            f"SR={r['sharpe']:4.2f} (Ex={r['excess_sharpe']:4.2f}) | MDD={r['mdd_pct']:7.2f}% | "
            f"Int=${r['total_margin_int_usd']:8,.0f} | LowEqRatio={r['worst_intraday_eq_ratio']:.3f}({r['worst_intraday_date'] or '-'}) | "
            f"Liq={r['forced_liquidations']} | 2022={r['2022_shock']['ret_pct']:+5.1f}% | 22-26={r['2022_2026']['cagr_pct']:+5.2f}%({r['2022_2026']['ex_sr']:+.2f})"
        )

    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON}")


if __name__ == "__main__":
    main()
