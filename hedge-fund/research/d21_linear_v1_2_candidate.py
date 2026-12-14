"""Isolated Production-Parity Research for `d21-linear` (`Track #2 v1.2` Candidate).

Pre-registration spec: `hedge-fund/research/specs/d21_linear_prod_parity_prereg.md`
Pre-registration SHA-256: c2f5863ccdfa170ff86525552ece2739ba84eb0484aa06f45c0dd6d461d27c34

ZERO modifications to any locked Arena, Core v1.2 (`fund-lock-v1.2`), Track #2 v1.1
(`fund-lev-lock-v1.1`), or live `state/` files. Pure Python stdlib only.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HEDGE_FUND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))

from hedge_fund.cli import _load_local_cache_bars
from hedge_fund.data import BarsBySymbol
from hedge_fund.engine import common_trading_dates, prior_closes_before
from hedge_fund.leveraged_engine import (
    DEFAULT_LEV_CONFIG_PATH,
    _effective_leverage_of,
    _estimate_tbill_annual_d1,
    _init_sleeve_state,
    _map_effective_to_cash_etf,
    _realized_portfolio_vol_d1,
    compute_ibkr_margin_interest_usd,
    load_leveraged_config,
    required_leveraged_symbols,
    run_leveraged_suite_backtest,
)
from hedge_fund.pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod

DEFAULT_CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)
KRW_PER_USD = 1300.0  # [미확인] constant FX used only for 2.5M KRW statutory deduction
CGT_RATE = 0.22
DEDUCTION_KRW = 2_500_000.0


def compute_dd_scale(
    open_dd: float,
    dd_warn: float,
    dd_warn_scale: float,
    dd_hard: float,
    dd_hard_scale: float,
    throttle_mode: str,
) -> Tuple[float, str]:
    """Compute drawdown risk scale: production step ('step') vs continuous linear ('linear')."""
    if open_dd <= dd_hard:
        rstate = "HARD_THROTTLE"
        return dd_hard_scale, rstate
    if open_dd <= dd_warn:
        rstate = "WARN_THROTTLE"
        if throttle_mode == "linear":
            span = max(1e-9, dd_warn - dd_hard)
            t = max(0.0, min(1.0, (dd_warn - open_dd) / span))
            return 1.0 - t * (1.0 - dd_hard_scale), rstate
        return dd_warn_scale, rstate
    return 1.0, "NORMAL"


def precompute_d1_signals(
    bars: BarsBySymbol,
    dates: List[str],
    start_idx: int,
    universe: List[str],
    cash_sym: str,
    lookback: int = 252,
) -> List[Dict[str, Any]]:
    """Precompute shared strictly D-1 Core 60/40 signals once per universe for fast parity sweeps."""
    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    out: List[Dict[str, Any]] = []
    for idx in range(start_idx, len(dates)):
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
        v20 = _realized_portfolio_vol_d1(bars, dates, idx, w_core, 20)
        v60 = _realized_portfolio_vol_d1(bars, dates, idx, w_core, 60)
        vols = [v for v in (v20, v60) if v is not None and v > 0.015]
        port_vol = max(vols) if vols else 0.08
        rf_ann = _estimate_tbill_annual_d1(bars, dates, idx, cash_sym)
        out.append({"idx": idx, "w_core": w_core, "core_gross": cg, "port_vol": port_vol, "rf_ann": rf_ann, "regime": regime})
    return out


def run_production_parity_variant(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    dates: List[str],
    signals: List[Dict[str, Any]],
    mode: str = "v1_1_baseline",
) -> Dict[str, Dict[str, Any]]:
    """Run exact production v1.1 accounting for 'v1_1_baseline', 'd21_linear_pure', or 'd21_linear_hard_esc'.

    Also records exact dollar/share trade lots per sleeve so Korean moving-average realized CGT
    can be computed identically across all variants.
    """
    if mode == "v1_1_baseline":
        reb_every, throttle_mode, esc_mode = int(cfg.get("rebalance_every_n_days", 5)), "step", "any"
    elif mode == "d21_linear_pure":
        reb_every, throttle_mode, esc_mode = 21, "linear", "none"
    elif mode == "d21_linear_hard_esc":
        reb_every, throttle_mode, esc_mode = 21, "linear", "hard_only"
    else:
        raise ValueError(f"Unknown mode: {mode}")

    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    cash_sym = str(cfg.get("cash_sweep_symbol", "BIL"))
    etf_2x_map = cfg["etf_2x_map"]
    etf_3x_map = cfg["etf_3x_map"]
    cost_rate = float(cfg.get("cost_bps_per_side", 8.0)) * 1e-4
    m_cfg = cfg.get("margin_model") or {}
    t1_limit = float(m_cfg.get("tier1_limit_usd", 100_000.0))
    t1_spread = float(m_cfg.get("tier1_spread_ann", cfg.get("margin_spread_ann", 0.015)))
    t2_spread = float(m_cfg.get("tier2_spread_ann", 0.010))
    day_basis = float(m_cfg.get("day_count_basis", 360.0))
    regt_cap = float(m_cfg.get("regt_initial_max_gross", 2.0))
    maint_floor = float(m_cfg.get("maintenance_equity_floor", 0.25))
    liq_target = max(maint_floor + 0.01, float(m_cfg.get("liquidation_target_equity_ratio", 0.30)))
    liq_slip = max(cost_rate, float(m_cfg.get("forced_liquidation_slip_bps", 25.0)) * 1e-4)
    cash_band = float(cfg.get("cash_sweep_band", 0.03))
    cash_min = float(cfg.get("cash_sweep_min_weight", 0.02))

    sleeves = {s["id"]: _init_sleeve_state(s, cap) for s in cfg["sleeves"]}
    tax_trades: Dict[str, List[Dict[str, Any]]] = {s["id"]: [] for s in cfg["sleeves"]}
    gross_rows: Dict[str, List[Dict[str, Any]]] = {s["id"]: [] for s in cfg["sleeves"]}
    prev_regime = "MID_NEUTRAL"

    for day_idx, sig in enumerate(signals):
        idx = sig["idx"]
        d, d_prev = dates[idx], dates[idx - 1]
        is_inception = day_idx == 0
        cal_days = max(1, (dt.date.fromisoformat(d) - dt.date.fromisoformat(d_prev)).days)
        w_core, core_gross = sig["w_core"], sig["core_gross"]
        port_vol, rf_ann, regime = sig["port_vol"], sig["rf_ann"], sig["regime"]
        regime_flip = (not is_inception) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))

        for scfg in cfg["sleeves"]:
            sid = scfg["id"]
            sl = sleeves[sid]
            eq_prev = float(sl["equity_usd"])
            if sl.get("insolvent") or eq_prev <= 0.0:
                gross_rows[sid].append({"date": d, "equity": 0.0, "return": 0.0, "dd": -1.0, "bil_usd": 0.0, "bil_c": bars[cash_sym][d]["c"]})
                continue

            held_w = {k: float(v) for k, v in (sl.get("current_weights") or {}).items() if abs(float(v)) > 1e-6}
            gap_r = 0.0
            drifted: Dict[str, float] = {}
            for sym, w in held_w.items():
                c0, o1 = bars[sym][d_prev]["c"], bars[sym][d]["o"]
                if c0 > 0 and o1 > 0:
                    rg = (o1 / c0) - 1.0
                    gap_r += w * rg
                    drifted[sym] = w * (1.0 + rg)
                else:
                    drifted[sym] = w
            eq_open = eq_prev * (1.0 + gap_r)
            if eq_open <= 0.0:
                sl["insolvent"] = True
                sl["equity_usd"] = 0.0
                sl["max_drawdown_pct"] = -100.0
                sl["current_weights"] = {}
                gross_rows[sid].append({"date": d, "equity": 0.0, "return": -1.0, "dd": -1.0, "bil_usd": 0.0, "bil_c": bars[cash_sym][d]["c"]})
                continue
            cur_w_open = {s: v / (1.0 + gap_r) for s, v in drifted.items() if abs(v) > 1e-6}

            peak_open = max(float(sl["peak_equity_usd"]), eq_open)
            open_dd = (eq_open / peak_open) - 1.0 if peak_open > 0 else 0.0
            dd_scale, open_risk_state = compute_dd_scale(
                open_dd,
                float(scfg["dd_warn"]),
                float(scfg["dd_warn_scale"]),
                float(scfg["dd_hard"]),
                float(scfg["dd_hard_scale"]),
                throttle_mode,
            )

            prev_rstate = str(sl.get("risk_state") or "NORMAL")
            if esc_mode == "any":
                risk_esc = (not is_inception) and (open_risk_state != prev_rstate)
            elif esc_mode == "hard_only":
                risk_esc = (not is_inception) and (open_risk_state == "HARD_THROTTLE") and (prev_rstate != "HARD_THROTTLE")
            else:
                risk_esc = False

            last_reb = sl.get("last_rebalance_day_idx")
            cadence = is_inception or (last_reb is None) or ((day_idx - int(last_reb)) >= reb_every)
            rebalance_due = cadence or regime_flip or risk_esc

            day_cost_usd = 0.0
            traded_to = 0.0
            if rebalance_due:
                max_lev = min(float(scfg["max_leverage"]), regt_cap) if scfg["track"] == "ibkr_margin" else float(scfg["max_leverage"])
                vol_mult = min(max_lev / max(core_gross, 0.25), max(0.35, float(scfg["target_vol"]) / port_vol))
                stress_cap = 1.0 if regime == "HIGH_STRESS" else max_lev
                eff_gross = min(stress_cap, max_lev, core_gross * vol_mult * dd_scale)
                sf = (eff_gross / core_gross) if core_gross > 1e-6 else 0.0
                eff_targets = {s: v * sf for s, v in w_core.items()}
                if scfg["track"] == "cash_etf":
                    desired_w = _map_effective_to_cash_etf(eff_targets, etf_2x_map, etf_3x_map, bool(scfg.get("allow_3x_etfs", False)))
                else:
                    desired_w = {s: round(v, 5) for s, v in eff_targets.items() if v > 1e-4}

                band = float(scfg["no_trade_band"])
                new_w: Dict[str, float] = {}
                for sym in sorted((set(cur_w_open) | set(desired_w)) - {cash_sym}):
                    cur, tgt = cur_w_open.get(sym, 0.0), desired_w.get(sym, 0.0)
                    full_exit = abs(cur) > 1e-4 and abs(tgt) <= 1e-4
                    fresh_entry = abs(cur) <= 1e-4 and abs(tgt) >= max(0.015, band * 0.5)
                    eff = tgt if (full_exit or fresh_entry or abs(tgt - cur) > band or is_inception) else cur
                    if abs(eff) > 1e-4:
                        new_w[sym] = round(eff, 5)

                risky_sum = sum(abs(v) for v in new_w.values())
                if scfg["track"] == "cash_etf" and risky_sum > 0.995:
                    new_w = {s: round(v * (0.995 / risky_sum), 5) for s, v in new_w.items()}
                    risky_sum = sum(abs(v) for v in new_w.values())
                elif scfg["track"] == "ibkr_margin" and risky_sum > max_lev:
                    new_w = {s: round(v * (max_lev / risky_sum), 5) for s, v in new_w.items()}
                    risky_sum = sum(abs(v) for v in new_w.values())
                if scfg["track"] == "ibkr_margin":
                    sl["max_rebalance_gross_leverage"] = round(max(float(sl.get("max_rebalance_gross_leverage", 0.0)), risky_sum), 4)

                target_idle = max(0.0, 0.99 - risky_sum)
                cur_cash = cur_w_open.get(cash_sym, 0.0)
                sweep_chg = abs(target_idle - cur_cash) > cash_band or (cur_cash < 1e-4 and target_idle >= cash_min) or target_idle < cash_min
                eff_cash = target_idle if sweep_chg else min(cur_cash, max(0.0, 0.995 - risky_sum))
                if eff_cash >= cash_min:
                    new_w[cash_sym] = round(eff_cash, 5)

                sl["last_rebalance_day_idx"] = day_idx
                for sym in sorted(set(cur_w_open) | set(new_w)):
                    prev_w, tgt_w = cur_w_open.get(sym, 0.0), new_w.get(sym, 0.0)
                    dw = tgt_w - prev_w
                    if abs(dw) <= 1e-4:
                        continue
                    traded_to += abs(dw)
                    notional = abs(dw) * eq_open
                    c_usd = notional * cost_rate
                    day_cost_usd += c_usd
                    px_o = float(bars[sym][d]["o"])
                    tax_trades[sid].append(
                        {"date": d, "symbol": sym, "side": "BUY" if dw > 0 else "SELL", "shares": notional / px_o, "price": px_o, "fee": c_usd}
                    )
            else:
                new_w = dict(cur_w_open)

            gross_inv = sum(abs(v) for v in new_w.values())
            borrowed_frac = max(0.0, gross_inv - 1.0)
            liquidated_today = False
            dyn_liq_cut = 0.0
            if scfg["track"] == "ibkr_margin" and borrowed_frac > 1e-5:
                low_mv_factor = sum(
                    w * (min(bars[sym][d]["l"], bars[sym][d]["o"], bars[sym][d]["c"]) / bars[sym][d]["o"])
                    for sym, w in new_w.items()
                    if bars[sym][d]["o"] > 0
                )
                low_eq_factor = low_mv_factor - borrowed_frac
                low_eq_ratio = (low_eq_factor / low_mv_factor) if low_mv_factor > 1e-9 else -1.0
                sl["worst_intraday_eq_ratio"] = round(min(float(sl.get("worst_intraday_eq_ratio", 1.0)), low_eq_ratio), 3)
                if low_eq_ratio < maint_floor:
                    liquidated_today = True
                    sl["forced_liquidations"] = int(sl.get("forced_liquidations", 0)) + 1
                    if low_eq_ratio <= liq_slip or (low_eq_factor - low_mv_factor * liq_slip) <= 0.0:
                        dyn_liq_cut = 1.0
                    else:
                        dyn_liq_cut = min(1.0, max(0.0, (liq_target - low_eq_ratio) / max(1e-6, liq_target - liq_slip)))

            intra_r = 0.0
            end_raw: Dict[str, float] = {}
            for sym, w in new_w.items():
                o1, l1, c1 = float(bars[sym][d]["o"]), float(bars[sym][d]["l"]), float(bars[sym][d]["c"])
                ri_close = (c1 / o1) - 1.0
                if liquidated_today:
                    eff_l1 = min(l1, o1, c1)
                    liq_w, keep_w = w * dyn_liq_cut, w * (1.0 - dyn_liq_cut)
                    distress_cost_r = liq_w * (eff_l1 / o1) * liq_slip
                    intra_r += liq_w * ((eff_l1 / o1) - 1.0) + keep_w * ri_close
                    day_cost_usd += eq_open * distress_cost_r
                    traded_to += abs(liq_w)
                    if keep_w > 1e-6:
                        end_raw[sym] = keep_w * (1.0 + ri_close)
                    tax_trades[sid].append(
                        {"date": d, "symbol": sym, "side": "SELL", "shares": (liq_w * eq_open) / o1, "price": eff_l1, "fee": eq_open * distress_cost_r}
                    )
                else:
                    intra_r += w * ri_close
                    end_raw[sym] = w * (1.0 + ri_close)

            margin_usd = 0.0
            if scfg["track"] == "ibkr_margin" and borrowed_frac > 1e-5:
                margin_usd = compute_ibkr_margin_interest_usd(
                    borrowed_usd=borrowed_frac * eq_open,
                    benchmark_ann=rf_ann,
                    calendar_days=cal_days,
                    tier1_limit_usd=t1_limit,
                    tier1_spread_ann=t1_spread,
                    tier2_spread_ann=t2_spread,
                    day_count_basis=day_basis,
                )

            eq_close_raw = eq_open * (1.0 + intra_r) - day_cost_usd - margin_usd
            if eq_close_raw <= 0.0:
                sl["insolvent"] = True
                sl["equity_usd"] = 0.0
                sl["max_drawdown_pct"] = -100.0
                sl["current_weights"] = {}
                gross_rows[sid].append({"date": d, "equity": 0.0, "return": -1.0, "dd": -1.0, "bil_usd": 0.0, "bil_c": bars[cash_sym][d]["c"]})
                continue

            eq_close = eq_close_raw
            day_ret = (eq_close / eq_prev) - 1.0
            if eq_close > float(sl["peak_equity_usd"]):
                sl["peak_equity_usd"] = round(eq_close, 2)
            dd_pct = ((eq_close / float(sl["peak_equity_usd"])) - 1.0) * 100.0
            if dd_pct < float(sl["max_drawdown_pct"]):
                sl["max_drawdown_pct"] = round(dd_pct, 2)

            end_w = {s: round((eq_open * v) / eq_close, 5) for s, v in end_raw.items() if abs(v) > 1e-6}
            end_gross = sum(abs(v) for v in end_w.values())
            sl["max_observed_close_gross_leverage"] = round(max(float(sl.get("max_observed_close_gross_leverage", 0.0)), end_gross), 4)
            sl["equity_usd"] = round(eq_close, 2)
            sl["risk_state"] = open_risk_state
            sl["current_weights"] = end_w
            sl["cumulative_cost_usd"] = round(float(sl["cumulative_cost_usd"]) + day_cost_usd, 2)
            sl["cumulative_margin_interest_usd"] = round(float(sl["cumulative_margin_interest_usd"]) + margin_usd, 2)
            sl["cumulative_turnover"] = round(float(sl["cumulative_turnover"]) + traded_to, 4)
            bil_usd = eq_close * end_w.get(cash_sym, 0.0)
            gross_rows[sid].append({"date": d, "equity": round(eq_close, 2), "return": round(day_ret * 100.0, 3) / 100.0, "dd": dd_pct / 100.0, "bil_usd": bil_usd, "bil_c": bars[cash_sym][d]["c"]})
        prev_regime = regime

    out: Dict[str, Dict[str, Any]] = {}
    for sid, sl in sleeves.items():
        rows = gross_rows[sid]
        rets = [r["return"] for r in rows]
        n = len(rets)
        yrs = n / 252.0
        eq = float(sl["equity_usd"])
        cagr = ((eq / cap) ** (1.0 / yrs) - 1.0) * 100.0 if (yrs > 0 and eq > 0) else -100.0
        sd = statistics.stdev(rets) if n > 1 else 0.0
        sr = ((sum(rets) / n) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
        out[sid] = {
            "cagr_pct": round(cagr, 2),
            "sharpe": round(sr, 2),
            "mdd_pct": round(float(sl["max_drawdown_pct"]), 2),
            "avg_annual_turnover_x": round(float(sl["cumulative_turnover"]) / yrs, 2),
            "total_margin_interest_usd": round(float(sl["cumulative_margin_interest_usd"]), 2),
            "worst_intraday_eq_ratio": float(sl["worst_intraday_eq_ratio"]),
            "forced_liquidations": int(sl["forced_liquidations"]),
            "max_rebalance_gross_leverage": float(sl["max_rebalance_gross_leverage"]),
            "max_observed_close_gross_leverage": float(sl["max_observed_close_gross_leverage"]),
            "rows": rows,
            "trades": tax_trades[sid],
        }
    return out


def run_60_40_with_trades(bars: BarsBySymbol, dates: List[str], cost_bps: float = 8.0) -> Dict[str, Any]:
    """Monthly 60/40 SPY/IEF with exact share trades for fair Korean realized CGT comparison."""
    bond = "IEF" if "IEF" in bars and all(d in bars["IEF"] for d in dates) else "TLT"
    target = {"SPY": 0.60, bond: 0.40}
    cost_r = cost_bps * 1e-4
    cash = 100_000.0
    shares: Dict[str, float] = {}
    trades: List[Dict[str, Any]] = []
    rows: List[Dict[str, Any]] = []
    peak = 100_000.0
    prev_m = ""
    for i, d in enumerate(dates):
        eq_prev = 100_000.0 if i == 0 else rows[-1]["equity"]
        rebal = (i == 0) or (d[:7] != prev_m)
        prev_m = d[:7]
        if rebal:
            eq_open = cash + sum(shares.get(s, 0.0) * bars[s][d]["o"] for s in target)
            for s, w in target.items():
                px = bars[s][d]["o"]
                tgt_sh = (w * eq_open) / px
                cur_sh = shares.get(s, 0.0)
                dsh = tgt_sh - cur_sh
                if abs(dsh) * px > 1.0:
                    fee = abs(dsh) * px * cost_r
                    cash -= dsh * px + fee
                    shares[s] = tgt_sh
                    trades.append({"date": d, "symbol": s, "side": "BUY" if dsh > 0 else "SELL", "shares": abs(dsh), "price": px, "fee": fee})
        eq_c = cash + sum(shares.get(s, 0.0) * bars[s][d]["c"] for s in target)
        peak = max(peak, eq_c)
        rows.append({"date": d, "equity": eq_c, "return": (eq_c / eq_prev) - 1.0, "dd": (eq_c / peak) - 1.0, "bil_usd": 0.0, "bil_c": bars["BIL"][d]["c"]})
    rets = [r["return"] for r in rows]
    yrs = len(rets) / 252.0
    cagr = ((rows[-1]["equity"] / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0
    sd = statistics.stdev(rets)
    sr = ((sum(rets) / len(rets)) / sd) * math.sqrt(252.0)
    mdd = min(r["dd"] for r in rows) * 100.0
    return {"cagr_pct": round(cagr, 2), "sharpe": round(sr, 2), "mdd_pct": round(mdd, 2), "rows": rows, "trades": trades}


def kr_after_tax_series(gross_rows: List[Dict[str, Any]], trades: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Korean moving-average realized 22% CGT (>2.5M KRW/yr) + 15% BIL delta proxy, proportional net compounding."""
    qty: Dict[str, float] = defaultdict(float)
    basis: Dict[str, float] = defaultdict(float)
    gains_by_yr: Dict[int, float] = defaultdict(float)
    for t in sorted(trades, key=lambda x: (x["date"], x["symbol"], x["side"])):
        s, q, px, fee, y = t["symbol"], float(t["shares"]), float(t["price"]), float(t["fee"]), int(t["date"][:4])
        if t["side"] == "BUY":
            qty[s] += q
            basis[s] += q * px + fee
        else:
            avg = (basis[s] / qty[s]) if qty[s] > 1e-12 else 0.0
            gains_by_yr[y] += q * px - fee - q * avg
            qty[s] -= q
            basis[s] -= q * avg
            if qty[s] < 1e-9:
                qty[s] = basis[s] = 0.0

    net = 100_000.0
    prev_gross = 100_000.0
    peak = net
    out_rows: List[Dict[str, Any]] = []
    for i, r in enumerate(gross_rows):
        g_eq = r["equity"]
        net = net * (g_eq / prev_gross) if prev_gross > 0 else 0.0
        # 15% US withholding proxy on positive BIL adjusted price move (proportional to net/gross)
        if i > 0 and g_eq > 0:
            prev_r = gross_rows[i - 1]
            bil_shares = (prev_r["bil_usd"] / prev_r["bil_c"]) if prev_r["bil_c"] > 0 else 0.0
            bil_inc = max(0.0, r["bil_c"] - prev_r["bil_c"]) * bil_shares
            net = max(0.0, net - bil_inc * 0.15 * (net / g_eq))
        is_eoy = (i == len(gross_rows) - 1) or (gross_rows[i + 1]["date"][:4] != r["date"][:4])
        if is_eoy and g_eq > 0:
            y = int(r["date"][:4])
            scale = net / g_eq
            realized_net_usd = gains_by_yr.get(y, 0.0) * scale
            tax_usd = max(0.0, (realized_net_usd * KRW_PER_USD - DEDUCTION_KRW) * CGT_RATE / KRW_PER_USD)
            net = max(0.0, net - tax_usd)
        prev_gross = g_eq
        peak = max(peak, net)
        prev_net = out_rows[-1]["equity"] if out_rows else 100_000.0
        out_rows.append({"date": r["date"], "equity": net, "return": (net / prev_net) - 1.0 if prev_net > 0 else 0.0, "dd": (net / peak) - 1.0 if peak > 0 else -1.0})
    rets = [r["return"] for r in out_rows]
    yrs = len(rets) / 252.0
    cagr = ((out_rows[-1]["equity"] / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0 if (yrs > 0 and out_rows[-1]["equity"] > 0) else -100.0
    sd = statistics.stdev(rets) if len(rets) > 1 else 0.0
    sr = ((sum(rets) / len(rets)) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    mdd = min(r["dd"] for r in out_rows) * 100.0
    return {"cagr_pct": round(cagr, 2), "sharpe": round(sr, 3), "mdd_pct": round(mdd, 2), "rows": out_rows}


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _inv_norm(p: float) -> float:
    a = [-39.6968302866538, 220.946098424521, -275.928510446969, 138.357751867269, -30.6647980661472, 2.50662827745924]
    b = [-54.4760987982241, 161.585836858041, -155.698979859887, 66.8013118877197, -13.2806815528857]
    c = [-0.00778489400243029, -0.322396458041136, -2.40075827716184, -2.54973253934373, 4.37466414146497, 2.93816398269878]
    d = [0.00778469570904146, 0.32246712907004, 2.445134137143, 3.75440866190742]
    if p < 0.02425:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
    if p > 1.0 - 0.02425:
        return -_inv_norm(1.0 - p)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)


def daily_dsr(rets: List[float], n_trials: int = 31) -> float:
    """Correct per-observation (daily) Bailey-Lopez de Prado Deflated Sharpe Ratio."""
    n = len(rets)
    if n < 5:
        return 0.0
    m = sum(rets) / n
    sd = statistics.stdev(rets)
    if sd <= 1e-12:
        return 0.0
    sr_d = m / sd
    z = [(x - m) / sd for x in rets]
    skew = sum(v ** 3 for v in z) / n
    kurt = sum(v ** 4 for v in z) / n
    gamma = 0.5772156649
    emax = (1.0 - gamma) * _inv_norm(1.0 - 1.0 / n_trials) + gamma * _inv_norm(1.0 - 1.0 / (n_trials * math.e))
    sr0_d = emax / math.sqrt(n - 1)
    den = math.sqrt(max(1e-12, 1.0 - skew * sr_d + ((kurt - 1.0) / 4.0) * sr_d * sr_d))
    return round(_norm_cdf((sr_d - sr0_d) * math.sqrt(n - 1) / den), 3)


def stationary_bootstrap_p(ra: List[float], rb: List[float], b_reps: int = 1000, block_l: int = 20, seed: int = 56017) -> Tuple[float, float, float]:
    n = min(len(ra), len(rb))
    a, b = ra[-n:], rb[-n:]
    rng = random.Random(seed)
    p_jump = 1.0 / block_l
    diffs: List[float] = []
    for _ in range(b_reps):
        idx = rng.randrange(n)
        sa = sb = sa2 = sb2 = 0.0
        for _ in range(n):
            xa, xb = a[idx], b[idx]
            sa += xa
            sb += xb
            sa2 += xa * xa
            sb2 += xb * xb
            idx = rng.randrange(n) if rng.random() < p_jump else (idx + 1) % n
        ma, mb = sa / n, sb / n
        va = max(1e-18, (sa2 - n * ma * ma) / (n - 1))
        vb = max(1e-18, (sb2 - n * mb * mb) / (n - 1))
        diffs.append((ma / math.sqrt(va) - mb / math.sqrt(vb)) * math.sqrt(252.0))
    diffs.sort()
    p_val = sum(1 for x in diffs if x <= 0.0) / b_reps
    return round(p_val, 3), round(diffs[int(0.025 * b_reps)], 3), round(diffs[int(0.975 * b_reps)], 3)


def slice_window(rows: List[Dict[str, Any]], start: str, end: str) -> Dict[str, float]:
    part = [r for r in rows if start <= r["date"] <= end]
    if len(part) < 2:
        return {"cagr_pct": 0.0, "sharpe": 0.0, "cum_pct": 0.0}
    rets = [r["return"] for r in part[1:]]
    yrs = len(rets) / 252.0
    base, final = part[0]["equity"], part[-1]["equity"]
    cum = ((final / base) - 1.0) * 100.0 if base > 0 else -100.0
    cagr = ((final / base) ** (1.0 / yrs) - 1.0) * 100.0 if (base > 0 and final > 0 and yrs > 0) else -100.0
    sd = statistics.stdev(rets) if len(rets) > 1 else 0.0
    sr = ((sum(rets) / len(rets)) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    return {"cagr_pct": round(cagr, 2), "sharpe": round(sr, 3), "cum_pct": round(cum, 2)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Production-Parity d21-linear Research (Track #2 v1.2 Candidate)")
    ap.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    ap.add_argument("--out-json", type=Path, default=None)
    args = ap.parse_args()

    cfg8 = load_leveraged_config(DEFAULT_LEV_CONFIG_PATH)
    cfg26 = copy.deepcopy(cfg8)
    cfg26["cost_bps_per_side"] = 26.0
    cfg_nt8 = copy.deepcopy(cfg8)
    cfg_nt8["universe"] = ["SPY", "TLT", "GLD"]
    cfg_nt26 = copy.deepcopy(cfg_nt8)
    cfg_nt26["cost_bps_per_side"] = 26.0

    syms = required_leveraged_symbols(cfg8)
    extra = ["IEF"] if (args.cache_dir / "IEF.json").exists() else []
    bars = _load_local_cache_bars(args.cache_dir, syms + extra)
    dates = common_trading_dates(bars, syms)
    start_idx = max(65, next(i for i, d in enumerate(dates) if d >= "2010-06-01"))

    sig_all = precompute_d1_signals(bars, dates, start_idx, list(cfg8["universe"]), str(cfg8["cash_sweep_symbol"]))
    sig_nt = precompute_d1_signals(bars, dates, start_idx, ["SPY", "TLT", "GLD"], str(cfg8["cash_sweep_symbol"]))

    # 1. Exact Production-Parity Self-Check vs locked run_leveraged_suite_backtest
    prod_ref = run_leveraged_suite_backtest(bars, cfg8, start_date="2010-06-01")
    base_8 = run_production_parity_variant(bars, cfg8, dates, sig_all, mode="v1_1_baseline")
    max_parity_diff = max(abs(base_8[s]["cagr_pct"] - prod_ref[s]["cagr_pct"]) for s in prod_ref)
    print(f"=== 0. PRODUCTION-PARITY CHECK vs LOCKED v1.1 ENGINE: max_cagr_diff={max_parity_diff:.4f}%p ===")
    assert max_parity_diff == 0.0, f"Parity mismatch: {max_parity_diff}"

    # 2. Run all 3 modes across 8bp, 26bp, Non-Tech 8bp, Non-Tech 26bp
    modes = ("v1_1_baseline", "d21_linear_pure", "d21_linear_hard_esc")
    res: Dict[str, Dict[str, Any]] = {}
    for m in modes:
        res[m] = {
            "8bp": run_production_parity_variant(bars, cfg8, dates, sig_all, mode=m),
            "26bp": run_production_parity_variant(bars, cfg26, dates, sig_all, mode=m),
            "nt8": run_production_parity_variant(bars, cfg_nt8, dates, sig_nt, mode=m),
            "nt26": run_production_parity_variant(bars, cfg_nt26, dates, sig_nt, mode=m),
        }

    dates_bt = [r["date"] for r in base_8["ibkr_margin_balanced_2_0x"]["rows"]]
    b6040_8 = run_60_40_with_trades(bars, dates_bt, 8.0)
    b6040_26 = run_60_40_with_trades(bars, dates_bt, 26.0)
    b6040_26_at = kr_after_tax_series(b6040_26["rows"], b6040_26["trades"])
    print(f"Monthly 60/40 SPY/IEF: 8bp {b6040_8['cagr_pct']:.2f}% (SR {b6040_8['sharpe']:.2f}) | 26bp {b6040_26['cagr_pct']:.2f}% (SR {b6040_26['sharpe']:.2f}) | 26bp KR-AfterTax {b6040_26_at['cagr_pct']:.2f}% (SR {b6040_26_at['sharpe']:.3f})")

    summary_out: Dict[str, Any] = {"parity_max_diff_pp": max_parity_diff, "sleeves": {}}
    print("\n=== 1. FULL 6-SLEEVE PRODUCTION-PARITY COMPARISON (v1.1 vs d21_linear_pure vs d21_linear_hard_esc) ===")
    for sid in prod_ref:
        summary_out["sleeves"][sid] = {}
        print(f"\n--- {sid} ---")
        b26 = res["v1_1_baseline"]["26bp"][sid]
        b26_at = kr_after_tax_series(b26["rows"], b26["trades"])
        b_nt26 = res["v1_1_baseline"]["nt26"][sid]
        for m in modes:
            r8, r26, nt8, nt26 = res[m]["8bp"][sid], res[m]["26bp"][sid], res[m]["nt8"][sid], res[m]["nt26"][sid]
            at8 = kr_after_tax_series(r8["rows"], r8["trades"])
            at26 = kr_after_tax_series(r26["rows"], r26["trades"])
            wf1 = slice_window(at26["rows"], "2010-06-01", "2018-12-31")
            wf2 = slice_window(at26["rows"], "2019-01-01", "2026-12-04")
            e22_26 = slice_window(r26["rows"], "2022-01-03", "2026-12-04")
            covid = slice_window(r8["rows"], "2020-02-19", "2020-03-23")["cum_pct"]
            bear22 = slice_window(r8["rows"], "2022-01-03", "2022-12-30")["cum_pct"]
            tariff25 = slice_window(r8["rows"], "2025-02-19", "2025-04-08")["cum_pct"]
            dsr31 = daily_dsr([x["return"] for x in r26["rows"]], n_trials=31)
            if m == "v1_1_baseline":
                p_base, p_nt, p_6040 = (None, None, None)
            else:
                p_base = stationary_bootstrap_p([x["return"] for x in at26["rows"]], [x["return"] for x in b26_at["rows"]])[0]
                p_nt = stationary_bootstrap_p([x["return"] for x in nt26["rows"]], [x["return"] for x in b_nt26["rows"]])[0]
                p_6040 = stationary_bootstrap_p([x["return"] for x in at26["rows"]], [x["return"] for x in b6040_26_at["rows"]])[0]
            summary_out["sleeves"][sid][m] = {
                "8bp": [r8["cagr_pct"], r8["sharpe"], r8["mdd_pct"], r8["avg_annual_turnover_x"]],
                "26bp": [r26["cagr_pct"], r26["sharpe"], r26["mdd_pct"], r26["avg_annual_turnover_x"]],
                "at8": [at8["cagr_pct"], at8["sharpe"]],
                "at26": [at26["cagr_pct"], at26["sharpe"], at26["mdd_pct"]],
                "nt8": [nt8["cagr_pct"], nt8["sharpe"]],
                "nt26": [nt26["cagr_pct"], nt26["sharpe"]],
                "wf1_at26": [wf1["cagr_pct"], wf1["sharpe"]],
                "wf2_at26": [wf2["cagr_pct"], wf2["sharpe"]],
                "era22_26_26bp": [e22_26["cagr_pct"], e22_26["sharpe"]],
                "crises_8bp": {"covid": covid, "y2022": bear22, "tariff25": tariff25},
                "low_eq": r8["worst_intraday_eq_ratio"],
                "liq": r8["forced_liquidations"],
                "max_reb_gross": r8["max_rebalance_gross_leverage"],
                "dsr31_26bp": dsr31,
                "p_at26_vs_base": p_base,
                "p_nt26_vs_base": p_nt,
                "p_at26_vs_6040": p_6040,
            }
            p_str = "BASELINE" if p_base is None else f"p_at26={p_base:.3f} p_nt26={p_nt:.3f} p_6040={p_6040:.3f}"
            print(
                f"  {m:19s} | 8bp {r8['cagr_pct']:5.2f}/{r8['sharpe']:.2f}/{r8['mdd_pct']:6.2f} TO={r8['avg_annual_turnover_x']:5.2f} | "
                f"26bp {r26['cagr_pct']:5.2f}/{r26['sharpe']:.2f} | AT26 {at26['cagr_pct']:5.2f}/{at26['sharpe']:.3f} | "
                f"NT26 {nt26['cagr_pct']:5.2f}/{nt26['sharpe']:.2f} | WF {wf1['cagr_pct']:4.2f}/{wf2['cagr_pct']:4.2f} | "
                f"22-26(26bp) {e22_26['cagr_pct']:4.2f} | LowEq={r8['worst_intraday_eq_ratio']:.3f} Liq={r8['forced_liquidations']} | "
                f"COVID={covid:+5.1f} 2022={bear22:+5.1f} Tar25={tariff25:+5.1f} | DSR31={dsr31:.3f} | {p_str}"
            )

    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(summary_out, indent=2), encoding="utf-8")
        print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()
