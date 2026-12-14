"""Production Virtual Paper Engine for Track #2 Leveraged 6-Sleeve Suite ($100,000 per sleeve).

Completely isolated from Core v1.2 locked files (`fund-lock-v1.2`) and AI Trading Arena:
  - Runs 6 independent $100k virtual paper sleeves side-by-side:
      3 Risk Tiers (Conservative 1.5x, Balanced 2.0x, Aggressive 3.0x)
      x 2 Execution Tracks (Track A Cash-Account 1x/2x/3x ETFs vs Track B IBKR Margin with dynamic BIL+1.50% borrowing cost).
  - Reuses Core v1.2 D-1 causal pods (ETFVolParityPod 60% + RiskParity3Pod 40%) without modifying them.
  - Built-in v1.2 hardened operational invariants from Day 1:
      1. Strict D-1 zero look-ahead (Open[t] fills using closes strictly < date t).
      2. Zero silent catchup skips: >30 missed trading days raises CATCHUP_HALT unless allow_catchup=True.
      3. Asset-tier single-day price-anomaly guard (1x ±15%, 2x ±30%, 3x ±45%, BIL ±5% -> PRICE_ANOMALY_HALT).
      4. Compounded NAV ledger reconciliation across all 6 sleeves.
      5. Independent SHA-256 lock manifest anchored to immutable git tag `fund-lev-lock-*`.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .data import BarsBySymbol
from .engine import HEDGE_FUND_ROOT, common_trading_dates, prior_closes_before
from .pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod

DEFAULT_LEV_CONFIG_PATH = HEDGE_FUND_ROOT / "leveraged_config.json"
DEFAULT_LEV_STATE_PATH = HEDGE_FUND_ROOT / "state" / "leveraged_state.json"

LEVERAGED_LOCKED_RELATIVE_PATHS = (
    "leveraged_config.json",
    "src/hedge_fund/leveraged_engine.py",
    "src/hedge_fund/pods/etf_vol_parity_pod.py",
)


def compute_leveraged_hashes(root: Path = HEDGE_FUND_ROOT) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in LEVERAGED_LOCKED_RELATIVE_PATHS:
        p = root / rel
        if p.exists():
            normalized = p.read_bytes().replace(b"\r\n", b"\n")
            out[rel] = hashlib.sha256(normalized).hexdigest()[:16]
    return out


def load_leveraged_config(path: Path = DEFAULT_LEV_CONFIG_PATH) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_leveraged_state(path: Path = DEFAULT_LEV_STATE_PATH) -> Optional[Dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def save_leveraged_state(state: Dict[str, Any], path: Path = DEFAULT_LEV_STATE_PATH) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def required_leveraged_symbols(cfg: Dict[str, Any]) -> List[str]:
    syms: List[str] = list(cfg["universe"])
    cs = cfg.get("cash_sweep_symbol")
    if cs and cs not in syms:
        syms.append(str(cs))
    for mapping_key in ("etf_2x_map", "etf_3x_map"):
        for v in (cfg.get(mapping_key) or {}).values():
            if v not in syms:
                syms.append(str(v))
    return syms


_SCOPED_ACK_RE = re.compile(r"^(?:(LOW):)?([A-Z0-9]+):(\d{4}-\d{2}-\d{2})$")


def parse_scoped_price_acks(entries: Optional[List[str]]) -> Tuple[set[Tuple[str, str]], set[Tuple[str, str]]]:
    """Parse strict scoped acks: 'SYM:YYYY-MM-DD' (open/close return) or 'LOW:SYM:YYYY-MM-DD' (intraday low drop).

    Blanket date-only acks are rejected fail-closed so acking one symbol never disables guards on other symbols
    or disables inverted-low sanity checks.
    """
    price_acks: set[Tuple[str, str]] = set()
    low_acks: set[Tuple[str, str]] = set()
    for raw in entries or []:
        tok = str(raw).strip()
        if not tok:
            continue
        m = _SCOPED_ACK_RE.match(tok.upper())
        if not m:
            raise ValueError(
                f"INVALID_ACK_SCOPE: '{raw}'. Blanket date acks are forbidden; "
                "use 'SYM:YYYY-MM-DD' (open/close jump) or 'LOW:SYM:YYYY-MM-DD' (intraday low drop)."
            )
        kind, sym, d_str = m.group(1), m.group(2), m.group(3)
        if kind == "LOW":
            low_acks.add((sym, d_str))
        else:
            price_acks.add((sym, d_str))
    return price_acks, low_acks


def validate_leveraged_daily_moves(
    bars: BarsBySymbol,
    d_prev: str,
    d: str,
    cfg: Dict[str, Any],
    ack_price_anomaly: Optional[List[str]] = None,
) -> List[Dict[str, str]]:
    """Halt immediately if a bad Yahoo bar, unadjusted split, or corrupt low tick creates an implausible jump.

    Returns a list of scoped operator acks actually exercised on date `d` for ledger audit logging.
    """
    guards = cfg.get("guards") or {}
    lim_1x = float(guards.get("max_daily_return_1x_pct", 0.15))
    lim_2x = float(guards.get("max_daily_return_2x_pct", 0.30))
    lim_3x = float(guards.get("max_daily_return_3x_pct", 0.45))
    lim_cash = float(guards.get("max_daily_return_cash_sweep_pct", 0.05))
    low_lim_1x = float(guards.get("max_low_intraday_drop_1x_pct", 0.20))
    low_lim_2x = float(guards.get("max_low_intraday_drop_2x_pct", 0.55))
    low_lim_3x = float(guards.get("max_low_intraday_drop_3x_pct", 0.65))
    low_lim_cash = float(guards.get("max_low_intraday_drop_cash_sweep_pct", 0.05))
    price_acks, low_acks = parse_scoped_price_acks(ack_price_anomaly)

    cash_sym = cfg.get("cash_sweep_symbol")
    set_2x = set((cfg.get("etf_2x_map") or {}).values())
    set_3x = set((cfg.get("etf_3x_map") or {}).values()) - set_2x
    exercised: List[Dict[str, str]] = []

    for sym in required_leveraged_symbols(cfg):
        b0 = bars.get(sym, {}).get(d_prev)
        b1 = bars.get(sym, {}).get(d)
        if not b0 or not b1:
            raise RuntimeError(f"MISSING_BAR_HALT: {sym} missing bar on {d_prev} or {d}")
        c0, o1, c1 = float(b0["c"]), float(b1["o"]), float(b1["c"])
        l1 = float(b1.get("l", 0.0))
        if c0 <= 0 or o1 <= 0 or c1 <= 0 or l1 <= 0:
            raise RuntimeError(
                f"NON_POSITIVE_PRICE_HALT: {sym} on {d} (c0={c0}, o1={o1}, l1={l1}, c1={c1})"
            )
        if sym == cash_sym:
            lim, low_lim = lim_cash, low_lim_cash
        elif sym in set_3x:
            lim, low_lim = lim_3x, low_lim_3x
        elif sym in set_2x:
            lim, low_lim = lim_2x, low_lim_2x
        else:
            lim, low_lim = lim_1x, low_lim_1x

        # Inverted low is physically impossible and is NEVER bypassed by any ack.
        min_oc = min(o1, c1)
        if l1 > min_oc * 1.001:
            raise RuntimeError(
                f"LOW_PRICE_ANOMALY_HALT: {sym} inverted low on {d} (l1={l1:.4f} > min(o1,c1)={min_oc:.4f}). "
                f"Inspect Yahoo bar data before resuming."
            )

        worst = max(abs((c1 / c0) - 1.0), abs((o1 / c0) - 1.0), abs((c1 / o1) - 1.0))
        if worst > lim:
            if (sym.upper(), d) in price_acks:
                exercised.append({"date": d, "symbol": sym, "guard": "PRICE_ANOMALY", "detail": f"move={worst*100:.2f}%"})
            else:
                raise RuntimeError(
                    f"PRICE_ANOMALY_HALT: {sym} moved {worst*100:.2f}% on {d} (limit ±{lim*100:.1f}%; "
                    f"c0={c0:.4f}, o1={o1:.4f}, c1={c1:.4f}). Inspect Yahoo split/bar data or pass --ack-price-anomaly {sym}:{d}."
                )

        low_drop = (min_oc - l1) / min_oc
        if low_drop > low_lim:
            if (sym.upper(), d) in low_acks:
                exercised.append({"date": d, "symbol": sym, "guard": "LOW_PRICE_ANOMALY", "detail": f"low_drop={low_drop*100:.2f}%"})
            else:
                raise RuntimeError(
                    f"LOW_PRICE_ANOMALY_HALT: {sym} intraday low dropped {low_drop*100:.2f}% below min(o,c) on {d} "
                    f"(limit {low_lim*100:.1f}%; o1={o1:.4f}, l1={l1:.4f}, c1={c1:.4f}). "
                    f"Inspect Yahoo bar data or pass --ack-price-anomaly LOW:{sym}:{d}."
                )
    return exercised


def _realized_portfolio_vol_d1(
    bars: BarsBySymbol,
    dates: List[str],
    date_idx: int,
    weights: Dict[str, float],
    window: int,
) -> Optional[float]:
    if date_idx <= window + 1 or not weights:
        return None
    if sum(abs(v) for v in weights.values()) <= 1e-6:
        return None
    rets: List[float] = []
    start = date_idx - window
    for idx in range(start, date_idx):
        d0, d1 = dates[idx - 1], dates[idx]
        rp = 0.0
        for sym, w in weights.items():
            c0, c1 = bars[sym][d0]["c"], bars[sym][d1]["c"]
            if c0 > 0 and c1 > 0:
                rp += w * ((c1 / c0) - 1.0)
        rets.append(rp)
    if len(rets) < max(10, window - 2):
        return None
    m = sum(rets) / len(rets)
    var = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, var))


def _estimate_tbill_annual_d1(bars: BarsBySymbol, dates: List[str], date_idx: int, cash_sym: str) -> float:
    """Estimate D-1 annualized T-bill rate from 21d BIL returns while filtering unadjusted ex-div drops (<-0.10%)."""
    if cash_sym not in bars or date_idx < 25:
        return 0.02
    w = min(21, date_idx - 1)
    rets: List[float] = []
    for idx in range(date_idx - w, date_idx):
        c0 = float(bars[cash_sym][dates[idx - 1]]["c"])
        c1 = float(bars[cash_sym][dates[idx]]["c"])
        if c0 > 0 and c1 > 0:
            rets.append((c1 / c0) - 1.0)
    clean = [r for r in rets if r > -0.001]
    if len(clean) >= max(5, w // 2):
        ann = (sum(clean) / len(clean)) * 252.0
        return max(0.0, min(0.10, ann))
    d0, d1 = dates[date_idx - 1 - w], dates[date_idx - 1]
    c0, c1 = bars[cash_sym][d0]["c"], bars[cash_sym][d1]["c"]
    if c0 <= 0 or c1 <= 0:
        return 0.02
    return max(0.0, min(0.10, ((c1 / c0) ** (252.0 / w)) - 1.0))


def _map_effective_to_cash_etf(
    eff_targets: Dict[str, float],
    etf_2x_map: Dict[str, str],
    etf_3x_map: Dict[str, str],
    allow_3x: bool,
) -> Dict[str, float]:
    """Minimum-decay 1x/2x/3x cash blending (sum(cash weights) <= 0.995, zero margin borrowing)."""
    clean = {s: max(0.0, float(v)) for s, v in eff_targets.items() if float(v) > 1e-4}
    g_tot = sum(clean.values())
    if g_tot <= 1e-6:
        return {}
    if g_tot <= 1.0:
        return {s: round(v, 5) for s, v in clean.items()}

    shares = {s: v / g_tot for s, v in clean.items()}
    cash_w: Dict[str, float] = {}
    if g_tot <= 2.0 or not allow_3x:
        gc = min(2.0, g_tot)
        a2, a1 = gc - 1.0, 2.0 - gc
        for s, p in shares.items():
            if a1 * p > 1e-4:
                cash_w[s] = cash_w.get(s, 0.0) + a1 * p
            if a2 * p > 1e-4:
                s2 = etf_2x_map[s]
                cash_w[s2] = cash_w.get(s2, 0.0) + a2 * p
        return {s: round(v, 5) for s, v in cash_w.items() if v > 1e-4}

    gc = min(3.0, g_tot)
    a3, a2 = gc - 2.0, 3.0 - gc
    for s, p in shares.items():
        if etf_3x_map[s] == etf_2x_map[s]:
            s2 = etf_2x_map[s]
            cash_w[s2] = cash_w.get(s2, 0.0) + p
        else:
            if a2 * p > 1e-4:
                s2 = etf_2x_map[s]
                cash_w[s2] = cash_w.get(s2, 0.0) + a2 * p
            if a3 * p > 1e-4:
                s3 = etf_3x_map[s]
                cash_w[s3] = cash_w.get(s3, 0.0) + a3 * p

    tot_c = sum(cash_w.values())
    if tot_c > 0.995:
        sc = 0.995 / tot_c
        cash_w = {s: v * sc for s, v in cash_w.items()}
    return {s: round(v, 5) for s, v in cash_w.items() if v > 1e-4}


def _effective_leverage_of(w_map: Dict[str, float], cfg: Dict[str, Any]) -> float:
    cash_sym = cfg.get("cash_sweep_symbol")
    set_2x = set((cfg.get("etf_2x_map") or {}).values())
    set_3x = set((cfg.get("etf_3x_map") or {}).values()) - set_2x
    lev = 0.0
    for s, w in w_map.items():
        if s == cash_sym:
            continue
        if s in set_3x:
            lev += 3.0 * abs(w)
        elif s in set_2x:
            lev += 2.0 * abs(w)
        else:
            lev += abs(w)
    return lev


def compute_ibkr_margin_interest_usd(
    borrowed_usd: float,
    benchmark_ann: float,
    calendar_days: int,
    tier1_limit_usd: float = 100_000.0,
    tier1_spread_ann: float = 0.0150,
    tier2_spread_ann: float = 0.0100,
    day_count_basis: float = 360.0,
) -> float:
    """Official IBKR Pro USD blended tiered margin accrual (actual/360 calendar days; interactivebrokers.com)."""
    if borrowed_usd <= 0.0 or calendar_days <= 0:
        return 0.0
    rf = max(0.0, float(benchmark_ann))
    t1 = min(borrowed_usd, tier1_limit_usd)
    t2 = max(0.0, borrowed_usd - tier1_limit_usd)
    return (t1 * (rf + tier1_spread_ann) + t2 * (rf + tier2_spread_ann)) * (calendar_days / day_count_basis)


def _init_sleeve_state(sleeve_cfg: Dict[str, Any], cap: float) -> Dict[str, Any]:
    return {
        "id": sleeve_cfg["id"],
        "label": sleeve_cfg["label"],
        "tier": sleeve_cfg["tier"],
        "track": sleeve_cfg["track"],
        "target_vol": float(sleeve_cfg["target_vol"]),
        "max_leverage": float(sleeve_cfg["max_leverage"]),
        "equity_usd": cap,
        "peak_equity_usd": cap,
        "max_drawdown_pct": 0.0,
        "current_drawdown_pct": 0.0,
        "risk_state": "NORMAL",
        "dd_scale": 1.0,
        "last_rebalance_day_idx": None,
        "current_weights": {},
        "effective_leverage": 0.0,
        "cumulative_cost_usd": 0.0,
        "cumulative_margin_interest_usd": 0.0,
        "cumulative_turnover": 0.0,
        "min_margin_equity_ratio": 1.0,
        "worst_intraday_eq_ratio": 1.0,
        "forced_liquidations": 0,
        "regt_rebalance_breaches": 0,
        "max_rebalance_gross_leverage": 0.0,
        "max_observed_close_gross_leverage": 0.0,
        "insolvent": False,
        "margin_deficit_usd": 0.0,
        "backtest_reference_16_5y": None,
        "equity_history": [],
        "trade_log": [],
    }


def sync_leveraged_state_metadata(
    state: Dict[str, Any],
    cfg: Dict[str, Any],
    backtest_refs: Optional[Dict[str, Dict[str, Any]]] = None,
    refresh_hashes: bool = False,
    root: Path = HEDGE_FUND_ROOT,
) -> Dict[str, Any]:
    """Sync config display/parameter metadata into an existing state without altering historical ledger rows."""
    prev_version = str(state.get("version") or "")
    new_version = str(cfg.get("version") or prev_version)
    state["fund_name"] = cfg.get("fund_name", state.get("fund_name", "Track #2 Leveraged Suite"))
    state["version"] = new_version
    if prev_version and new_version and prev_version != new_version:
        hist = list(state.get("version_history") or [])
        if not hist or hist[-1].get("to_version") != new_version:
            hist.append(
                {
                    "from_version": prev_version,
                    "to_version": new_version,
                    "boundary_date": state.get("last_processed_date"),
                    "boundary_day": int(state.get("trading_days_completed", 0)),
                }
            )
        state["version_history"] = hist

    sleeves = state.setdefault("sleeves", {})
    cap = float(state.get("inception_capital_usd", cfg.get("inception_capital_usd", 100_000.0)))
    for scfg in cfg.get("sleeves") or []:
        sid = scfg["id"]
        if sid not in sleeves:
            sleeves[sid] = _init_sleeve_state(scfg, cap)
        sl = sleeves[sid]
        sl["label"] = scfg["label"]
        sl["tier"] = scfg["tier"]
        sl["track"] = scfg["track"]
        sl["target_vol"] = float(scfg["target_vol"])
        sl["max_leverage"] = float(scfg["max_leverage"])
        sl.setdefault("worst_intraday_eq_ratio", 1.0)
        sl.setdefault("forced_liquidations", 0)
        sl.setdefault("regt_rebalance_breaches", 0)
        sl.setdefault("max_rebalance_gross_leverage", 0.0)
        sl.setdefault("max_observed_close_gross_leverage", 0.0)
        sl.setdefault("insolvent", False)
        sl.setdefault("margin_deficit_usd", 0.0)
        if backtest_refs and sid in backtest_refs:
            sl["backtest_reference_16_5y"] = backtest_refs[sid]

    if refresh_hashes:
        state["strategy_hashes"] = compute_leveraged_hashes(root)
        state["strategy_integrity_verified"] = True
    return state


def init_empty_leveraged_state(cfg: Dict[str, Any], root: Path = HEDGE_FUND_ROOT) -> Dict[str, Any]:
    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    return {
        "schema_version": 1,
        "fund_name": cfg.get("fund_name", "Track #2 Leveraged Suite"),
        "version": cfg.get("version", "1.0.0-leveraged-6sleeve"),
        "mode": "VIRTUAL_PAPER_ONLY",
        "inception_capital_usd": cap,
        "inception_date": None,
        "last_processed_date": None,
        "last_updated_utc": None,
        "trading_days_completed": 0,
        "last_regime": "MID_NEUTRAL",
        "spy_equity_usd": cap,
        "spy_peak_equity_usd": cap,
        "spy_max_drawdown_pct": 0.0,
        "spy_history": [],
        "strategy_hashes": compute_leveraged_hashes(root),
        "strategy_integrity_verified": True,
        "sleeves": {s["id"]: _init_sleeve_state(s, cap) for s in cfg["sleeves"]},
    }


def verify_leveraged_integrity(state: Dict[str, Any], root: Path = HEDGE_FUND_ROOT) -> Tuple[bool, Dict[str, str]]:
    current = compute_leveraged_hashes(root)
    recorded = state.get("strategy_hashes") or {}
    if not recorded:
        return True, current
    return all(recorded.get(k) == v for k, v in current.items()), current


def read_latest_leveraged_lock_tag(repo_root: Path) -> Tuple[Optional[str], Optional[Dict[str, str]]]:
    try:
        proc = subprocess.run(
            ["git", "tag", "-l", "fund-lev-lock-*", "--sort=-v:refname"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        tags = [t.strip() for t in (proc.stdout or "").splitlines() if t.strip()]
        if not tags:
            return None, None
        latest = tags[0]
        body_proc = subprocess.run(
            ["git", "for-each-ref", "--format=%(contents)", f"refs/tags/{latest}"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        m = re.search(r"(\{.*\})", (body_proc.stdout or "").strip(), re.S)
        return (latest, json.loads(m.group(1))) if m else (latest, None)
    except Exception:
        return None, None


def reconcile_leveraged_ledger(state: Dict[str, Any]) -> Tuple[bool, str]:
    """Verify monotonic unique dates, no silent gaps, and compounded NAV match across all 6 sleeves."""
    sleeves = state.get("sleeves") or {}
    expected_days = int(state.get("trading_days_completed", 0))
    cap = float(state.get("inception_capital_usd", 100_000.0))
    if expected_days == 0:
        return True, "empty ledger (pre-inception)"
    max_drift = 0.0
    for sid, sl in sleeves.items():
        hist = sl.get("equity_history") or []
        if len(hist) != expected_days:
            return False, f"Sleeve '{sid}' history len={len(hist)} != trading_days_completed={expected_days}"
        comp = cap
        prev_d: Optional[dt.date] = None
        for row in hist:
            d_obj = dt.date.fromisoformat(row["date"])
            if prev_d is not None:
                gap = (d_obj - prev_d).days
                if gap <= 0:
                    return False, f"Sleeve '{sid}' non-monotonic date {row['date']} after {prev_d}"
                if gap > 10:
                    return False, f"Sleeve '{sid}' suspicious {gap}-day calendar gap ({prev_d} -> {d_obj})"
            prev_d = d_obj
            comp *= 1.0 + (float(row["daily_ret_pct"]) / 100.0)
        stored = float(sl.get("equity_usd", cap))
        if sl.get("insolvent") and stored == 0.0:
            if comp > 1e-3:
                return False, f"Sleeve '{sid}' marked insolvent ($0.00) but compounded NAV is ${comp:,.2f}"
            drift = 0.0
        else:
            drift = abs((comp / stored) - 1.0) * 100.0 if stored > 0 else 100.0
        max_drift = max(max_drift, drift)
        if drift > 0.25:
            return False, f"Sleeve '{sid}' compounded NAV ${comp:,.2f} diverges from stored ${stored:,.2f} ({drift:.3f}%)"
    return True, f"{len(sleeves)} sleeves x {expected_days} sessions verified (max NAV drift {max_drift:.4f}%)"


def _step_one_day_suite(
    state: Dict[str, Any],
    cfg: Dict[str, Any],
    bars: BarsBySymbol,
    dates: List[str],
    date_idx: int,
    pod_etf: ETFVolParityPod,
    pod_rp3: RiskParity3Pod,
    record_trades: bool = True,
    ack_price_anomaly: Optional[List[str]] = None,
    ack_reason: str = "operator_verified",
    ack_run_id: Optional[str] = None,
) -> Dict[str, Any]:
    d = dates[date_idx]
    d_prev = dates[date_idx - 1]
    exercised_acks = validate_leveraged_daily_moves(bars, d_prev, d, cfg, ack_price_anomaly=ack_price_anomaly)
    if exercised_acks:
        run_id = ack_run_id or os.environ.get("GITHUB_RUN_ID") or "local"
        acks_log = state.setdefault("operator_acks", [])
        existing_keys = {(a.get("date"), a.get("symbol"), a.get("guard")) for a in acks_log}
        for item in exercised_acks:
            key = (item["date"], item["symbol"], item["guard"])
            if key not in existing_keys:
                acks_log.append(
                    {
                        "date": item["date"],
                        "symbol": item["symbol"],
                        "guard": item["guard"],
                        "detail": item["detail"],
                        "reason": ack_reason,
                        "run_id": str(run_id),
                    }
                )
                existing_keys.add(key)

    universe = list(cfg["universe"])
    cash_sym = str(cfg.get("cash_sweep_symbol", "BIL"))
    benchmark = str(cfg.get("benchmark", "SPY"))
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
    cal_days = max(1, (dt.date.fromisoformat(d) - dt.date.fromisoformat(d_prev)).days)
    reb_every = int(cfg.get("rebalance_every_n_days", 5))
    lookback = int(cfg.get("history_closes_for_signals", 252))
    cash_band = float(cfg.get("cash_sweep_band", 0.03))
    cash_min = float(cfg.get("cash_sweep_min_weight", 0.02))

    day_idx = int(state["trading_days_completed"])
    is_inception = day_idx == 0

    # Shared strictly D-1 Core 60/40 signals
    closes_prior = prior_closes_before(bars, dates, date_idx, universe, lookback=lookback)
    w_etf, regime = pod_etf.compute_targets(closes_prior)
    w_rp3 = pod_rp3.compute_targets(closes_prior)
    w_core_raw: Dict[str, float] = {}
    for s, v in w_etf.items():
        w_core_raw[s] = w_core_raw.get(s, 0.0) + 0.60 * v
    for s, v in w_rp3.items():
        w_core_raw[s] = w_core_raw.get(s, 0.0) + 0.40 * v
    w_core = {s: min(0.35, v) for s, v in w_core_raw.items() if v > 1e-4}
    core_gross = sum(w_core.values())
    if core_gross > 1.0:
        w_core = {s: v / core_gross for s, v in w_core.items()}
        core_gross = 1.0

    # Shared D-1 portfolio vol & T-Bill rate
    vol20 = _realized_portfolio_vol_d1(bars, dates, date_idx, w_core, 20)
    vol60 = _realized_portfolio_vol_d1(bars, dates, date_idx, w_core, 60)
    vols = [v for v in (vol20, vol60) if v is not None and v > 0.015]
    port_vol = max(vols) if vols else 0.08
    rf_ann = _estimate_tbill_annual_d1(bars, dates, date_idx, cash_sym)

    prev_regime = str(state.get("last_regime") or "MID_NEUTRAL")
    regime_flip = (not is_inception) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))

    # SPY benchmark step
    spy_prev = float(state["spy_equity_usd"])
    spy_r = (
        (bars[benchmark][d]["c"] / bars[benchmark][d]["o"]) - 1.0
        if is_inception
        else (bars[benchmark][d]["c"] / bars[benchmark][d_prev]["c"]) - 1.0
    )
    spy_close = spy_prev * (1.0 + spy_r)
    state["spy_equity_usd"] = round(spy_close, 2)
    if spy_close > float(state["spy_peak_equity_usd"]):
        state["spy_peak_equity_usd"] = round(spy_close, 2)
    spy_dd = ((spy_close / float(state["spy_peak_equity_usd"])) - 1.0) * 100.0
    if spy_dd < float(state["spy_max_drawdown_pct"]):
        state["spy_max_drawdown_pct"] = round(spy_dd, 2)
    state["spy_history"].append({"date": d, "equity_usd": round(spy_close, 2), "daily_ret_pct": round(spy_r * 100.0, 3)})

    # Step each of the 6 leveraged sleeves independently
    total_trades_today = 0
    for scfg in cfg["sleeves"]:
        sid = scfg["id"]
        sl = state["sleeves"][sid]
        eq_prev = float(sl["equity_usd"])
        if sl.get("insolvent") or eq_prev <= 0.0:
            sl["insolvent"] = True
            sl["equity_usd"] = 0.0
            sl["current_drawdown_pct"] = -100.0
            sl["max_drawdown_pct"] = -100.0
            sl["risk_state"] = "INSOLVENT"
            sl["dd_scale"] = 0.0
            sl["current_weights"] = {}
            sl["effective_leverage"] = 0.0
            sl["equity_history"].append(
                {
                    "date": d,
                    "equity_usd": 0.0,
                    "daily_ret_pct": 0.0,
                    "dd_pct": -100.0,
                    "eff_lev": 0.0,
                    "risk_state": "INSOLVENT",
                    "rebalanced": False,
                }
            )
            continue
        held_w = {k: float(v) for k, v in (sl.get("current_weights") or {}).items() if abs(float(v)) > 1e-6}

        # 1. Overnight gap Close[d_prev] -> Open[d]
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
            # Overnight gap wiped out equity before open -> immediate 100% forced liquidation & insolvency
            mv_open = eq_prev * sum(abs(v) for v in drifted.values())
            open_liq_cost = mv_open * liq_slip
            deficit_usd = max(0.0, -eq_open + open_liq_cost)
            sl["insolvent"] = True
            sl["forced_liquidations"] = int(sl.get("forced_liquidations", 0)) + 1
            sl["worst_intraday_eq_ratio"] = round(min(float(sl.get("worst_intraday_eq_ratio", 1.0)), -1.0), 3)
            sl["margin_deficit_usd"] = round(float(sl.get("margin_deficit_usd", 0.0)) + deficit_usd, 2)
            sl["cumulative_cost_usd"] = round(float(sl["cumulative_cost_usd"]) + open_liq_cost, 2)
            sl["cumulative_turnover"] = round(float(sl["cumulative_turnover"]) + sum(abs(v) for v in held_w.values()), 4)
            sl["equity_usd"] = 0.0
            sl["current_drawdown_pct"] = -100.0
            sl["max_drawdown_pct"] = -100.0
            sl["risk_state"] = "INSOLVENT"
            sl["dd_scale"] = 0.0
            sl["current_weights"] = {}
            sl["effective_leverage"] = 0.0
            if record_trades:
                for sym, w in held_w.items():
                    sl["trade_log"].append(
                        {
                            "date": d,
                            "symbol": sym,
                            "action": "EXIT",
                            "prev_w_pct": round(w * 100.0, 2),
                            "new_w_pct": 0.0,
                            "delta_w_pct": round(-w * 100.0, 2),
                            "notional_usd": round(abs(drifted.get(sym, w)) * eq_prev, 2),
                            "cost_usd": round(abs(drifted.get(sym, w)) * eq_prev * liq_slip, 2),
                            "reason": "FORCED_LIQUIDATION_INSOLVENT",
                        }
                    )
            sl["equity_history"].append(
                {
                    "date": d,
                    "equity_usd": 0.0,
                    "daily_ret_pct": -100.0,
                    "dd_pct": -100.0,
                    "eff_lev": 0.0,
                    "risk_state": "INSOLVENT",
                    "rebalanced": False,
                }
            )
            continue
        cur_w_open = {s: v / (1.0 + gap_r) for s, v in drifted.items() if abs(v) > 1e-6}

        peak_open = max(float(sl["peak_equity_usd"]), eq_open)
        open_dd = (eq_open / peak_open) - 1.0 if peak_open > 0 else 0.0
        if open_dd <= float(scfg["dd_hard"]):
            dd_scale, open_risk_state = float(scfg["dd_hard_scale"]), "HARD_THROTTLE"
        elif open_dd <= float(scfg["dd_warn"]):
            dd_scale, open_risk_state = float(scfg["dd_warn_scale"]), "WARN_THROTTLE"
        else:
            dd_scale, open_risk_state = 1.0, "NORMAL"

        prev_rstate = str(sl.get("risk_state") or "NORMAL")
        risk_esc = (not is_inception) and (open_risk_state != prev_rstate)
        last_reb = sl.get("last_rebalance_day_idx")
        cadence = is_inception or (last_reb is None) or ((day_idx - int(last_reb)) >= reb_every)
        rebalance_due = cadence or regime_flip or risk_esc
        reason = "INCEPTION" if is_inception else ("REGIME_FLIP" if regime_flip else ("RISK_THROTTLE" if risk_esc else "WEEKLY_CADENCE"))

        day_cost_usd = 0.0
        traded_to = 0.0
        if rebalance_due:
            max_lev = float(scfg["max_leverage"])
            if scfg["track"] == "ibkr_margin":
                max_lev = min(max_lev, regt_cap)
            t_vol = float(scfg["target_vol"])
            vol_mult = min(max_lev / max(core_gross, 0.25), max(0.35, t_vol / port_vol))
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
            all_risky = sorted((set(cur_w_open.keys()) | set(desired_w.keys())) - {cash_sym})
            for sym in all_risky:
                cur = cur_w_open.get(sym, 0.0)
                tgt = desired_w.get(sym, 0.0)
                full_exit = abs(cur) > 1e-4 and abs(tgt) <= 1e-4
                fresh_entry = abs(cur) <= 1e-4 and abs(tgt) >= max(0.015, band * 0.5)
                eff = tgt if (full_exit or fresh_entry or abs(tgt - cur) > band or is_inception) else cur
                if abs(eff) > 1e-4:
                    new_w[sym] = round(eff, 5)

            risky_sum = sum(abs(v) for v in new_w.values())
            if scfg["track"] == "cash_etf" and risky_sum > 0.995:
                sc = 0.995 / risky_sum
                new_w = {s: round(v * sc, 5) for s, v in new_w.items()}
                risky_sum = sum(abs(v) for v in new_w.values())
            elif scfg["track"] == "ibkr_margin" and risky_sum > max_lev:
                sc = max_lev / risky_sum
                new_w = {s: round(v * sc, 5) for s, v in new_w.items()}
                risky_sum = sum(abs(v) for v in new_w.values())
            if scfg["track"] == "ibkr_margin":
                sl["max_rebalance_gross_leverage"] = round(
                    max(float(sl.get("max_rebalance_gross_leverage", 0.0)), risky_sum), 4
                )
                if risky_sum > regt_cap + 1e-4:
                    sl["regt_rebalance_breaches"] = int(sl.get("regt_rebalance_breaches", 0)) + 1

            target_idle = max(0.0, 0.99 - risky_sum)
            cur_cash = cur_w_open.get(cash_sym, 0.0)
            sweep_chg = abs(target_idle - cur_cash) > cash_band or (cur_cash < 1e-4 and target_idle >= cash_min) or target_idle < cash_min
            eff_cash = target_idle if sweep_chg else min(cur_cash, max(0.0, 0.995 - risky_sum))
            if eff_cash >= cash_min:
                new_w[cash_sym] = round(eff_cash, 5)

            sl["last_rebalance_day_idx"] = day_idx
            for sym in sorted(set(cur_w_open.keys()) | set(new_w.keys())):
                prev_w = cur_w_open.get(sym, 0.0)
                tgt_w = new_w.get(sym, 0.0)
                dw = tgt_w - prev_w
                if abs(dw) <= 1e-4:
                    continue
                traded_to += abs(dw)
                notional = abs(dw) * eq_open
                c_usd = notional * cost_rate
                day_cost_usd += c_usd
                total_trades_today += 1
                if record_trades:
                    act = "BUY" if (abs(prev_w) < 1e-4 and tgt_w > 0) else ("EXIT" if (abs(tgt_w) < 1e-4 and prev_w > 0) else ("ADD" if dw > 0 else "TRIM"))
                    sl["trade_log"].append(
                        {
                            "date": d,
                            "symbol": sym,
                            "action": act,
                            "prev_w_pct": round(prev_w * 100.0, 2),
                            "new_w_pct": round(tgt_w * 100.0, 2),
                            "delta_w_pct": round(dw * 100.0, 2),
                            "notional_usd": round(notional, 2),
                            "cost_usd": round(c_usd, 2),
                            "reason": "TBILL_SWEEP" if sym == cash_sym else reason,
                        }
                    )
        else:
            new_w = dict(cur_w_open)

        # 2. Intraday-Low Maintenance Margin (FINRA 25%) check + dynamic recovery liquidation + Open[d] -> Close[d] return
        gross_inv = sum(abs(v) for v in new_w.values())
        borrowed_frac = max(0.0, gross_inv - 1.0)
        liquidated_today = False
        dyn_liq_cut = 0.0
        if scfg["track"] == "ibkr_margin" and borrowed_frac > 1e-5:
            low_mv_factor = 0.0
            for sym, w in new_w.items():
                o1, l1, c1 = float(bars[sym][d]["o"]), float(bars[sym][d]["l"]), float(bars[sym][d]["c"])
                eff_l1 = min(l1, o1, c1)
                if o1 > 0 and eff_l1 > 0:
                    low_mv_factor += w * (eff_l1 / o1)
            low_eq_factor = low_mv_factor - borrowed_frac
            low_eq_ratio = (low_eq_factor / low_mv_factor) if low_mv_factor > 1e-9 else -1.0
            sl["worst_intraday_eq_ratio"] = round(
                min(float(sl.get("worst_intraday_eq_ratio", 1.0)), low_eq_ratio), 3
            )
            if low_eq_ratio < maint_floor:
                liquidated_today = True
                sl["forced_liquidations"] = int(sl.get("forced_liquidations", 0)) + 1
                if low_eq_ratio <= liq_slip or (low_eq_factor - low_mv_factor * liq_slip) <= 0.0:
                    dyn_liq_cut = 1.0
                else:
                    dyn_liq_cut = min(
                        1.0,
                        max(0.0, (liq_target - low_eq_ratio) / max(1e-6, liq_target - liq_slip)),
                    )

        intra_r = 0.0
        end_raw: Dict[str, float] = {}
        for sym, w in new_w.items():
            o1, l1, c1 = float(bars[sym][d]["o"]), float(bars[sym][d]["l"]), float(bars[sym][d]["c"])
            if o1 > 0 and c1 > 0:
                ri_close = (c1 / o1) - 1.0
                if liquidated_today and l1 > 0:
                    eff_l1 = min(l1, o1, c1)
                    ri_low = (eff_l1 / o1) - 1.0
                    liq_w = w * dyn_liq_cut
                    keep_w = w * (1.0 - dyn_liq_cut)
                    distress_cost_r = liq_w * (eff_l1 / o1) * liq_slip
                    intra_r += liq_w * ri_low + keep_w * ri_close
                    day_cost_usd += eq_open * distress_cost_r
                    traded_to += abs(liq_w)
                    if keep_w > 1e-6:
                        end_raw[sym] = keep_w * (1.0 + ri_close)
                    if record_trades:
                        is_full = dyn_liq_cut >= 0.9999
                        sl["trade_log"].append(
                            {
                                "date": d,
                                "symbol": sym,
                                "action": "EXIT" if is_full else "TRIM",
                                "prev_w_pct": round(w * 100.0, 2),
                                "new_w_pct": round(keep_w * 100.0, 2),
                                "delta_w_pct": round(-liq_w * 100.0, 2),
                                "notional_usd": round(abs(liq_w) * eq_open * (eff_l1 / o1), 2),
                                "cost_usd": round(eq_open * distress_cost_r, 2),
                                "reason": "FORCED_LIQUIDATION_INSOLVENT" if is_full else "FORCED_LIQUIDATION_25PCT",
                            }
                        )
                else:
                    intra_r += w * ri_close
                    end_raw[sym] = w * (1.0 + ri_close)
            else:
                end_raw[sym] = w

        # 3. Official IBKR Pro blended tiered actual/360 calendar-day margin interest whenever gross > 1.0x
        margin_usd = 0.0
        if scfg["track"] == "ibkr_margin" and borrowed_frac > 1e-5:
            borrowed_usd = borrowed_frac * eq_open
            margin_usd = compute_ibkr_margin_interest_usd(
                borrowed_usd=borrowed_usd,
                benchmark_ann=rf_ann,
                calendar_days=cal_days,
                tier1_limit_usd=t1_limit,
                tier1_spread_ann=t1_spread,
                tier2_spread_ann=t2_spread,
                day_count_basis=day_basis,
            )

        eq_close_raw = eq_open * (1.0 + intra_r) - day_cost_usd - margin_usd
        if eq_close_raw <= 0.0:
            deficit_usd = max(0.0, -eq_close_raw)
            sl["insolvent"] = True
            sl["margin_deficit_usd"] = round(float(sl.get("margin_deficit_usd", 0.0)) + deficit_usd, 2)
            eq_close = 0.0
            day_ret = -1.0
            dd_pct = -100.0
            sl["max_drawdown_pct"] = -100.0
            open_risk_state = "INSOLVENT"
            dd_scale = 0.0
            end_w: Dict[str, float] = {}
            eff_lev = 0.0
        else:
            eq_close = eq_close_raw
            day_ret = (eq_close / eq_prev) - 1.0
            if eq_close > float(sl["peak_equity_usd"]):
                sl["peak_equity_usd"] = round(eq_close, 2)
            dd_pct = ((eq_close / float(sl["peak_equity_usd"])) - 1.0) * 100.0
            if dd_pct < float(sl["max_drawdown_pct"]):
                sl["max_drawdown_pct"] = round(dd_pct, 2)

            end_w = {s: round((eq_open * v) / eq_close, 5) for s, v in end_raw.items() if abs(v) > 1e-6}
            end_gross = sum(abs(v) for v in end_w.values())
            sl["max_observed_close_gross_leverage"] = round(
                max(float(sl.get("max_observed_close_gross_leverage", 0.0)), end_gross), 4
            )
            if scfg["track"] == "ibkr_margin" and end_gross > 1.0:
                sl["min_margin_equity_ratio"] = round(min(float(sl["min_margin_equity_ratio"]), 1.0 / end_gross), 3)
            eff_lev = round(_effective_leverage_of(end_w, cfg), 2)
        sl["equity_usd"] = round(eq_close, 2)
        sl["current_drawdown_pct"] = round(dd_pct, 2)
        sl["risk_state"] = open_risk_state
        sl["dd_scale"] = dd_scale
        sl["current_weights"] = end_w
        sl["effective_leverage"] = eff_lev
        sl["cumulative_cost_usd"] = round(float(sl["cumulative_cost_usd"]) + day_cost_usd, 2)
        sl["cumulative_margin_interest_usd"] = round(float(sl["cumulative_margin_interest_usd"]) + margin_usd, 2)
        sl["cumulative_turnover"] = round(float(sl["cumulative_turnover"]) + traded_to, 4)
        sl["equity_history"].append(
            {
                "date": d,
                "equity_usd": round(eq_close, 2),
                "daily_ret_pct": round(day_ret * 100.0, 3),
                "dd_pct": round(dd_pct, 2),
                "eff_lev": eff_lev,
                "risk_state": open_risk_state,
                "rebalanced": rebalance_due,
            }
        )
        if record_trades and len(sl["trade_log"]) > 300:
            sl["trade_log"] = sl["trade_log"][-300:]

    if is_inception:
        state["inception_date"] = d
    state["last_processed_date"] = d
    state["trading_days_completed"] = day_idx + 1
    state["last_regime"] = regime
    state["last_updated_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"date": d, "regime": regime, "total_trades": total_trades_today}


def step_leveraged_fund(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    state: Optional[Dict[str, Any]] = None,
    max_catchup_days: Optional[int] = None,
    allow_catchup: bool = False,
    ack_price_anomaly: Optional[List[str]] = None,
    ack_reason: str = "operator_verified",
    ack_run_id: Optional[str] = None,
    root: Path = HEDGE_FUND_ROOT,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Idempotently advance all 6 leveraged virtual sleeves to the latest completed US trading day."""
    syms = required_leveraged_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    if len(dates) < 65:
        raise ValueError(f"Need >=65 common trading days across {syms}; got {len(dates)}")

    # Validate scoped ack syntax fail-closed even when no pending dates exist
    parse_scoped_price_acks(ack_price_anomaly)

    st = state if state is not None else init_empty_leveraged_state(cfg, root=root)
    sync_leveraged_state_metadata(st, cfg, refresh_hashes=False, root=root)
    ok_lock, hashes = verify_leveraged_integrity(st, root=root)
    st["strategy_integrity_verified"] = ok_lock
    if not st.get("strategy_hashes"):
        st["strategy_hashes"] = hashes

    last_done = st.get("last_processed_date")
    if last_done is None:
        target_indices = [len(dates) - 1]
    else:
        target_indices = [i for i, d in enumerate(dates) if d > last_done]
        limit = int(
            max_catchup_days
            if max_catchup_days is not None
            else (cfg.get("guards") or {}).get("max_catchup_days_without_override", 30)
        )
        if len(target_indices) > limit and not allow_catchup:
            raise RuntimeError(
                f"CATCHUP_HALT: {len(target_indices)} missed trading days since {last_done} "
                f"(limit={limit}). Refusing to silently skip dates. Re-run with --allow-catchup to replay all."
            )

    if not target_indices:
        return st, []

    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    summaries: List[Dict[str, Any]] = []
    for idx in target_indices:
        summaries.append(
            _step_one_day_suite(
                st,
                cfg,
                bars,
                dates,
                idx,
                pod_etf,
                pod_rp3,
                record_trades=True,
                ack_price_anomaly=ack_price_anomaly,
                ack_reason=ack_reason,
                ack_run_id=ack_run_id,
            )
        )
    return st, summaries


def run_leveraged_suite_backtest(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    start_date: str = "2010-06-01",
    ack_price_anomaly: Optional[List[str]] = None,
) -> Dict[str, Dict[str, Any]]:
    """Run exact production leveraged engine over 100% real historical ETF bars for all 6 sleeves."""
    syms = required_leveraged_symbols(cfg)
    dates = common_trading_dates(bars, syms)
    start_idx = max(65, next((i for i, d in enumerate(dates) if d >= start_date), len(dates)))
    if start_idx >= len(dates) - 2:
        raise ValueError(f"Insufficient common dates from {start_date}")

    parse_scoped_price_acks(ack_price_anomaly)
    st = init_empty_leveraged_state(cfg)
    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    for idx in range(start_idx, len(dates)):
        _step_one_day_suite(
            st, cfg, bars, dates, idx, pod_etf, pod_rp3, record_trades=False, ack_price_anomaly=ack_price_anomaly
        )

    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    n_days = int(st["trading_days_completed"])
    years = n_days / 252.0
    out: Dict[str, Dict[str, Any]] = {}
    for sid, sl in st["sleeves"].items():
        hist = sl["equity_history"]
        rets = [row["daily_ret_pct"] / 100.0 for row in hist]
        eq = float(sl["equity_usd"])
        cagr = ((eq / cap) ** (1.0 / years) - 1.0) * 100.0 if (years > 0 and eq > 0) else -100.0
        std_r = statistics.stdev(rets) if len(rets) > 1 else 0.0
        sr = ((sum(rets) / len(rets)) / std_r) * math.sqrt(252.0) if std_r > 1e-12 else 0.0
        avg_lev = sum(row["eff_lev"] for row in hist) / len(hist)
        out[sid] = {
            "start_date": hist[0]["date"],
            "end_date": hist[-1]["date"],
            "trading_days": n_days,
            "years": round(years, 2),
            "end_equity_usd": round(eq, 2),
            "cagr_pct": round(cagr, 2),
            "ann_vol_pct": round(std_r * math.sqrt(252.0) * 100.0, 2),
            "sharpe": round(sr, 2),
            "mdd_pct": round(float(sl["max_drawdown_pct"]), 2),
            "avg_eff_leverage": round(avg_lev, 2),
            "avg_annual_turnover_x": round(float(sl["cumulative_turnover"]) / years, 2),
            "total_cost_usd": round(float(sl["cumulative_cost_usd"]), 2),
            "total_margin_interest_usd": round(float(sl["cumulative_margin_interest_usd"]), 2),
            "min_margin_equity_ratio": float(sl["min_margin_equity_ratio"]),
            "worst_intraday_eq_ratio": float(sl.get("worst_intraday_eq_ratio", 1.0)),
            "forced_liquidations": int(sl.get("forced_liquidations", 0)),
            "regt_rebalance_breaches": int(sl.get("regt_rebalance_breaches", 0)),
            "max_rebalance_gross_leverage": float(sl.get("max_rebalance_gross_leverage", 0.0)),
            "max_observed_close_gross_leverage": float(sl.get("max_observed_close_gross_leverage", 0.0)),
            "insolvent": bool(sl.get("insolvent", False)),
            "margin_deficit_usd": float(sl.get("margin_deficit_usd", 0.0)),
        }
    return out
