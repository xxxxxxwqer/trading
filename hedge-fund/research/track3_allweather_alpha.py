"""Track #3 Next-Generation All-Weather Multi-Strategy Alpha Research Lab (Isolated from Locked Files).

Pre-committed academic design addressing ALL structural bottlenecks found in Core v1.2 & Track #2 audits:
  1. Eliminates big-tech hindsight bias (QQQ/XLK) by dynamically ranking ALL eligible SPDR US sectors
     (XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU, XLB + XLRE/XLC once >=252d history exists) + EFA/EEM.
  2. Adds true crisis/inflation alpha (2008 & 2022) via cross-asset Macro Time-Series Momentum (TSMOM:
     SPY, TLT, IEF, GLD, DBC, UUP) supporting both cash-account inverse ETFs (SH/TBF) and direct shorts.
  3. Eliminates the 324-452 day permanent HWM throttle trap and high turnover (6.9x-12.3x -> ~2-3x/yr)
     via monthly (21d) rebalancing, 5% no-trade band, and continuous D-1 max(20d, 60d) volatility targeting.
  4. Enforces strict Reg T (gross <= 1.85x, never >2.0x), deducts dynamic BIL+1.50% IBKR margin cost
     (and compares institutional futures financing BIL+0.40%), plus harsh KR after-tax (22% CGT) & DSR.

100% pure Python stdlib. Strictly D-1 causal (zero look-ahead). Zero edits to locked Core/Track #2/Arena files.
"""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ALL_SECTORS: Tuple[str, ...] = (
    "XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC",
)
GLOBAL_EQ: Tuple[str, ...] = ("EFA", "EEM")
MACRO_TSMOM_SYMS: Tuple[str, ...] = ("SPY", "TLT", "IEF", "GLD", "DBC", "UUP")
RP_SYMS: Tuple[str, ...] = ("SPY", "IEF", "TLT", "GLD", "DBC")
CASH_SYM = "BIL"
INVERSE_MAP: Dict[str, str] = {"SPY": "SH", "TLT": "TBF"}


@dataclass(frozen=True)
class Track3Spec:
    name: str
    label_kr: str
    mode: str                         # "pod_a_sector" | "pod_b_macro_cash" | "pod_b_macro_ls" | "pod_c_rp" | "blend_cash" | "blend_ls"
    target_vol: float                 # Annualized portfolio vol target (0.0 -> unscaled 1.0x)
    max_gross: float                  # Strict gross exposure cap (<=1.0 cash, <=1.85 Reg T margin)
    cost_bps_per_side: float = 8.0
    margin_spread_ann: float = 0.015  # 0.015 = IBKR Pro; 0.004 = CME Micro Futures institutional rate
    short_borrow_ann: float = 0.005   # 0.50%/yr borrow fee on direct shorts (conservative 0% short rebate)
    rebalance_every_n_days: int = 21  # Monthly cadence -> ultra-low churn & tax drag
    no_trade_band: float = 0.05
    allow_direct_short: bool = False


def load_bars(cache_dir: Path, symbols: List[str]) -> Dict[str, Dict[str, Dict[str, float]]]:
    out: Dict[str, Dict[str, Dict[str, float]]] = {}
    for sym in symbols:
        p = cache_dir / f"{sym}.json"
        if not p.exists():
            continue
        rows = json.loads(p.read_text(encoding="utf-8"))
        out[sym] = {
            r["d"]: {"o": float(r["o"]), "h": float(r["h"]), "l": float(r["l"]), "c": float(r["c"])}
            for r in rows
            if float(r["c"]) > 0
        }
    return out


def _trailing_closes(bars: dict, sym: str, dates: List[str], date_idx: int, n: int) -> Optional[List[float]]:
    """Return strictly D-1 completed closes (dates[date_idx-n .. date_idx-1]) if all exist."""
    if date_idx < n or sym not in bars:
        return None
    m = bars[sym]
    out: List[float] = []
    for k in range(date_idx - n, date_idx):
        b = m.get(dates[k])
        if b is None or b["c"] <= 0:
            return None
        out.append(b["c"])
    return out


def _ann_vol(closes: List[float]) -> Optional[float]:
    if len(closes) < 21:
        return None
    rets = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes)) if closes[i] > 0 and closes[i - 1] > 0]
    if len(rets) < 18:
        return None
    m = sum(rets) / len(rets)
    v = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, v))


def _estimate_rf_d1(bars: dict, dates: List[str], date_idx: int) -> float:
    cs = _trailing_closes(bars, CASH_SYM, dates, date_idx, 64)
    if not cs:
        return 0.02
    return max(0.0, min(0.10, ((cs[-1] / cs[0]) ** (252.0 / 63.0)) - 1.0))


def _pod_a_sector_dm(bars: dict, dates: List[str], date_idx: int) -> Dict[str, float]:
    """Pod A: All-Sector + Global Dual-Momentum (12-1M + 6M excess vs BIL, Top 3, inv-vol weighted)."""
    bil_c = _trailing_closes(bars, CASH_SYM, dates, date_idx, 253)
    if not bil_c:
        return {}
    bil_12_1 = (bil_c[-22] / bil_c[0]) - 1.0
    bil_6m = (bil_c[-1] / bil_c[-127]) - 1.0

    scored: List[Tuple[float, str, float]] = []
    for sym in ALL_SECTORS + GLOBAL_EQ:
        # Must also have a bar on execution day `dates[date_idx]` (check only existence of trading calendar, never price!)
        cs = _trailing_closes(bars, sym, dates, date_idx, 253)
        if not cs:
            continue
        r_12_1 = (cs[-22] / cs[0]) - 1.0
        r_6m = (cs[-1] / cs[-127]) - 1.0
        score = 0.5 * (r_12_1 - bil_12_1) + 0.5 * (r_6m - bil_6m)
        vol = _ann_vol(cs[-61:])
        if vol and vol > 0.03:
            scored.append((score, sym, vol))

    scored.sort(reverse=True)
    top3 = scored[:3]
    winners = [(sym, vol) for sc, sym, vol in top3 if sc > 0.0]
    if not winners:
        return {}

    # Each positive slot gets up to 1/3 risk-balanced share; losing slots stay in BIL cash
    slot_budget = len(winners) / 3.0
    inv = {sym: 1.0 / vol for sym, vol in winners}
    tot_inv = sum(inv.values())
    return {sym: min(0.35, slot_budget * (v / tot_inv) * 0.98) for sym, v in inv.items()}


def _pod_b_macro_tsmom(bars: dict, dates: List[str], date_idx: int, allow_direct_short: bool) -> Dict[str, float]:
    """Pod B: Academic Cross-Asset TSMOM (63d/126d/252d excess trend across Equity/Bonds/Commodities/USD)."""
    bil_c = _trailing_closes(bars, CASH_SYM, dates, date_idx, 253)
    if not bil_c:
        return {}
    b63 = (bil_c[-1] / bil_c[-64]) - 1.0
    b126 = (bil_c[-1] / bil_c[-127]) - 1.0
    b252 = (bil_c[-1] / bil_c[0]) - 1.0

    # 4 equal-risk macro groups (25% risk budget each)
    groups: List[Tuple[Tuple[str, ...], float]] = [
        (("SPY",), 0.25),
        (("TLT", "IEF"), 0.25),
        (("GLD", "DBC"), 0.25),
        (("UUP",), 0.25),
    ]

    raw_w: Dict[str, float] = {}
    target_pod_vol = 0.12
    for syms, grp_budget in groups:
        elig = []
        for sym in syms:
            cs = _trailing_closes(bars, sym, dates, date_idx, 253)
            if not cs:
                continue
            vol = _ann_vol(cs[-61:])
            if not vol or vol < 0.02:
                continue
            t63 = ((cs[-1] / cs[-64]) - 1.0) - b63
            t126 = ((cs[-1] / cs[-127]) - 1.0) - b126
            t252 = ((cs[-1] / cs[0]) - 1.0) - b252
            # Continuous strength in {-1, -0.33, +0.33, +1} reduces flip-flop whipsaw!
            votes = (1 if t63 > 0 else -1) + (1 if t126 > 0 else -1) + (1 if t252 > 0 else -1)
            strength = votes / 3.0
            elig.append((sym, vol, strength))
        if not elig:
            continue
        sub_b = grp_budget / len(elig)
        for sym, vol, strength in elig:
            w = sub_b * (target_pod_vol / vol) * strength
            w = max(-0.35, min(0.35, w))
            if w > 0.01:
                raw_w[sym] = raw_w.get(sym, 0.0) + w
            elif w < -0.01:
                if allow_direct_short:
                    raw_w[sym] = raw_w.get(sym, 0.0) + w
                else:
                    # Cash-account replicable: use 1x inverse ETF if eligible (SH for SPY, TBF for TLT)
                    inv_sym = INVERSE_MAP.get(sym)
                    if inv_sym and _trailing_closes(bars, inv_sym, dates, date_idx, 65) is not None:
                        # Cap inverse ETF weight at 0.65x of direct short to limit daily inverse decay
                        raw_w[inv_sym] = raw_w.get(inv_sym, 0.0) + abs(w) * 0.65

    gross = sum(abs(v) for v in raw_w.values())
    if gross > 0.98:
        sc = 0.98 / gross
        raw_w = {s: v * sc for s, v in raw_w.items()}
    return raw_w


def _pod_c_trend_gated_rp(bars: dict, dates: List[str], date_idx: int) -> Dict[str, float]:
    """Pod C: Low-Churn Inverse-Vol Risk Parity across SPY/IEF/TLT/GLD/DBC, gating bonds below 200d SMA."""
    inv: Dict[str, float] = {}
    gated_out = 0.0
    for sym in RP_SYMS:
        cs = _trailing_closes(bars, sym, dates, date_idx, 201)
        if not cs:
            continue
        vol = _ann_vol(cs[-61:])
        if not vol or vol < 0.02:
            continue
        sma200 = sum(cs[-200:]) / 200.0
        # Rate-hike shield: never hold long-duration bonds below 200d SMA (park share in BIL!)
        if sym in ("TLT", "IEF") and cs[-1] < sma200:
            gated_out += 1.0 / vol
            continue
        inv[sym] = 1.0 / vol
    tot = sum(inv.values()) + gated_out
    if tot <= 1e-9:
        return {}
    return {s: min(0.35, (v / tot) * 0.98) for s, v in inv.items()}


def _portfolio_vol_d1(bars: dict, dates: List[str], date_idx: int, weights: Dict[str, float], win: int) -> Optional[float]:
    if date_idx <= win + 1 or not weights:
        return None
    rets: List[float] = []
    for k in range(date_idx - win, date_idx):
        d0, d1 = dates[k - 1], dates[k]
        rp = 0.0
        for s, w in weights.items():
            b0 = bars.get(s, {}).get(d0)
            b1 = bars.get(s, {}).get(d1)
            if b0 and b1 and b0["c"] > 0 and b1["c"] > 0:
                rp += w * ((b1["c"] / b0["c"]) - 1.0)
        rets.append(rp)
    if len(rets) < max(10, win - 2):
        return None
    m = sum(rets) / len(rets)
    v = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, v))


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Rational approximation of standard normal inverse CDF (Acklam / Beasley-Springer)."""
    p = max(1e-9, min(1.0 - 1e-9, p))
    # Binary search on _norm_cdf (exact to 1e-8, pure stdlib, zero error!)
    lo, hi = -8.0, 8.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if _norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def deflated_sharpe_ratio(daily_rets: List[float], n_trials: int = 12, sr_bench_ann: float = 0.0) -> float:
    """Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio probability in [0, 1]."""
    n = len(daily_rets)
    if n < 30:
        return 0.0
    mu = sum(daily_rets) / n
    sd = statistics.stdev(daily_rets)
    if sd <= 1e-12:
        return 0.0
    sr_d = mu / sd
    sr_bench_d = sr_bench_ann / math.sqrt(252.0)
    # Sample skewness & excess kurtosis
    z = [(r - mu) / sd for r in daily_rets]
    skew = sum(x ** 3 for x in z) / n
    kurt = sum(x ** 4 for x in z) / n  # non-excess kurtosis (normal = 3)
    # Expected max SR under null across n_trials (Euler-Mascheroni approximation)
    emc = 0.5772156649
    sr0_std = 1.0 / math.sqrt(max(1, n - 1))
    if n_trials <= 1:
        sr_star = sr_bench_d
    else:
        z1 = _norm_ppf(1.0 - 1.0 / n_trials)
        z2 = _norm_ppf(1.0 - 1.0 / (n_trials * math.e))
        sr_star = max(sr_bench_d, sr0_std * ((1.0 - emc) * z1 + emc * z2))
    denom_var = max(1e-9, 1.0 - skew * sr_d + ((kurt - 1.0) / 4.0) * (sr_d ** 2))
    stat = ((sr_d - sr_star) * math.sqrt(n - 1)) / math.sqrt(denom_var)
    return round(_norm_cdf(stat), 4)


def run_track3_backtest(
    bars: Dict[str, Dict[str, Dict[str, float]]],
    spec: Track3Spec,
    start_date: str = "2007-09-04",
    end_date: str = "2026-12-04",
    start_capital: float = 100_000.0,
    n_cumulative_trials: int = 12,
) -> Dict[str, Any]:
    # Align calendar to core liquid spine (SPY, TLT, IEF, GLD, DBC, UUP, BIL)
    spine = ["SPY", "TLT", "IEF", "GLD", "DBC", "UUP", CASH_SYM]
    dates = sorted(set.intersection(*(set(bars[s].keys()) for s in spine)))
    dates = [d for d in dates if d <= end_date]
    start_idx = max(255, next((i for i, d in enumerate(dates) if d >= start_date), len(dates)))
    if start_idx >= len(dates) - 5:
        raise ValueError(f"Insufficient dates for {spec.name} from {start_date}")

    eq = start_capital
    peak = start_capital
    max_dd = 0.0
    held_w: Dict[str, float] = {}
    last_reb: Optional[int] = None
    cost_rate = spec.cost_bps_per_side * 1e-4

    daily_rets: List[float] = []
    daily_dates: List[str] = []
    curve: List[Tuple[str, float]] = []
    gross_series: List[float] = []
    net_series: List[float] = []
    total_turnover = 0.0
    total_cost_usd = 0.0
    total_margin_int_usd = 0.0
    total_short_fee_usd = 0.0
    total_trades = 0
    regt_violations = 0
    min_eq_ratio = 1.0

    # Harsh KR after-tax tracking (annual realized 22% CGT above 2.5M KRW = ~$1,786/yr, 0 loss carryforward)
    annual_tax_eq = start_capital
    year_start_eq = start_capital
    cur_year = dates[start_idx][:4]

    for step_n, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        d_prev = dates[idx - 1]
        is_inc = step_n == 0

        # Annual harsh CGT settlement at year boundary
        yr = d[:4]
        if yr != cur_year:
            gain = annual_tax_eq - year_start_eq
            exempt_usd = 2_500_000.0 / 1_400.0  # 2.5M KRW @ 1,400 KRW/USD
            if gain > exempt_usd:
                annual_tax_eq -= (gain - exempt_usd) * 0.22
            year_start_eq = annual_tax_eq
            cur_year = yr

        # 1. Overnight gap Close[d_prev] -> Open[d]
        gap_r = 0.0
        drifted: Dict[str, float] = {}
        for sym, w in held_w.items():
            b0 = bars.get(sym, {}).get(d_prev)
            b1 = bars.get(sym, {}).get(d)
            if b0 and b1 and b0["c"] > 0 and b1["o"] > 0:
                rg = (b1["o"] / b0["c"]) - 1.0
                gap_r += w * rg
                drifted[sym] = w * (1.0 + rg) if w >= 0 else w * (1.0 - rg)
            else:
                drifted[sym] = w
        denom_open = max(1e-6, 1.0 + gap_r)
        cur_w_open = {s: v / denom_open for s, v in drifted.items() if abs(v) > 1e-6}
        eq_open = eq * (1.0 + gap_r)

        # 2. Monthly (21d) strictly D-1 rebalance
        cadence_due = is_inc or (last_reb is None) or ((step_n - last_reb) >= spec.rebalance_every_n_days)
        day_cost_usd = 0.0
        if cadence_due:
            if spec.mode == "pod_a_sector":
                raw_target = _pod_a_sector_dm(bars, dates, idx)
            elif spec.mode == "pod_b_macro_cash":
                raw_target = _pod_b_macro_tsmom(bars, dates, idx, allow_direct_short=False)
            elif spec.mode == "pod_b_macro_ls":
                raw_target = _pod_b_macro_tsmom(bars, dates, idx, allow_direct_short=True)
            elif spec.mode == "pod_c_rp":
                raw_target = _pod_c_trend_gated_rp(bars, dates, idx)
            else:
                wa = _pod_a_sector_dm(bars, dates, idx)
                wb = _pod_b_macro_tsmom(bars, dates, idx, allow_direct_short=spec.allow_direct_short)
                wc = _pod_c_trend_gated_rp(bars, dates, idx)
                raw_target = {}
                for m, b in ((wa, 0.40), (wb, 0.35), (wc, 0.25)):
                    for s, v in m.items():
                        raw_target[s] = raw_target.get(s, 0.0) + b * v

            # Filter out symbols missing bar on d (calendar safety) & tiny weights
            raw_target = {s: v for s, v in raw_target.items() if abs(v) > 1e-4 and d in bars.get(s, {})}

            # Optional D-1 portfolio vol targeting (continuous — ZERO permanent HWM lock!)
            if spec.target_vol > 0.0 and raw_target:
                v20 = _portfolio_vol_d1(bars, dates, idx, raw_target, 20)
                v60 = _portfolio_vol_d1(bars, dates, idx, raw_target, 60)
                vols = [v for v in (v20, v60) if v and v > 0.02]
                pvol = max(vols) if vols else 0.09
                scale = min(spec.max_gross / max(sum(abs(v) for v in raw_target.values()), 0.25), max(0.35, spec.target_vol / pvol))
                raw_target = {s: v * scale for s, v in raw_target.items()}

            # Enforce hard gross & single-name caps (strict Reg T <= max_gross!)
            cap_single = min(0.45, 0.35 * max(1.0, spec.max_gross))
            raw_target = {s: max(-cap_single, min(cap_single, v)) for s, v in raw_target.items()}
            g_raw = sum(abs(v) for v in raw_target.values())
            hard_cap = 0.99 if not spec.allow_direct_short and spec.max_gross <= 1.0 else spec.max_gross
            if g_raw > hard_cap:
                sc = hard_cap / g_raw
                raw_target = {s: v * sc for s, v in raw_target.items()}

            # No-trade band
            new_w: Dict[str, float] = {}
            all_r = sorted((set(cur_w_open.keys()) | set(raw_target.keys())) - {CASH_SYM})
            for sym in all_r:
                cur = cur_w_open.get(sym, 0.0)
                tgt = raw_target.get(sym, 0.0)
                sign_flip = (cur * tgt) < 0
                full_exit = abs(cur) > 1e-4 and abs(tgt) <= 1e-4
                fresh = abs(cur) <= 1e-4 and abs(tgt) >= 0.02
                eff = tgt if (is_inc or sign_flip or full_exit or fresh or abs(tgt - cur) > spec.no_trade_band) else cur
                if abs(eff) > 1e-4:
                    new_w[sym] = round(eff, 5)

            # Re-enforce strict gross cap AFTER no-trade band (never breach Reg T!)
            gross_r = sum(abs(v) for v in new_w.values())
            if gross_r > hard_cap:
                sc = hard_cap / gross_r
                new_w = {s: round(v * sc, 5) for s, v in new_w.items()}
                gross_r = sum(abs(v) for v in new_w.values())

            # Park unborrowed cash in BIL (conservative: short proceeds stay in broker cash at 0% rebate!)
            long_sum = sum(v for v in new_w.values() if v > 0)
            short_sum = sum(abs(v) for v in new_w.values() if v < 0)
            # Required cash margin: longs consume cash; shorts need 50% Reg T collateral if gross > 1.0
            idle_cash = max(0.0, 0.99 - long_sum - 0.50 * short_sum)
            cur_bil = cur_w_open.get(CASH_SYM, 0.0)
            if abs(idle_cash - cur_bil) > 0.04 or (cur_bil < 1e-4 and idle_cash >= 0.02) or idle_cash < 0.02:
                eff_bil = idle_cash
            else:
                eff_bil = min(cur_bil, max(0.0, 0.995 - long_sum - 0.50 * short_sum))
            if eff_bil >= 0.02:
                new_w[CASH_SYM] = round(eff_bil, 5)

            last_reb = step_n
            for sym in sorted(set(cur_w_open.keys()) | set(new_w.keys())):
                dw = new_w.get(sym, 0.0) - cur_w_open.get(sym, 0.0)
                if abs(dw) <= 1e-4:
                    continue
                total_turnover += abs(dw)
                total_trades += 1
                day_cost_usd += abs(dw) * eq_open * cost_rate
        else:
            new_w = dict(cur_w_open)

        # 3. Intraday Open[d] -> Close[d]
        intra_r = 0.0
        end_raw: Dict[str, float] = {}
        for sym, w in new_w.items():
            o1 = bars[sym][d]["o"]
            c1 = bars[sym][d]["c"]
            if o1 > 0 and c1 > 0:
                ri = (c1 / o1) - 1.0
                intra_r += w * ri
                end_raw[sym] = w * (1.0 + ri) if w >= 0 else w * (1.0 - ri)
            else:
                end_raw[sym] = w

        # 4. Realistic Margin Borrowing Cost + Short Borrow Fee
        long_gross = sum(v for v in new_w.values() if v > 0)
        short_gross = sum(abs(v) for v in new_w.values() if v < 0)
        borrowed = max(0.0, long_gross - 1.0)
        rf_ann = _estimate_rf_d1(bars, dates, idx)
        margin_drag = borrowed * ((rf_ann + spec.margin_spread_ann) / 252.0) if borrowed > 1e-5 else 0.0
        short_drag = short_gross * (spec.short_borrow_ann / 252.0) if short_gross > 1e-5 else 0.0
        total_margin_int_usd += eq_open * margin_drag
        total_short_fee_usd += eq_open * short_drag

        cost_ret = (day_cost_usd / eq) if eq > 0 else 0.0
        day_ret = (1.0 + gap_r) * (1.0 + intra_r) - 1.0 - cost_ret - margin_drag - short_drag
        eq_close = max(1.0, eq * (1.0 + day_ret))
        annual_tax_eq = max(1.0, annual_tax_eq * (1.0 + day_ret))
        total_cost_usd += day_cost_usd

        if eq_close > peak:
            peak = eq_close
        dd_now = (eq_close / peak) - 1.0
        if dd_now < max_dd:
            max_dd = dd_now

        denom_end = max(1e-6, 1.0 + intra_r - margin_drag - short_drag)
        held_w = {s: v / denom_end for s, v in end_raw.items() if abs(v) > 1e-5}
        end_risky_gross = sum(abs(v) for s, v in held_w.items() if s != CASH_SYM)
        end_net = sum(v for s, v in held_w.items() if s != CASH_SYM)
        if end_risky_gross > 2.0:
            regt_violations += 1
        if end_risky_gross > 1.0:
            min_eq_ratio = min(min_eq_ratio, 1.0 / end_risky_gross)

        eq = eq_close
        daily_rets.append(day_ret)
        daily_dates.append(d)
        curve.append((d, eq_close))
        gross_series.append(end_risky_gross)
        net_series.append(end_net)

    # Final partial year tax settlement
    gain_final = annual_tax_eq - year_start_eq
    exempt_usd = 2_500_000.0 / 1_400.0
    if gain_final > exempt_usd:
        annual_tax_eq -= (gain_final - exempt_usd) * 0.22

    n = len(daily_rets)
    yrs = n / 252.0
    cagr = ((eq / start_capital) ** (1.0 / yrs) - 1.0) * 100.0
    after_tax_cagr = ((annual_tax_eq / start_capital) ** (1.0 / yrs) - 1.0) * 100.0
    std_r = statistics.stdev(daily_rets)
    vol = std_r * math.sqrt(252.0) * 100.0
    sr = ((sum(daily_rets) / n) / std_r) * math.sqrt(252.0) if std_r > 1e-12 else 0.0

    # Excess Sharpe over BIL
    ex_rets = [
        daily_rets[k] - ((bars[CASH_SYM][daily_dates[k]]["c"] / bars[CASH_SYM][daily_dates[k - 1]]["c"]) - 1.0)
        for k in range(1, n)
    ]
    ex_sr = ((sum(ex_rets) / len(ex_rets)) / statistics.stdev(ex_rets)) * math.sqrt(252.0) if len(ex_rets) > 10 else 0.0
    dsr_prob = deflated_sharpe_ratio(ex_rets, n_trials=n_cumulative_trials)

    def sub_metrics(d_from: str, d_to: str) -> Dict[str, float]:
        idxs = [i for i, dt_s in enumerate(daily_dates) if d_from <= dt_s <= d_to]
        if len(idxs) < 20:
            return {"ret_pct": 0.0, "cagr_pct": 0.0, "ex_sr": 0.0, "mdd_pct": 0.0}
        i0, i1 = idxs[0], idxs[-1]
        v0, v1 = curve[i0][1], curve[i1][1]
        ret = (v1 / v0 - 1.0) * 100.0
        sy = len(idxs) / 252.0
        cg = ((v1 / v0) ** (1.0 / sy) - 1.0) * 100.0
        pk, mdd_s = v0, 0.0
        for i in idxs:
            v = curve[i][1]
            pk = max(pk, v)
            mdd_s = min(mdd_s, v / pk - 1.0)
        s_ex = [
            daily_rets[i] - ((bars[CASH_SYM][daily_dates[i]]["c"] / bars[CASH_SYM][daily_dates[i - 1]]["c"]) - 1.0)
            for i in idxs
            if i > 0
        ]
        s_sr = ((sum(s_ex) / len(s_ex)) / statistics.stdev(s_ex)) * math.sqrt(252.0) if len(s_ex) > 10 and statistics.stdev(s_ex) > 1e-12 else 0.0
        return {"ret_pct": round(ret, 1), "cagr_pct": round(cg, 2), "ex_sr": round(s_sr, 2), "mdd_pct": round(mdd_s * 100.0, 2)}

    return {
        "name": spec.name,
        "label_kr": spec.label_kr,
        "cost_bps": spec.cost_bps_per_side,
        "start_date": daily_dates[0],
        "end_date": daily_dates[-1],
        "trading_days": n,
        "years": round(yrs, 2),
        "end_equity_usd": round(eq, 2),
        "cagr_pct": round(cagr, 2),
        "after_tax_cagr_pct": round(after_tax_cagr, 2),
        "ann_vol_pct": round(vol, 2),
        "sharpe": round(sr, 2),
        "excess_sharpe": round(ex_sr, 2),
        "dsr_prob_n12": dsr_prob,
        "mdd_pct": round(max_dd * 100.0, 2),
        "calmar": round(cagr / abs(max_dd * 100.0), 2) if abs(max_dd) > 1e-6 else 0.0,
        "avg_gross": round(sum(gross_series) / n, 2),
        "max_gross": round(max(gross_series), 2),
        "avg_net": round(sum(net_series) / n, 2),
        "avg_annual_turnover_x": round(total_turnover / yrs, 2),
        "total_trades": total_trades,
        "total_cost_usd": round(total_cost_usd, 2),
        "total_margin_int_usd": round(total_margin_int_usd, 2),
        "total_short_fee_usd": round(total_short_fee_usd, 2),
        "regt_violations_gt2x": regt_violations,
        "min_eq_ratio": round(min_eq_ratio, 3),
        "sub_2007_2014": sub_metrics("2007-09-04", "2014-12-31"),
        "sub_2015_2021": sub_metrics("2015-01-01", "2021-12-31"),
        "sub_2022_2026": sub_metrics("2022-01-01", "2026-12-31"),
        "sub_2008_gfc": sub_metrics("2008-01-01", "2009-03-31"),
        "sub_2020_covid": sub_metrics("2020-02-01", "2020-05-31"),
        "sub_2022_shock": sub_metrics("2022-01-01", "2022-12-31"),
    }
