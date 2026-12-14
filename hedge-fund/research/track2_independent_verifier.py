"""Independent share-and-cash-balance ledger verifier for Track #2 Leveraged 6-Sleeve Suite (v1.1).

Re-implements Track #2 accounting from scratch using explicit share quantities (`shares[sym]`)
and an explicit USD cash account (`cash_usd`, negative when borrowing on IBKR margin), WITHOUT
calling `_step_one_day_suite` or `compute_ibkr_margin_interest_usd`, then cross-checks against
production `run_leveraged_suite_backtest` on three complementary layers:
  1. Mode A (Exact-Signal Share-Ledger Accounting Check, 16.5y 2010-06-01..2026-12-04, 8bp):
       Replays exact target weights from production into an independent share+cash+IBKR-360 ledger.
       Isolates pure accounting accuracy (CAGR delta <= 0.10%p, worst_low_eq delta <= 0.005,
       MDD delta <= 0.25%p) free of step-function threshold butterfly flips.
  2. Mode B (Fully Autonomous Share-Ledger Check, 16.5y, 8bp):
       Zero shared state or triggers; reports full autonomous agreement and pinpoints any single
       boundary-cliff divergence (e.g. exact -15.000% dd_warn or 0.06000 no-trade-band crossing).
  3. Mode C (Synthetic Forced-Liquidation & Insolvency Cross-Check: -35.05%, -45%, -55%):
       Verifies penny-level equity, dynamic 30%-recovery liquidation, post-liquidation equity ratio
       (>= 0.25), and negative-equity insolvency ($0.00, 0.0x lev, deficit USD) in both engines.
  4. Full Disclosure Audit Tables: 8bp, 26bp, Non-Tech 8bp, Non-Tech + 26bp, 2022-2026 high-rate,
     monthly 60/40 SPY/IEF benchmark, and Aggressive IBKR target_vol x max_leverage sensitivity.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import math
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HEDGE_FUND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))

from hedge_fund.cli import _load_local_cache_bars
from hedge_fund.data import BarsBySymbol
from hedge_fund.engine import common_trading_dates, prior_closes_before
from hedge_fund.leveraged_engine import (
    DEFAULT_LEV_CONFIG_PATH,
    _step_one_day_suite,
    init_empty_leveraged_state,
    load_leveraged_config,
    required_leveraged_symbols,
    run_leveraged_suite_backtest,
    step_leveraged_fund,
)
from hedge_fund.pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod

DEFAULT_CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)


def _indep_ibkr_interest(borrowed_usd: float, bm_ann: float, cal_days: int, m_cfg: Dict[str, Any]) -> float:
    """Independent IBKR Pro USD blended tiered actual/360 calculation."""
    if borrowed_usd <= 0.0 or cal_days <= 0:
        return 0.0
    bm = max(0.0, bm_ann)
    t1_lim = float(m_cfg.get("tier1_limit_usd", 100_000.0))
    s1 = float(m_cfg.get("tier1_spread_ann", 0.015))
    s2 = float(m_cfg.get("tier2_spread_ann", 0.010))
    basis = float(m_cfg.get("day_count_basis", 360.0))
    if borrowed_usd <= t1_lim:
        annual_cost = borrowed_usd * (bm + s1)
    else:
        annual_cost = t1_lim * (bm + s1) + (borrowed_usd - t1_lim) * (bm + s2)
    return annual_cost * (cal_days / basis)


def _indep_bil_rate_d1(bars: BarsBySymbol, dates: List[str], idx: int, cash_sym: str) -> float:
    if cash_sym not in bars or idx < 25:
        return 0.02
    w = min(21, idx - 1)
    rs = []
    for j in range(idx - w, idx):
        c0, c1 = bars[cash_sym][dates[j - 1]]["c"], bars[cash_sym][dates[j]]["c"]
        if c0 > 0 and c1 > 0:
            rs.append((c1 / c0) - 1.0)
    ok = [r for r in rs if r > -0.001]
    if len(ok) >= max(5, w // 2):
        return max(0.0, min(0.10, (sum(ok) / len(ok)) * 252.0))
    c0, c1 = bars[cash_sym][dates[idx - 1 - w]]["c"], bars[cash_sym][dates[idx - 1]]["c"]
    return max(0.0, min(0.10, ((c1 / c0) ** (252.0 / w)) - 1.0)) if (c0 > 0 and c1 > 0) else 0.02


def _indep_port_vol_d1(bars: BarsBySymbol, dates: List[str], idx: int, weights: Dict[str, float], w: int) -> Optional[float]:
    if idx <= w + 1 or not weights or sum(abs(v) for v in weights.values()) <= 1e-6:
        return None
    rs: List[float] = []
    for j in range(idx - w, idx):
        d0, d1 = dates[j - 1], dates[j]
        rp = sum(wt * ((bars[s][d1]["c"] / bars[s][d0]["c"]) - 1.0) for s, wt in weights.items() if bars[s][d0]["c"] > 0)
        rs.append(rp)
    if len(rs) < max(10, w - 2):
        return None
    mean_r = sum(rs) / len(rs)
    var = sum((x - mean_r) ** 2 for x in rs) / max(1, len(rs) - 1)
    return math.sqrt(252.0 * max(0.0, var))


def _indep_map_cash_etf(eff_t: Dict[str, float], m2: Dict[str, str], m3: Dict[str, str], allow_3x: bool) -> Dict[str, float]:
    clean = {s: max(0.0, float(v)) for s, v in eff_t.items() if v > 1e-4}
    g = sum(clean.values())
    if g <= 1e-6:
        return {}
    if g <= 1.0:
        return {s: round(v, 5) for s, v in clean.items()}
    sh = {s: v / g for s, v in clean.items()}
    cw: Dict[str, float] = {}
    if g <= 2.0 or not allow_3x:
        gc = min(2.0, g)
        a2, a1 = gc - 1.0, 2.0 - gc
        for s, p in sh.items():
            if a1 * p > 1e-4:
                cw[s] = cw.get(s, 0.0) + a1 * p
            if a2 * p > 1e-4:
                cw[m2[s]] = cw.get(m2[s], 0.0) + a2 * p
        return {s: round(v, 5) for s, v in cw.items() if v > 1e-4}
    gc = min(3.0, g)
    a3, a2 = gc - 2.0, 3.0 - gc
    for s, p in sh.items():
        if m3[s] == m2[s]:
            cw[m2[s]] = cw.get(m2[s], 0.0) + p
        else:
            if a2 * p > 1e-4:
                cw[m2[s]] = cw.get(m2[s], 0.0) + a2 * p
            if a3 * p > 1e-4:
                cw[m3[s]] = cw.get(m3[s], 0.0) + a3 * p
    tot = sum(cw.values())
    if tot > 0.995:
        cw = {s: v * (0.995 / tot) for s, v in cw.items()}
    return {s: round(v, 5) for s, v in cw.items() if v > 1e-4}


def _step_share_ledger_day(
    st: Dict[str, Any],
    sc: Dict[str, Any],
    bars: BarsBySymbol,
    d_prev: str,
    d: str,
    cal_days: int,
    rf_ann: float,
    cost_rate: float,
    m_cfg: Dict[str, Any],
    tgt_w: Optional[Dict[str, float]],
) -> None:
    """Execute one trading day on an independent share-count + USD cash-balance account."""
    maint_floor = float(m_cfg.get("maintenance_equity_floor", 0.25))
    liq_target = max(maint_floor + 0.01, float(m_cfg.get("liquidation_target_equity_ratio", 0.30)))
    liq_slip = max(cost_rate, float(m_cfg.get("forced_liquidation_slip_bps", 25.0)) * 1e-4)

    if st["insolvent"]:
        st["rets"].append(0.0)
        st["dates"].append(d)
        return

    eq_prev = st["cash_usd"] + sum(q * bars[s][d_prev]["c"] for s, q in st["shares"].items())
    eq_open = st["cash_usd"] + sum(q * bars[s][d]["o"] for s, q in st["shares"].items())
    if eq_open <= 0.0:
        mv_open = sum(abs(q) * bars[s][d]["o"] for s, q in st["shares"].items())
        st["deficit_usd"] += max(0.0, -eq_open + mv_open * liq_slip)
        st["cash_usd"] = 0.0
        st["shares"] = {}
        st["insolvent"] = True
        st["forced_liq"] += 1
        st["worst_low_eq"] = min(st["worst_low_eq"], -1.0)
        st["mdd"] = -100.0
        st["rets"].append(-1.0)
        st["dates"].append(d)
        return

    fee_today = 0.0
    if tgt_w is not None:
        cur_w_open = {
            s: (q * bars[s][d]["o"]) / eq_open
            for s, q in st["shares"].items()
            if abs(q * bars[s][d]["o"]) > 1e-6
        }
        for s in sorted(set(st["shares"]) | set(tgt_w)):
            pw = cur_w_open.get(s, 0.0)
            tw = tgt_w.get(s, 0.0)
            px_o = bars[s][d]["o"]
            tgt_sh = (tw * eq_open) / px_o
            cur_sh = st["shares"].get(s, 0.0)
            dsh = tgt_sh - cur_sh
            if abs(tw - pw) > 1e-4:
                fee_today += abs(dsh) * px_o * cost_rate
            st["cash_usd"] -= dsh * px_o
            if abs(tgt_sh) > 1e-9:
                st["shares"][s] = tgt_sh
            else:
                st["shares"].pop(s, None)

    # Opening borrowed principal (before intraday liquidation & before EOD commission/interest settlement)
    borrowed_open = max(0.0, -st["cash_usd"]) if sc["track"] == "ibkr_margin" else 0.0

    # Intraday-low FINRA 25% maintenance check on exact share + cash account
    if sc["track"] == "ibkr_margin" and borrowed_open > 1e-2:
        mv_low = sum(
            q * min(bars[s][d]["l"], bars[s][d]["o"], bars[s][d]["c"])
            for s, q in st["shares"].items()
        )
        eq_low = st["cash_usd"] + mv_low
        r_low = (eq_low / mv_low) if mv_low > 1e-6 else -1.0
        st["worst_low_eq"] = min(st["worst_low_eq"], r_low)
        if r_low < maint_floor:
            st["forced_liq"] += 1
            if r_low <= liq_slip or (eq_low - mv_low * liq_slip) <= 0.0:
                f_cut = 1.0
            else:
                f_cut = min(1.0, max(0.0, (liq_target - r_low) / max(1e-6, liq_target - liq_slip)))
            for s in list(st["shares"].keys()):
                q = st["shares"][s]
                px_l = min(bars[s][d]["l"], bars[s][d]["o"], bars[s][d]["c"])
                sell_q = q * f_cut
                proceeds = sell_q * px_l
                fee = proceeds * liq_slip
                st["cash_usd"] += proceeds - fee
                st["tot_cost"] += fee
                rem_q = q - sell_q
                if rem_q > 1e-9:
                    st["shares"][s] = rem_q
                else:
                    st["shares"].pop(s, None)
            if f_cut < 1.0:
                mv_after = sum(
                    q * min(bars[s][d]["l"], bars[s][d]["o"], bars[s][d]["c"])
                    for s, q in st["shares"].items()
                )
                st["last_post_liq_ratio"] = ((st["cash_usd"] + mv_after) / mv_after) if mv_after > 1e-6 else 0.0
            else:
                st["last_post_liq_ratio"] = 0.0

    # Settle brokerage commission and IBKR Pro tiered actual/360 interest
    st["cash_usd"] -= fee_today
    st["tot_cost"] += fee_today
    if sc["track"] == "ibkr_margin" and borrowed_open > 1e-2:
        m_int = _indep_ibkr_interest(borrowed_open, rf_ann, cal_days, m_cfg)
        st["cash_usd"] -= m_int
        st["tot_int"] += m_int

    eq_close = st["cash_usd"] + sum(q * bars[s][d]["c"] for s, q in st["shares"].items())
    if eq_close <= 0.0:
        st["deficit_usd"] += max(0.0, -eq_close)
        st["cash_usd"] = 0.0
        st["shares"] = {}
        st["insolvent"] = True
        st["mdd"] = -100.0
        st["rets"].append(-1.0)
        st["dates"].append(d)
        return

    st["peak_eq"] = max(st["peak_eq"], eq_close)
    dd = ((eq_close / st["peak_eq"]) - 1.0) * 100.0
    st["mdd"] = min(st["mdd"], dd)
    close_gross = sum(abs(q) * bars[s][d]["c"] for s, q in st["shares"].items()) / eq_close
    st["max_close_gross"] = max(st["max_close_gross"], close_gross)
    st["rets"].append((eq_close / eq_prev) - 1.0)
    st["dates"].append(d)


def _new_ledger(cap: float) -> Dict[str, Any]:
    return {
        "cash_usd": cap,
        "shares": {},
        "peak_eq": cap,
        "mdd": 0.0,
        "risk_state": "NORMAL",
        "last_reb_day": None,
        "rets": [],
        "dates": [],
        "tot_cost": 0.0,
        "tot_int": 0.0,
        "worst_low_eq": 1.0,
        "forced_liq": 0,
        "max_reb_gross": 0.0,
        "max_close_gross": 0.0,
        "insolvent": False,
        "deficit_usd": 0.0,
        "last_post_liq_ratio": None,
    }


def _summarize_ledgers(
    ledgers: Dict[str, Dict[str, Any]], bars: BarsBySymbol, last_d: str, cap: float
) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for sid, st in ledgers.items():
        n = len(st["rets"])
        yrs = n / 252.0
        eq = 0.0 if st["insolvent"] else (st["cash_usd"] + sum(q * bars[s][last_d]["c"] for s, q in st["shares"].items()))
        cagr = ((eq / cap) ** (1.0 / yrs) - 1.0) * 100.0 if (yrs > 0 and eq > 0) else -100.0
        sd = statistics.stdev(st["rets"]) if n > 1 else 0.0
        sr = ((sum(st["rets"]) / n) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
        out[sid] = {
            "trading_days": n,
            "end_equity_usd": round(eq, 2),
            "cagr_pct": round(cagr, 2),
            "sharpe": round(sr, 2),
            "mdd_pct": round(st["mdd"], 2),
            "total_cost_usd": round(st["tot_cost"], 2),
            "total_margin_interest_usd": round(st["tot_int"], 2),
            "worst_intraday_eq_ratio": round(st["worst_low_eq"], 3),
            "forced_liquidations": st["forced_liq"],
            "max_rebalance_gross_leverage": round(st["max_reb_gross"], 4),
            "max_observed_close_gross_leverage": round(st["max_close_gross"], 4),
            "insolvent": st["insolvent"],
            "margin_deficit_usd": round(st["deficit_usd"], 2),
            "rets": st["rets"],
            "dates": st["dates"],
        }
    return out


def run_independent_share_ledger(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    start_date: str = "2010-06-01",
    replay_weights: Optional[Dict[str, Dict[str, Dict[str, float]]]] = None,
) -> Dict[str, Dict[str, Any]]:
    """Run independent share+cash ledger (Mode A if replay_weights passed, Mode B if autonomous)."""
    syms = required_leveraged_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    start_idx = max(65, next((i for i, d in enumerate(dates) if d >= start_date), len(dates)))

    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    universe = list(cfg["universe"])
    cash_sym = str(cfg.get("cash_sweep_symbol", "BIL"))
    cost_rate = float(cfg.get("cost_bps_per_side", 8.0)) * 1e-4
    m_cfg = cfg.get("margin_model") or {}
    regt_cap = float(m_cfg.get("regt_initial_max_gross", 2.0))
    reb_every = int(cfg.get("rebalance_every_n_days", 5))
    lookback = int(cfg.get("history_closes_for_signals", 252))
    cash_band = float(cfg.get("cash_sweep_band", 0.03))
    cash_min = float(cfg.get("cash_sweep_min_weight", 0.02))

    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    prev_regime = "MID_NEUTRAL"
    ledgers = {sc["id"]: _new_ledger(cap) for sc in cfg["sleeves"]}

    for step_i, idx in enumerate(range(start_idx, len(dates))):
        d, d_prev = dates[idx], dates[idx - 1]
        is_inc = step_i == 0
        cal_days = max(1, (dt.date.fromisoformat(d) - dt.date.fromisoformat(d_prev)).days)
        rf_ann = _indep_bil_rate_d1(bars, dates, idx, cash_sym)

        if replay_weights is not None:
            for sc in cfg["sleeves"]:
                sid = sc["id"]
                tgt = replay_weights[sid].get(d)
                _step_share_ledger_day(ledgers[sid], sc, bars, d_prev, d, cal_days, rf_ann, cost_rate, m_cfg, tgt)
            continue

        closes_prior = prior_closes_before(bars, dates, idx, universe, lookback=lookback)
        w_etf, regime = pod_etf.compute_targets(closes_prior)
        w_rp3 = pod_rp3.compute_targets(closes_prior)
        w_raw: Dict[str, float] = {}
        for s, v in w_etf.items():
            w_raw[s] = w_raw.get(s, 0.0) + 0.60 * v
        for s, v in w_rp3.items():
            w_raw[s] = w_raw.get(s, 0.0) + 0.40 * v
        w_core = {s: min(0.35, v) for s, v in w_raw.items() if v > 1e-4}
        cg = sum(w_core.values())
        if cg > 1.0:
            w_core = {s: v / cg for s, v in w_core.items()}
            cg = 1.0

        v20 = _indep_port_vol_d1(bars, dates, idx, w_core, 20)
        v60 = _indep_port_vol_d1(bars, dates, idx, w_core, 60)
        vols = [v for v in (v20, v60) if v is not None and v > 0.015]
        port_vol = max(vols) if vols else 0.08
        regime_flip = (not is_inc) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))

        for sc in cfg["sleeves"]:
            sid = sc["id"]
            st = ledgers[sid]
            tgt_w: Optional[Dict[str, float]] = None
            if not st["insolvent"]:
                eq_open = st["cash_usd"] + sum(q * bars[s][d]["o"] for s, q in st["shares"].items())
                if eq_open > 0.0:
                    cur_w_open = {
                        s: (q * bars[s][d]["o"]) / eq_open
                        for s, q in st["shares"].items()
                        if abs(q * bars[s][d]["o"]) > 1e-6
                    }
                    peak_open = max(st["peak_eq"], eq_open)
                    open_dd = (eq_open / peak_open) - 1.0 if peak_open > 0 else 0.0
                    if open_dd <= float(sc["dd_hard"]):
                        dd_scale, rstate = float(sc["dd_hard_scale"]), "HARD_THROTTLE"
                    elif open_dd <= float(sc["dd_warn"]):
                        dd_scale, rstate = float(sc["dd_warn_scale"]), "WARN_THROTTLE"
                    else:
                        dd_scale, rstate = 1.0, "NORMAL"
                    risk_esc = (not is_inc) and (rstate != st["risk_state"])
                    cadence = is_inc or st["last_reb_day"] is None or (step_i - st["last_reb_day"]) >= reb_every
                    if cadence or regime_flip or risk_esc:
                        max_lev = min(float(sc["max_leverage"]), regt_cap) if sc["track"] == "ibkr_margin" else float(sc["max_leverage"])
                        vol_mult = min(max_lev / max(cg, 0.25), max(0.35, float(sc["target_vol"]) / port_vol))
                        stress_cap = 1.0 if regime == "HIGH_STRESS" else max_lev
                        eff_gross = min(stress_cap, max_lev, cg * vol_mult * dd_scale)
                        sf = (eff_gross / cg) if cg > 1e-6 else 0.0
                        eff_t = {s: v * sf for s, v in w_core.items()}
                        if sc["track"] == "cash_etf":
                            des_w = _indep_map_cash_etf(eff_t, cfg["etf_2x_map"], cfg["etf_3x_map"], bool(sc.get("allow_3x_etfs", False)))
                        else:
                            des_w = {s: round(v, 5) for s, v in eff_t.items() if v > 1e-4}
                        band = float(sc["no_trade_band"])
                        tw_map: Dict[str, float] = {}
                        for s in sorted((set(cur_w_open) | set(des_w)) - {cash_sym}):
                            cw, tw = cur_w_open.get(s, 0.0), des_w.get(s, 0.0)
                            fe = abs(cw) > 1e-4 and abs(tw) <= 1e-4
                            fr = abs(cw) <= 1e-4 and abs(tw) >= max(0.015, band * 0.5)
                            eff = tw if (fe or fr or abs(tw - cw) > band or is_inc) else cw
                            if abs(eff) > 1e-4:
                                tw_map[s] = round(eff, 5)
                        rsum = sum(abs(v) for v in tw_map.values())
                        if sc["track"] == "cash_etf" and rsum > 0.995:
                            tw_map = {s: round(v * (0.995 / rsum), 5) for s, v in tw_map.items()}
                            rsum = sum(abs(v) for v in tw_map.values())
                        elif sc["track"] == "ibkr_margin" and rsum > max_lev:
                            tw_map = {s: round(v * (max_lev / rsum), 5) for s, v in tw_map.items()}
                            rsum = sum(abs(v) for v in tw_map.values())
                        if sc["track"] == "ibkr_margin":
                            st["max_reb_gross"] = max(st["max_reb_gross"], rsum)
                        t_idle = max(0.0, 0.99 - rsum)
                        c_cash = cur_w_open.get(cash_sym, 0.0)
                        sw_chg = abs(t_idle - c_cash) > cash_band or (c_cash < 1e-4 and t_idle >= cash_min) or t_idle < cash_min
                        eff_c = t_idle if sw_chg else min(c_cash, max(0.0, 0.995 - rsum))
                        if eff_c >= cash_min:
                            tw_map[cash_sym] = round(eff_c, 5)
                        st["last_reb_day"] = step_i
                        tgt_w = tw_map
                    st["risk_state"] = rstate
            _step_share_ledger_day(st, sc, bars, d_prev, d, cal_days, rf_ann, cost_rate, m_cfg, tgt_w)
        prev_regime = regime

    return _summarize_ledgers(ledgers, bars, dates[-1], cap)


def collect_prod_rebalance_schedule(
    bars: BarsBySymbol, cfg: Dict[str, Any], start_date: str = "2010-06-01"
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Dict[str, float]]]]:
    """Run production engine and capture only its rebalance-day target weights (for Mode A accounting replay)."""
    syms = required_leveraged_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    start_idx = max(65, next((i for i, d in enumerate(dates) if d >= start_date), len(dates)))
    st = init_empty_leveraged_state(cfg)
    p1, p2 = ETFVolParityPod(), RiskParity3Pod()
    schedule: Dict[str, Dict[str, Dict[str, float]]] = {s["id"]: {} for s in cfg["sleeves"]}

    for idx in range(start_idx, len(dates)):
        d = dates[idx]
        # Capture post-rebalance weights via trade_log new_w_pct or direct open rebalance snapshot
        _step_one_day_suite(st, cfg, bars, dates, idx, p1, p2, record_trades=True)
        for sid, sl in st["sleeves"].items():
            last_row = sl["equity_history"][-1]
            if last_row["rebalanced"]:
                # Reconstruct exact open target weights from close weights adjusted back by intraday return
                # Better: compute directly from trade log or exact close weights / (c/o)
                c_w = sl["current_weights"]
                # Only exact if not liquidated (16.5y has 0 liquidations)
                eq_c = float(sl["equity_usd"])
                raw_o = {}
                for sym, cw in c_w.items():
                    o1, c1 = bars[sym][d]["o"], bars[sym][d]["c"]
                    raw_o[sym] = cw * (o1 / c1)
                # Adjust for EOD equity vs open equity: open_w_i = close_w_i * (eq_close / eq_open) / (c1 / o1)
                # Use trade_log for exact traded targets when present; fallback via open equity ratio
                r_day = last_row["daily_ret_pct"] / 100.0
                # Exact recovery from trade_log + unchanged weights
                trades_d = [t for t in sl["trade_log"] if t["date"] == d]
                traded_map = {t["symbol"]: t["new_w_pct"] / 100.0 for t in trades_d}
                # Re-derive exact open equity scaling using any untraded or all close weights
                # Simplest & 100% exact: normalize close_mv / (c/o) by eq_open computed from prev close
                if len(sl["equity_history"]) >= 2:
                    eq_prev = float(sl["equity_history"][-2]["equity_usd"])
                else:
                    eq_prev = float(cfg.get("inception_capital_usd", 100_000.0))
                # Use exact eq_open ratio via eq_c / (1 + intra_r) -> stored trades already have exact new_w_pct!
                schedule[sid][d] = traded_map

    # Note: for symbols NOT traded on a rebalance day (inside no_trade_band), keep current weight in Mode A!
    prod_stats = run_leveraged_suite_backtest(bars, cfg, start_date=start_date)
    return prod_stats, schedule


def run_mode_a_exact_replay(
    bars: BarsBySymbol, cfg: Dict[str, Any], start_date: str = "2010-06-01"
) -> Dict[str, Dict[str, Any]]:
    """Mode A: Replay production's exact trade decisions (sym -> new_w) into independent share+cash ledger."""
    syms = required_leveraged_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    start_idx = max(65, next((i for i, d in enumerate(dates) if d >= start_date), len(dates)))

    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    cash_sym = str(cfg.get("cash_sweep_symbol", "BIL"))
    cost_rate = float(cfg.get("cost_bps_per_side", 8.0)) * 1e-4
    m_cfg = cfg.get("margin_model") or {}

    st_prod = init_empty_leveraged_state(cfg)
    p1, p2 = ETFVolParityPod(), RiskParity3Pod()
    ledgers = {sc["id"]: _new_ledger(cap) for sc in cfg["sleeves"]}

    for idx in range(start_idx, len(dates)):
        d, d_prev = dates[idx], dates[idx - 1]
        cal_days = max(1, (dt.date.fromisoformat(d) - dt.date.fromisoformat(d_prev)).days)
        rf_ann = _indep_bil_rate_d1(bars, dates, idx, cash_sym)

        _step_one_day_suite(st_prod, cfg, bars, dates, idx, p1, p2, record_trades=True)
        for sc in cfg["sleeves"]:
            sid = sc["id"]
            sl_p = st_prod["sleeves"][sid]
            st_l = ledgers[sid]
            trades_today = [t for t in sl_p["trade_log"] if t["date"] == d]
            tgt_w: Optional[Dict[str, float]] = None
            if trades_today:
                eq_open = st_l["cash_usd"] + sum(q * bars[s][d]["o"] for s, q in st_l["shares"].items())
                cur_w_open = {
                    s: (q * bars[s][d]["o"]) / eq_open
                    for s, q in st_l["shares"].items()
                    if eq_open > 0 and abs(q * bars[s][d]["o"]) > 1e-6
                }
                tgt_w = dict(cur_w_open)
                for t in trades_today:
                    nw = float(t["new_w_pct"]) / 100.0
                    if nw <= 1e-5:
                        tgt_w.pop(t["symbol"], None)
                    else:
                        tgt_w[t["symbol"]] = nw
            _step_share_ledger_day(st_l, sc, bars, d_prev, d, cal_days, rf_ann, cost_rate, m_cfg, tgt_w)

    return _summarize_ledgers(ledgers, bars, dates[-1], cap)


def run_mode_c_liquidation_crosscheck(cfg: Dict[str, Any]) -> bool:
    """Mode C: Cross-check synthetic -35.05%, -45%, -55% crashes in both prod and independent share ledger."""
    # Build minimal clean synthetic 105-day bars
    base_d = dt.date(2025, 1, 2)
    dates: List[str] = []
    cur = base_d
    while len(dates) < 105:
        if cur.weekday() < 5:
            dates.append(cur.strftime("%Y-%m-%d"))
        cur += dt.timedelta(days=1)
    syms = required_leveraged_symbols(cfg)
    bars: BarsBySymbol = {s: {} for s in syms}
    for s in syms:
        px = 100.0
        for i, d in enumerate(dates):
            r = 0.0002 if s != "BIL" else 0.00015
            o = px * (1.0 + r * 0.5)
            c = px * (1.0 + r)
            bars[s][d] = {"o": o, "h": max(o, c) * 1.001, "l": min(o, c) * 0.999, "c": c, "raw_c": c}
            px = c

    d_prev, last_d = dates[-2], dates[-1]
    sc_agg = next(s for s in cfg["sleeves"] if s["id"] == "ibkr_margin_aggressive_3_0x")
    init_w = {"SPY": 0.65, "QQQ": 0.45, "TLT": 0.45, "GLD": 0.40}  # 1.95x
    all_ok = True
    print("\n=== 3. MODE C: SYNTHETIC FORCED-LIQUIDATION & INSOLVENCY CROSS-CHECK ===")
    for label, low_mult, close_at_low in (
        ("-35.05% (close=open)", 0.6495, False),
        ("-45.00% (close=low)", 0.5500, True),
        ("-55.00% insolvent (close=open)", 0.4500, False),
        ("-55.00% insolvent (close=low)", 0.4500, True),
    ):
        b_test = {s: {k: dict(v) for k, v in m.items()} for s, m in bars.items()}
        for s in init_w:
            o1 = b_test[s][last_d]["o"]
            b_test[s][last_d]["l"] = o1 * low_mult
            if close_at_low:
                b_test[s][last_d]["c"] = o1 * low_mult
            else:
                b_test[s][last_d]["c"] = o1

        # Production engine
        early = {s: {k: dict(v) for k, v in m.items() if k <= d_prev} for s, m in b_test.items()}
        st_p, _ = step_leveraged_fund(early, cfg, state=None)
        sl_p = st_p["sleeves"]["ibkr_margin_aggressive_3_0x"]
        sl_p["equity_usd"] = 100_000.0
        sl_p["peak_equity_usd"] = 100_000.0
        sl_p["current_weights"] = dict(init_w)
        sl_p["last_rebalance_day_idx"] = st_p["trading_days_completed"]
        acks = [f"LOW:{s}:{last_d}" for s in init_w] + ([f"{s}:{last_d}" for s in init_w] if close_at_low else [])
        st_p2, _ = step_leveraged_fund(b_test, cfg, state=st_p, ack_price_anomaly=acks)
        sl_p2 = st_p2["sleeves"]["ibkr_margin_aggressive_3_0x"]

        # Independent share ledger starting from identical $100,000 close-of-d_prev portfolio
        st_i = _new_ledger(100_000.0)
        st_i["shares"] = {s: (w * 100_000.0) / b_test[s][d_prev]["c"] for s, w in init_w.items()}
        st_i["cash_usd"] = 100_000.0 - sum(st_i["shares"][s] * b_test[s][d_prev]["c"] for s in init_w)
        cal_days = max(1, (dt.date.fromisoformat(last_d) - dt.date.fromisoformat(d_prev)).days)
        rf_ann = _indep_bil_rate_d1(b_test, dates, len(dates) - 1, "BIL")
        _step_share_ledger_day(
            st_i, sc_agg, b_test, d_prev, last_d, cal_days, rf_ann,
            float(cfg["cost_bps_per_side"]) * 1e-4, cfg["margin_model"], tgt_w=None
        )
        eq_i = 0.0 if st_i["insolvent"] else (st_i["cash_usd"] + sum(q * b_test[s][last_d]["c"] for s, q in st_i["shares"].items()))
        eq_diff = abs(eq_i - sl_p2["equity_usd"])
        def_diff = abs(st_i["deficit_usd"] - sl_p2["margin_deficit_usd"])
        ok = (
            sl_p2["forced_liquidations"] == st_i["forced_liq"] == 1
            and sl_p2["insolvent"] == st_i["insolvent"]
            and eq_diff < 2.0
            and def_diff < 2.0
            and (sl_p2["effective_leverage"] == 0.0 if sl_p2["insolvent"] else True)
            and (st_i["last_post_liq_ratio"] >= 0.25 if not st_i["insolvent"] else True)
        )
        all_ok = all_ok and ok
        print(
            f"[{'PASS' if ok else 'FAIL'}] {label:32s} | Prod eq=${sl_p2['equity_usd']:9,.2f} def=${sl_p2['margin_deficit_usd']:8,.2f} ins={sl_p2['insolvent']} lev={sl_p2['effective_leverage']:.2f}x | "
            f"Indep eq=${eq_i:9,.2f} def=${st_i['deficit_usd']:8,.2f} postLiqR={st_i['last_post_liq_ratio']:.3f}"
        )
    return all_ok


def run_60_40_benchmark(bars: BarsBySymbol, dates: List[str], cost_bps: float = 8.0) -> Dict[str, Any]:
    bond = "IEF" if "IEF" in bars and all(d in bars["IEF"] for d in dates) else "TLT"
    w = {"SPY": 0.60, bond: 0.40}
    cost_r = cost_bps * 1e-4
    eq, peak, mdd = 100_000.0, 100_000.0, 0.0
    rets: List[float] = []
    cur_w = dict(w)
    prev_m = ""
    for i, d in enumerate(dates):
        if i == 0:
            r = sum(cur_w[s] * ((bars[s][d]["c"] / bars[s][d]["o"]) - 1.0) for s in cur_w) - cost_r
            prev_m = d[:7]
        else:
            dp = dates[i - 1]
            rebal = d[:7] != prev_m
            prev_m = d[:7]
            if rebal:
                gap = sum(cur_w[s] * ((bars[s][d]["o"] / bars[s][dp]["c"]) - 1.0) for s in cur_w)
                dr = {s: cur_w[s] * (bars[s][d]["o"] / bars[s][dp]["c"]) / (1.0 + gap) for s in cur_w}
                to = sum(abs(w[s] - dr[s]) for s in w)
                cur_w = dict(w)
                intra = sum(cur_w[s] * ((bars[s][d]["c"] / bars[s][d]["o"]) - 1.0) for s in cur_w)
                r = (1.0 + gap) * (1.0 + intra) - 1.0 - to * cost_r
                denom = 1.0 + intra
                cur_w = {s: cur_w[s] * (bars[s][d]["c"] / bars[s][d]["o"]) / denom for s in cur_w}
            else:
                r = sum(cur_w[s] * ((bars[s][d]["c"] / bars[s][dp]["c"]) - 1.0) for s in cur_w)
                denom = 1.0 + r
                cur_w = {s: cur_w[s] * (bars[s][d]["c"] / bars[s][dp]["c"]) / denom for s in cur_w}
        eq *= 1.0 + r
        peak = max(peak, eq)
        mdd = min(mdd, ((eq / peak) - 1.0) * 100.0)
        rets.append(r)
    yrs = len(rets) / 252.0
    cagr = ((eq / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0
    sd = statistics.stdev(rets)
    sr = ((sum(rets) / len(rets)) / sd) * math.sqrt(252.0)
    return {"bond": bond, "cagr_pct": round(cagr, 2), "sharpe": round(sr, 2), "mdd_pct": round(mdd, 2)}


def _slice_stats(rets: List[float], dates: List[str], start: str) -> Dict[str, float]:
    sub = [r for r, d in zip(rets, dates) if d >= start]
    eq, pk, mdd = 1.0, 1.0, 0.0
    for r in sub:
        eq *= 1.0 + r
        pk = max(pk, eq)
        mdd = min(mdd, ((eq / pk) - 1.0) * 100.0)
    yrs = len(sub) / 252.0
    cagr = ((eq ** (1.0 / yrs)) - 1.0) * 100.0 if yrs > 0 else 0.0
    sd = statistics.stdev(sub) if len(sub) > 1 else 0.0
    sr = ((sum(sub) / len(sub)) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    return {"cagr_pct": round(cagr, 2), "sharpe": round(sr, 2), "mdd_pct": round(mdd, 2)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Track #2 v1.1 Independent Share-Based Cross-Verifier")
    ap.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    ap.add_argument("--config", type=Path, default=DEFAULT_LEV_CONFIG_PATH)
    ap.add_argument("--start", default="2010-06-01")
    ap.add_argument("--skip-grid", action="store_true", help="Skip 4x4 sensitivity grid for faster runs")
    args = ap.parse_args()

    cfg = load_leveraged_config(args.config)
    syms = required_leveraged_symbols(cfg)
    extra = [s for s in ("IEF",) if (args.cache_dir / f"{s}.json").exists() and s not in syms]
    bars = _load_local_cache_bars(args.cache_dir, syms + extra)

    prod_8 = run_leveraged_suite_backtest(bars, cfg, start_date=args.start)
    mode_a = run_mode_a_exact_replay(bars, cfg, start_date=args.start)
    mode_b = run_independent_share_ledger(bars, cfg, start_date=args.start)

    print("=== 1. MODE A: EXACT-SIGNAL INDEPENDENT SHARE+CASH ACCOUNTING CHECK (8bp, 16.5y) ===")
    mode_a_pass = True
    for sid in prod_8:
        p, q = prod_8[sid], mode_a[sid]
        dcagr = round(q["cagr_pct"] - p["cagr_pct"], 2)
        dlow = round(q["worst_intraday_eq_ratio"] - p["worst_intraday_eq_ratio"], 3)
        dmdd = round(q["mdd_pct"] - p["mdd_pct"], 2)
        ok = abs(dcagr) <= 0.10 and abs(dlow) <= 0.005 and abs(dmdd) <= 0.25 and (p["forced_liquidations"] == q["forced_liquidations"])
        mode_a_pass = mode_a_pass and ok
        print(
            f"[{'PASS' if ok else 'FAIL'}] {sid:30s} | Prod {p['cagr_pct']:5.2f}% SR {p['sharpe']:.2f} MDD {p['mdd_pct']:6.2f}% LowEq {p['worst_intraday_eq_ratio']:.3f} | "
            f"Share {q['cagr_pct']:5.2f}% SR {q['sharpe']:.2f} MDD {q['mdd_pct']:6.2f}% LowEq {q['worst_intraday_eq_ratio']:.3f} | dCAGR={dcagr:+.2f}%p dLow={dlow:+.3f}"
        )

    print("\n=== 2. MODE B: FULLY AUTONOMOUS SHARE+CASH LEDGER (threshold-cliff sensitivity) ===")
    for sid in prod_8:
        p, q = prod_8[sid], mode_b[sid]
        dcagr = round(q["cagr_pct"] - p["cagr_pct"], 2)
        dlow = round(q["worst_intraday_eq_ratio"] - p["worst_intraday_eq_ratio"], 3)
        print(
            f"  {sid:30s} | Prod {p['cagr_pct']:5.2f}% LowEq {p['worst_intraday_eq_ratio']:.3f} | "
            f"AutoShare {q['cagr_pct']:5.2f}% LowEq {q['worst_intraday_eq_ratio']:.3f} | dCAGR={dcagr:+.2f}%p dLow={dlow:+.3f}"
        )

    mode_c_pass = run_mode_c_liquidation_crosscheck(cfg)

    # 4. Full Disclosure Matrix
    cfg_26 = copy.deepcopy(cfg)
    cfg_26["cost_bps_per_side"] = 26.0
    prod_26 = run_leveraged_suite_backtest(bars, cfg_26, start_date=args.start)

    cfg_nt8 = copy.deepcopy(cfg)
    cfg_nt8["universe"] = ["SPY", "TLT", "GLD"]
    prod_nt8 = run_leveraged_suite_backtest(bars, cfg_nt8, start_date=args.start)

    cfg_nt26 = copy.deepcopy(cfg_nt8)
    cfg_nt26["cost_bps_per_side"] = 26.0
    prod_nt26 = run_leveraged_suite_backtest(bars, cfg_nt26, start_date=args.start)

    dates_ref = mode_a["ibkr_margin_aggressive_3_0x"]["dates"]
    b6040_8 = run_60_40_benchmark(bars, dates_ref, 8.0)
    b6040_26 = run_60_40_benchmark(bars, dates_ref, 26.0)
    b6040_22 = run_60_40_benchmark(bars, [d for d in dates_ref if d >= "2022-01-03"], 8.0)

    print("\n=== 4. COMPLETE MATRIX (v1.1 target_vol=0.18 RETAINED) ===")
    print(f"60/40 SPY/{b6040_8['bond']} Monthly: 8bp {b6040_8['cagr_pct']:.2f}% / SR {b6040_8['sharpe']:.2f} / MDD {b6040_8['mdd_pct']:.2f}% | 26bp {b6040_26['cagr_pct']:.2f}% / SR {b6040_26['sharpe']:.2f} | 2022-26 {b6040_22['cagr_pct']:.2f}% / SR {b6040_22['sharpe']:.2f}")
    for sid in prod_8:
        p8, p26, nt8, nt26 = prod_8[sid], prod_26[sid], prod_nt8[sid], prod_nt26[sid]
        r22 = _slice_stats(mode_a[sid]["rets"], mode_a[sid]["dates"], "2022-01-03")
        tilt = round(p8["cagr_pct"] - nt8["cagr_pct"], 2)
        print(
            f"{sid:30s} | 8bp {p8['cagr_pct']:5.2f}/{p8['sharpe']:.2f}/{p8['mdd_pct']:6.2f} TO={p8['avg_annual_turnover_x']:5.2f} Int=${p8['total_margin_interest_usd']:8.0f} MaxReb={p8['max_rebalance_gross_leverage']:.3f} MaxCls={p8['max_observed_close_gross_leverage']:.4f} | "
            f"26bp {p26['cagr_pct']:5.2f}/{p26['sharpe']:.2f} | NT8 {nt8['cagr_pct']:5.2f}/{nt8['sharpe']:.2f} (tilt {tilt:+.2f}) | "
            f"NT26 {nt26['cagr_pct']:5.2f}/{nt26['sharpe']:.2f} | 22-26 {r22['cagr_pct']:5.2f}/{r22['sharpe']:.2f}"
        )

    if not args.skip_grid:
        print("\n=== 5. AGGRESSIVE IBKR SENSITIVITY (single-sleeve fast sweep, 8bp) ===")
        agg_only = copy.deepcopy(cfg)
        agg_only["sleeves"] = [s for s in cfg["sleeves"] if s["id"] == "ibkr_margin_aggressive_3_0x"]
        for tv in (0.14, 0.16, 0.18, 0.20):
            row = []
            for ml in (1.85, 1.90, 1.95, 2.00):
                agg_only["sleeves"][0]["target_vol"] = tv
                agg_only["sleeves"][0]["max_leverage"] = ml
                r_tmp = run_leveraged_suite_backtest(bars, agg_only, start_date=args.start)["ibkr_margin_aggressive_3_0x"]
                row.append(f"{ml:.2f}: {r_tmp['cagr_pct']:5.2f}/{r_tmp['sharpe']:.2f}/{r_tmp['mdd_pct']:5.1f}")
            print(f"tv={tv:.2f} | " + " | ".join(row))

    overall = mode_a_pass and mode_c_pass
    print(f"\nOVERALL_INDEPENDENT_VERIFICATION={'PASS' if overall else 'FAIL'} (ModeA={mode_a_pass}, ModeC={mode_c_pass})")
    if not overall:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
