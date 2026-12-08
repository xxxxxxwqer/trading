"""Deterministic, idempotent Virtual Multi-Asset Hedge Fund daily engine ($100,000 paper NAV).

Design invariants:
  - 100% virtual paper accounting; ZERO live brokerage order placement.
  - Strict D-1 zero look-ahead: weights decided at Open[t] use ONLY completed closes strictly before date t.
  - Dividend-safe return math: overnight gap (Close[t-1] -> Open[t]) and intraday (Open[t] -> Close[t])
    ratios are ALWAYS computed inside the same fresh Yahoo total-return fetch, never across stored snapshots.
  - Core-only deployment by default (Pod 1 ETF Vol-Parity 60% + Pod 2 Risk Parity 3 40%; FX/Futures satellite
    stays at 0% RESEARCH until passing its QuantConnect deployment gate).
  - Central CIO Risk Allocator enforces Cross-Pod Order Netting, 3% No-Trade Band, 35% single-asset cap,
    100% gross cap, and -5% (0.5x) / -10% (0.25x) portfolio drawdown throttle.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .data import BarsBySymbol
from .pods.cio_risk_allocator import CIOConfig, CIORiskAllocator
from .pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod

HEDGE_FUND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = HEDGE_FUND_ROOT / "config.json"
DEFAULT_STATE_PATH = HEDGE_FUND_ROOT / "state" / "fund_state.json"

LOCKED_RELATIVE_PATHS = (
    "config.json",
    "src/hedge_fund/engine.py",
    "src/hedge_fund/pods/cio_risk_allocator.py",
    "src/hedge_fund/pods/etf_vol_parity_pod.py",
)


def compute_strategy_hashes(root: Path = HEDGE_FUND_ROOT) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in LOCKED_RELATIVE_PATHS:
        p = root / rel
        if p.exists():
            # Normalize CRLF -> LF so Windows local & Ubuntu GitHub Actions produce identical SHA-256 locks
            normalized = p.read_bytes().replace(b"\r\n", b"\n")
            out[rel] = hashlib.sha256(normalized).hexdigest()[:16]
    return out


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def make_cio_from_config(cfg: Dict[str, Any], peak_equity: float = 0.0) -> CIORiskAllocator:
    budgets = {
        pid: float(meta.get("budget", 0.0))
        for pid, meta in (cfg.get("pods") or {}).items()
        if str(meta.get("status", "")).upper() == "ACTIVE" and float(meta.get("budget", 0.0)) > 0.0
    }
    c = cfg.get("cio") or {}
    cio = CIORiskAllocator(
        CIOConfig(
            pod_budgets=budgets,
            max_single_asset_weight=float(c.get("max_single_asset_weight", 0.35)),
            max_gross_leverage=float(c.get("max_gross_leverage", 1.0)),
            dd_warn_threshold=float(c.get("dd_warn_threshold", -0.05)),
            dd_warn_scale=float(c.get("dd_warn_scale", 0.50)),
            dd_hard_threshold=float(c.get("dd_hard_threshold", -0.10)),
            dd_hard_scale=float(c.get("dd_hard_scale", 0.25)),
            hard_flatten_on_breach=bool(c.get("hard_flatten_on_breach", False)),
            no_trade_band=float(c.get("no_trade_band", 0.03)),
        )
    )
    cio.peak_equity = float(peak_equity)
    return cio


def required_symbols(cfg: Dict[str, Any]) -> List[str]:
    syms = list(cfg["universe"])
    cs = cfg.get("cash_sweep_symbol")
    if cs and cs not in syms:
        syms.append(str(cs))
    return syms


def common_trading_dates(bars: BarsBySymbol, universe: List[str]) -> List[str]:
    sets = [set(bars.get(sym, {}).keys()) for sym in universe]
    if not sets:
        return []
    common = set.intersection(*sets)
    return sorted(common)


def prior_closes_before(
    bars: BarsBySymbol,
    dates: List[str],
    date_idx: int,
    universe: List[str],
    lookback: int = 252,
) -> Dict[str, List[float]]:
    """Completed daily total-return closes strictly BEFORE dates[date_idx] (zero look-ahead)."""
    start = max(0, date_idx - lookback)
    slice_dates = dates[start:date_idx]
    out: Dict[str, List[float]] = {}
    for sym in universe:
        m = bars[sym]
        out[sym] = [float(m[d]["c"]) for d in slice_dates]
    return out


def init_empty_state(cfg: Dict[str, Any], root: Path = HEDGE_FUND_ROOT) -> Dict[str, Any]:
    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    return {
        "schema_version": 1,
        "fund_name": cfg.get("fund_name", "Automated Multi-Asset Hedge Fund (Virtual Paper)"),
        "mode": "VIRTUAL_PAPER_ONLY",
        "inception_capital_usd": cap,
        "inception_date": None,
        "last_processed_date": None,
        "last_updated_utc": None,
        "trading_days_completed": 0,
        "equity_usd": cap,
        "peak_equity_usd": cap,
        "max_drawdown_pct": 0.0,
        "current_drawdown_pct": 0.0,
        "spy_equity_usd": cap,
        "spy_peak_equity_usd": cap,
        "spy_max_drawdown_pct": 0.0,
        "last_regime": "MID_NEUTRAL",
        "risk_state": "NORMAL",
        "dd_scale": 1.0,
        "last_rebalance_day_idx": None,
        "current_weights": {},
        "latest_pod_targets": {},
        "cumulative_cost_usd": 0.0,
        "cumulative_turnover": 0.0,
        "cumulative_netting_saved_weight": 0.0,
        "strategy_hashes": compute_strategy_hashes(root),
        "strategy_integrity_verified": True,
        "backtest_reference_22y": None,
        "equity_history": [],
        "trade_log": [],
    }


def verify_strategy_integrity(state: Dict[str, Any], root: Path = HEDGE_FUND_ROOT) -> Tuple[bool, Dict[str, str]]:
    current = compute_strategy_hashes(root)
    recorded = state.get("strategy_hashes") or {}
    if not recorded:
        return True, current
    ok = all(recorded.get(k) == v for k, v in current.items())
    return ok, current


def validate_daily_price_moves(
    bars: BarsBySymbol,
    d_prev: str,
    d: str,
    universe: List[str],
    cash_sym: Optional[str],
    max_risky_ret: float = 0.15,
    max_cash_ret: float = 0.05,
) -> None:
    """Halt immediately if a bad Yahoo bar or unadjusted split creates an implausible single-day ETF jump."""
    check_syms = list(universe) + ([cash_sym] if cash_sym and cash_sym in bars else [])
    for sym in check_syms:
        b0 = bars[sym].get(d_prev)
        b1 = bars[sym].get(d)
        if not b0 or not b1:
            raise RuntimeError(f"MISSING_BAR_HALT: {sym} missing bar on {d_prev} or {d}")
        c0, o1, c1 = float(b0["c"]), float(b1["o"]), float(b1["c"])
        if c0 <= 0 or o1 <= 0 or c1 <= 0:
            raise RuntimeError(f"NON_POSITIVE_PRICE_HALT: {sym} on {d} (c0={c0}, o1={o1}, c1={c1})")
        lim = max_cash_ret if sym == cash_sym else max_risky_ret
        r_cc = abs((c1 / c0) - 1.0)
        r_co = abs((o1 / c0) - 1.0)
        r_oc = abs((c1 / o1) - 1.0)
        worst = max(r_cc, r_co, r_oc)
        if worst > lim:
            raise RuntimeError(
                f"PRICE_ANOMALY_HALT: {sym} moved {worst*100:.2f}% on {d} (limit ±{lim*100:.1f}%; "
                f"c0={c0:.4f}, o1={o1:.4f}, c1={c1:.4f}). Inspect Yahoo split/bar data before resuming."
            )


def reconcile_ledger_history(state: Dict[str, Any]) -> Tuple[bool, str]:
    """Verify monotonic unique dates, no silent multi-week date skips, and compounded NAV consistency."""
    hist = state.get("equity_history") or []
    if not hist:
        return True, "empty ledger (pre-inception)"
    cap = float(state.get("inception_capital_usd", 100_000.0))
    comp = cap
    prev_d: Optional[dt.date] = None
    for row in hist:
        d_obj = dt.date.fromisoformat(row["date"])
        if prev_d is not None:
            gap_cal = (d_obj - prev_d).days
            if gap_cal <= 0:
                return False, f"Non-monotonic or duplicate date in equity_history: {row['date']} after {prev_d}"
            if gap_cal > 10:
                return False, f"Suspicious {gap_cal}-calendar-day ledger gap between {prev_d} and {d_obj}"
        prev_d = d_obj
        comp *= 1.0 + (float(row["daily_ret_pct"]) / 100.0)

    stored = float(state.get("equity_usd", cap))
    drift_pct = abs((comp / stored) - 1.0) * 100.0 if stored > 0 else 100.0
    if drift_pct > 0.25:
        return False, f"Compounded NAV ${comp:,.2f} diverges from stored ${stored:,.2f} by {drift_pct:.3f}%"
    if len(hist) != int(state.get("trading_days_completed", -1)):
        return False, f"equity_history len={len(hist)} != trading_days_completed={state.get('trading_days_completed')}"
    return True, f"{len(hist)} sessions verified (NAV drift {drift_pct:.4f}%)"


def _step_one_day(
    state: Dict[str, Any],
    cfg: Dict[str, Any],
    bars: BarsBySymbol,
    dates: List[str],
    date_idx: int,
    pod_etf: ETFVolParityPod,
    pod_rp3: RiskParity3Pod,
    cio: CIORiskAllocator,
) -> Dict[str, Any]:
    """Advance virtual fund ledger by exactly one completed US trading day dates[date_idx]."""
    d = dates[date_idx]
    d_prev = dates[date_idx - 1]
    universe: List[str] = list(cfg["universe"])
    cash_sym: Optional[str] = cfg.get("cash_sweep_symbol") or None
    cash_band = float(cfg.get("cash_sweep_band", 0.05))
    cash_min = float(cfg.get("cash_sweep_min_weight", 0.02))
    benchmark: str = str(cfg.get("benchmark", "SPY"))
    cost_rate = float(cfg.get("cost_bps_per_side", 5.0)) * 1e-4
    reb_every = int(cfg.get("rebalance_every_n_days", 5))
    lookback = int(cfg.get("history_closes_for_signals", 252))

    guards = cfg.get("guards") or {}
    validate_daily_price_moves(
        bars=bars,
        d_prev=d_prev,
        d=d,
        universe=universe,
        cash_sym=cash_sym,
        max_risky_ret=float(guards.get("max_daily_return_risky_pct", 0.15)),
        max_cash_ret=float(guards.get("max_daily_return_cash_sweep_pct", 0.05)),
    )

    eq_prev = float(state["equity_usd"])
    held_w: Dict[str, float] = {k: float(v) for k, v in (state.get("current_weights") or {}).items() if abs(float(v)) > 1e-6}
    day_idx = int(state["trading_days_completed"])
    is_inception = day_idx == 0

    # 1. Overnight gap (Close[d_prev] -> Open[d]) on carried weights
    gap_r = 0.0
    drifted_open: Dict[str, float] = {}
    for sym, w in held_w.items():
        c0 = bars[sym][d_prev]["c"]
        o1 = bars[sym][d]["o"]
        if c0 > 0 and o1 > 0:
            rg = (o1 / c0) - 1.0
            gap_r += w * rg
            drifted_open[sym] = w * (1.0 + rg) if w >= 0 else w * (1.0 - rg)
        else:
            drifted_open[sym] = w
    denom_open = max(1e-6, 1.0 + gap_r)
    cur_w_open = {s: v / denom_open for s, v in drifted_open.items() if abs(v) > 1e-6}
    eq_open = eq_prev * (1.0 + gap_r)

    # 2. Strictly D-1 signals using ONLY completed bars < d
    closes_prior = prior_closes_before(bars, dates, date_idx, universe, lookback=lookback)
    w_etf, regime = pod_etf.compute_targets(closes_prior)
    w_rp3 = pod_rp3.compute_targets(closes_prior)
    pod_targets = {
        "pod_etf_vol_parity": w_etf,
        "pod_risk_parity_3": w_rp3,
    }

    prev_regime = str(state.get("last_regime") or "MID_NEUTRAL")
    prev_risk_state = str(state.get("risk_state") or "NORMAL")
    regime_flip = (not is_inception) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))

    # Check current open drawdown risk state before deciding whether an off-cycle throttle rebalance is due
    _, open_risk_state, _ = cio.update_equity_and_get_scale(eq_open)
    risk_escalation = (not is_inception) and (open_risk_state != prev_risk_state)

    last_reb_idx = state.get("last_rebalance_day_idx")
    cadence_due = is_inception or (last_reb_idx is None) or ((day_idx - int(last_reb_idx)) >= reb_every)
    rebalance_due = cadence_due or regime_flip or risk_escalation

    rebalance_reason = (
        "INCEPTION"
        if is_inception
        else ("REGIME_FLIP" if regime_flip else ("RISK_THROTTLE" if risk_escalation else "WEEKLY_CADENCE"))
    )

    traded_turnover = 0.0
    day_cost_usd = 0.0
    new_trades: List[Dict[str, Any]] = []
    risk_state = open_risk_state
    dd_scale = float(state.get("dd_scale", 1.0))

    if rebalance_due:
        cur_risky_open = {s: w for s, w in cur_w_open.items() if s in universe}
        alloc = cio.allocate(
            pod_targets=pod_targets,
            current_weights=cur_risky_open,
            current_equity=eq_open,
        )
        new_w = dict(alloc.final_weights)
        # Sweep uninvested idle cash into 1-3M US Treasury Bill ETF (e.g. BIL) with its own no-trade band
        if cash_sym and cash_sym in bars and d in bars[cash_sym]:
            risky_gross = sum(abs(v) for v in new_w.values())
            target_idle = max(0.0, 0.99 - risky_gross)
            cur_cash_w = cur_w_open.get(cash_sym, 0.0)
            sweep_change = (
                abs(target_idle - cur_cash_w) > cash_band
                or (cur_cash_w < 1e-4 and target_idle >= cash_min)
                or target_idle < cash_min
            )
            eff_cash_w = target_idle if sweep_change else min(cur_cash_w, max(0.0, 0.995 - risky_gross))
            if eff_cash_w >= cash_min:
                new_w[cash_sym] = round(eff_cash_w, 5)

        risk_state = alloc.risk_state
        dd_scale = alloc.dd_scale
        state["last_rebalance_day_idx"] = day_idx
        state["cumulative_netting_saved_weight"] = round(
            float(state.get("cumulative_netting_saved_weight", 0.0)) + alloc.netting_saved_weight, 5
        )
        all_trade_syms = sorted(set(cur_w_open.keys()) | set(new_w.keys()))
        for sym in all_trade_syms:
            prev_w = cur_w_open.get(sym, 0.0)
            tgt_w = new_w.get(sym, 0.0)
            dw = tgt_w - prev_w
            if abs(dw) <= 1e-4:
                continue
            traded_turnover += abs(dw)
            notional = abs(dw) * eq_open
            c_usd = notional * cost_rate
            day_cost_usd += c_usd
            px_raw = bars[sym][d].get("raw_c", bars[sym][d]["c"])
            if abs(prev_w) < 1e-4 and tgt_w > 0:
                act = "BUY"
            elif abs(tgt_w) < 1e-4 and prev_w > 0:
                act = "EXIT"
            elif dw > 0:
                act = "ADD"
            else:
                act = "TRIM"
            tr_reason = "TBILL_SWEEP" if sym == cash_sym else rebalance_reason
            new_trades.append(
                {
                    "date": d,
                    "symbol": sym,
                    "action": act,
                    "prev_w_pct": round(prev_w * 100.0, 2),
                    "new_w_pct": round(tgt_w * 100.0, 2),
                    "delta_w_pct": round(dw * 100.0, 2),
                    "notional_usd": round(notional, 2),
                    "cost_usd": round(c_usd, 2),
                    "price": round(float(px_raw), 2),
                    "regime": regime,
                    "risk_state": risk_state,
                    "reason": tr_reason,
                }
            )
    else:
        new_w = dict(cur_w_open)

    # 3. Intraday Open[d] -> Close[d] return on post-rebalance weights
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

    cost_ret = (day_cost_usd / eq_prev) if eq_prev > 0 else 0.0
    day_ret = (1.0 + gap_r) * (1.0 + intra_r) - 1.0 - cost_ret
    eq_close = max(1.0, eq_prev * (1.0 + day_ret))

    # Update CIO & state peak equity / drawdown at Close[d]
    if eq_close > float(state["peak_equity_usd"]):
        state["peak_equity_usd"] = round(eq_close, 2)
    cio.peak_equity = max(cio.peak_equity, eq_close)
    dd_pct = ((eq_close / float(state["peak_equity_usd"])) - 1.0) * 100.0
    if dd_pct < float(state["max_drawdown_pct"]):
        state["max_drawdown_pct"] = round(dd_pct, 2)

    # 4. SPY benchmark mark-to-market (starts invested at Open[d] on inception day, close-to-close thereafter)
    spy_prev = float(state["spy_equity_usd"])
    if is_inception:
        spy_r = (bars[benchmark][d]["c"] / bars[benchmark][d]["o"]) - 1.0
    else:
        spy_r = (bars[benchmark][d]["c"] / bars[benchmark][d_prev]["c"]) - 1.0
    spy_close = spy_prev * (1.0 + spy_r)
    if spy_close > float(state["spy_peak_equity_usd"]):
        state["spy_peak_equity_usd"] = round(spy_close, 2)
    spy_dd_pct = ((spy_close / float(state["spy_peak_equity_usd"])) - 1.0) * 100.0
    if spy_dd_pct < float(state["spy_max_drawdown_pct"]):
        state["spy_max_drawdown_pct"] = round(spy_dd_pct, 2)

    denom_end = max(1e-6, 1.0 + intra_r)
    end_w = {s: round(v / denom_end, 5) for s, v in end_raw.items() if abs(v) > 1e-5}
    risky_exp_pct = round(sum(abs(v) for s, v in end_w.items() if s != cash_sym) * 100.0, 1)
    cash_sweep_pct = round((abs(end_w.get(cash_sym, 0.0)) * 100.0) if cash_sym else 0.0, 1)
    gross_exp_pct = round(sum(abs(v) for v in end_w.values()) * 100.0, 1)

    # Persist updated fields
    if is_inception:
        state["inception_date"] = d
    state["last_processed_date"] = d
    state["trading_days_completed"] = day_idx + 1
    state["equity_usd"] = round(eq_close, 2)
    state["current_drawdown_pct"] = round(dd_pct, 2)
    state["spy_equity_usd"] = round(spy_close, 2)
    state["last_regime"] = regime
    state["risk_state"] = risk_state
    state["dd_scale"] = dd_scale
    state["current_weights"] = end_w
    state["latest_pod_targets"] = pod_targets
    state["cumulative_cost_usd"] = round(float(state.get("cumulative_cost_usd", 0.0)) + day_cost_usd, 2)
    state["cumulative_turnover"] = round(float(state.get("cumulative_turnover", 0.0)) + traded_turnover, 4)

    state["equity_history"].append(
        {
            "date": d,
            "equity_usd": round(eq_close, 2),
            "spy_equity_usd": round(spy_close, 2),
            "daily_ret_pct": round(day_ret * 100.0, 3),
            "spy_daily_ret_pct": round(spy_r * 100.0, 3),
            "dd_pct": round(dd_pct, 2),
            "risky_exp_pct": risky_exp_pct,
            "cash_sweep_pct": cash_sweep_pct,
            "gross_exp_pct": gross_exp_pct,
            "regime": regime,
            "risk_state": risk_state,
            "rebalanced": rebalance_due,
        }
    )
    state["trade_log"].extend(new_trades)
    return {
        "date": d,
        "equity_usd": round(eq_close, 2),
        "daily_ret_pct": round(day_ret * 100.0, 3),
        "spy_daily_ret_pct": round(spy_r * 100.0, 3),
        "regime": regime,
        "risk_state": risk_state,
        "rebalanced": rebalance_due,
        "trades_executed": len(new_trades),
    }


def step_live_fund(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    state: Optional[Dict[str, Any]] = None,
    root: Path = HEDGE_FUND_ROOT,
    max_catchup_days: Optional[int] = None,
    allow_catchup: bool = False,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Process all new completed US trading days into the persistent virtual fund state (idempotent, ZERO silent skips)."""
    syms = required_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    if len(dates) < 70:
        raise RuntimeError(f"Insufficient aligned trading history ({len(dates)} days; need >= 70)")

    if state is None:
        state = init_empty_state(cfg, root=root)

    ok_hash, cur_hashes = verify_strategy_integrity(state, root=root)
    state["strategy_integrity_verified"] = ok_hash
    if not state.get("strategy_hashes"):
        state["strategy_hashes"] = cur_hashes

    guards = cfg.get("guards") or {}
    limit = int(max_catchup_days if max_catchup_days is not None else guards.get("max_catchup_days_without_override", 30))

    last_date = state.get("last_processed_date")
    if last_date is None:
        # First-ever live start: process ONLY the latest completed US trading day as Day 1!
        target_indices = [len(dates) - 1]
    else:
        target_indices = [i for i, d in enumerate(dates) if d > last_date]
        if len(target_indices) > limit and not allow_catchup:
            raise RuntimeError(
                f"CATCHUP_HALT: {len(target_indices)} missed trading days since {last_date} exceeds "
                f"limit={limit}. Refusing to silently skip days; re-run with --allow-catchup to replay ALL missed days."
            )

    if not target_indices:
        state["last_updated_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return state, []

    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    cio = make_cio_from_config(cfg, peak_equity=float(state.get("peak_equity_usd", 0.0)))

    summaries: List[Dict[str, Any]] = []
    for idx in target_indices:
        if idx < 65:
            continue
        summaries.append(_step_one_day(state, cfg, bars, dates, idx, pod_etf, pod_rp3, cio))

    state["last_updated_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return state, summaries


def run_historical_backtest(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    start_date: str = "2007-09-01",
    root: Path = HEDGE_FUND_ROOT,
) -> Dict[str, Any]:
    """Run the EXACT live VirtualFundEngine day-by-day over multi-decade history (zero code drift)."""
    syms = required_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    t0 = next((i for i, d in enumerate(dates) if d >= start_date and i >= 65), None)
    if t0 is None:
        raise RuntimeError(f"Cannot start backtest at {start_date}: aligned history {dates[0] if dates else 'empty'}..{dates[-1] if dates else 'empty'}")

    st = init_empty_state(cfg, root=root)
    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    cio = make_cio_from_config(cfg, peak_equity=float(st["inception_capital_usd"]))

    for idx in range(t0, len(dates)):
        _step_one_day(st, cfg, bars, dates, idx, pod_etf, pod_rp3, cio)

    hist = st["equity_history"]
    rets = [h["daily_ret_pct"] / 100.0 for h in hist]
    spy_rets = [h["spy_daily_ret_pct"] / 100.0 for h in hist]
    n = len(rets)
    yrs = n / 252.0
    cap = float(st["inception_capital_usd"])
    eq_end = float(st["equity_usd"])
    spy_end = float(st["spy_equity_usd"])

    cagr = ((eq_end / cap) ** (1.0 / yrs) - 1.0) * 100.0 if yrs > 0 else 0.0
    spy_cagr = ((spy_end / cap) ** (1.0 / yrs) - 1.0) * 100.0 if yrs > 0 else 0.0
    sd = statistics.stdev(rets) if n > 1 else 0.0
    spy_sd = statistics.stdev(spy_rets) if n > 1 else 0.0
    sharpe = (statistics.mean(rets) / sd * math.sqrt(252.0)) if sd > 1e-12 else 0.0
    spy_sharpe = (statistics.mean(spy_rets) / spy_sd * math.sqrt(252.0)) if spy_sd > 1e-12 else 0.0
    ann_vol = sd * math.sqrt(252.0) * 100.0
    avg_to = float(st["cumulative_turnover"]) / max(1.0, yrs)
    throttle_days = sum(1 for h in hist if h["risk_state"] != "NORMAL")

    return {
        "start_date": hist[0]["date"],
        "end_date": hist[-1]["date"],
        "trading_days": n,
        "years": round(yrs, 1),
        "start_capital_usd": cap,
        "end_equity_usd": round(eq_end, 0),
        "spy_end_equity_usd": round(spy_end, 0),
        "cagr_pct": round(cagr, 2),
        "spy_cagr_pct": round(spy_cagr, 2),
        "sharpe": round(sharpe, 2),
        "spy_sharpe": round(spy_sharpe, 2),
        "ann_vol_pct": round(ann_vol, 2),
        "mdd_pct": st["max_drawdown_pct"],
        "spy_mdd_pct": st["spy_max_drawdown_pct"],
        "avg_annual_turnover_x": round(avg_to, 2),
        "total_trades": len(st["trade_log"]),
        "total_cost_usd": st["cumulative_cost_usd"],
        "throttle_days": throttle_days,
    }


def save_state(state: Dict[str, Any], path: Path = DEFAULT_STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def load_state(path: Path = DEFAULT_STATE_PATH) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
