"""C-2 Trial #24: Pre-Registered Macro · Credit · Volatility Term-Structure Regime Study.

Strictly implements `hedge-fund/research/specs/c2_macro_credit_vol_prereg.md` (v2, SEALED on
origin/main @ 03ed9983 BEFORE this file was written).
- Pure Python stdlib (Windows Smart App Control safe).
- ZERO modifications to locked production files (`engine.py`, `config.json`, `leveraged_*`, Arena).
- Symmetric ex-dividend 15% US withholding + split-only-adjusted raw-price causal year-end
  Korean 22% CGT (primary FIFO per Income Tax Act Enforcement Decree Art. 162(5) + moving-avg check).
- Strictly mechanical pass/fail gate computation (G1-G7); zero hand-coded verdicts.
"""
from __future__ import annotations

import argparse
import copy
import csv
import datetime as dt
import hashlib
import io
import json
import math
import random
import statistics
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Deque, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "hedge-fund" / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from hedge_fund.data import _to_et, BarsBySymbol  # noqa: E402
from hedge_fund.engine import (  # noqa: E402
    _step_one_day,
    init_empty_state,
    load_config,
    make_cio_from_config,
    prior_closes_before,
)
from hedge_fund.pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod  # noqa: E402

DEFAULT_SNAPSHOT_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\c2_trial24_snapshot"
)
DEFAULT_MANIFEST_PATH = REPO_ROOT / "hedge-fund" / "research" / "specs" / "c2_trial24_data_manifest.json"
DEFAULT_SPEC_PATH = REPO_ROOT / "hedge-fund" / "research" / "specs" / "c2_macro_credit_vol_prereg.md"

PRIMARY_START = "2010-03-22"
PRIMARY_END = "2026-12-04"
H1_END = "2018-07-31"
H2_START = "2018-08-01"
GFC_START = "2007-11-30"
LOOKAHEAD_CUTOFF = "2020-03-16"

CRISIS_WINDOWS: Dict[str, Tuple[str, str]] = {
    "2015_flash": ("2015-08-17", "2015-08-31"),
    "2018_volmageddon": ("2018-01-26", "2018-02-09"),
    "2018_q4": ("2018-10-01", "2018-12-24"),
    "2020_covid": ("2020-02-19", "2020-03-23"),
    "2022_bear": ("2022-01-03", "2022-12-30"),
    "2025_tariff": ("2025-02-19", "2025-04-08"),
}

ALL_ETFS = ["SPY", "QQQ", "XLK", "TLT", "GLD", "HYG", "LQD", "IEF", "SHY", "TIP", "BIL"]
CORE_UNIVERSE = ["SPY", "QQQ", "XLK", "TLT", "GLD"]
NONTECH_UNIVERSE = ["SPY", "TLT", "GLD"]

# Pre-registered constants (zero optimization)
BOOTSTRAP_B = 2000
BOOTSTRAP_L_PRIMARY = 20
BOOTSTRAP_SEED = 20261214
N_PRIOR_AUDITED = 88
N_CUM_TOTAL = 96
MAX_STALE_TRADING_DAYS = 5
KRW_PER_USD_BASE = 1300.0
DEDUCTION_KRW = 2_500_000.0
CGT_RATE = 0.22
DIV_WITHHOLD_RATE = 0.15

CANDIDATE_IDS = [
    "A1_vol_credit_overlay_5d",
    "A2_duration_carry_shield_5d",
    "A3_combined_macro_overlay_21d",
    "B1_credit_carry_vol_gate_21d",
    "B2_rates_inflation_carry_21d",
    "B3_multi_fi_risk_parity_21d",
]
CONTROL_IDS = [
    "Ctrl1_Core_21d_esc",
    "Ctrl2_A2_TLT_to_BIL_5d",
]


# ---------------------------------------------------------------------------
# 1. Frozen Snapshot Verification & Loading
# ---------------------------------------------------------------------------


def verify_and_load_snapshot(
    snapshot_dir: Path = DEFAULT_SNAPSHOT_DIR,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
) -> Dict[str, Any]:
    """Fail-closed loader: verifies every frozen file's SHA-256 against the sealed manifest."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files_meta = manifest["files"]
    pairs: List[List[str]] = []
    for fname in sorted(files_meta):
        fpath = snapshot_dir / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing frozen snapshot file: {fpath}")
        actual = hashlib.sha256(fpath.read_bytes()).hexdigest()
        expected = files_meta[fname]["sha256"]
        if actual != expected:
            raise RuntimeError(f"SNAPSHOT_SHA_MISMATCH for {fname}: {actual} != {expected}")
        pairs.append([fname, actual])
    bundle_sha = hashlib.sha256(json.dumps(pairs, separators=(",", ":")).encode("utf-8")).hexdigest()
    if bundle_sha != manifest["bundle_sha256"]:
        raise RuntimeError(f"BUNDLE_SHA_MISMATCH: {bundle_sha} != {manifest['bundle_sha256']}")

    bars: BarsBySymbol = {}
    divs: Dict[str, Dict[str, float]] = {}

    def _parse_yahoo_json(path: Path) -> Tuple[Dict[str, Dict[str, float]], Dict[str, float]]:
        obj = json.loads(path.read_text(encoding="utf-8"))
        r0 = obj["chart"]["result"][0]
        ts_list = r0.get("timestamp") or []
        q = ((r0.get("indicators") or {}).get("quote") or [{}])[0]
        adj = (((r0.get("indicators") or {}).get("adjclose") or [{}])[0]).get("adjclose") or []
        raw_divs = ((r0.get("events") or {}).get("dividends") or {})
        out_bars: Dict[str, Dict[str, float]] = {}
        for i, ts in enumerate(ts_list):
            c = (q.get("close") or [None] * len(ts_list))[i]
            if c is None or c <= 0:
                continue
            a = adj[i] if i < len(adj) and adj[i] else c
            fac = float(a) / float(c)
            o = (q.get("open") or [None] * len(ts_list))[i] or c
            h = (q.get("high") or [None] * len(ts_list))[i] or max(o, c)
            lo = (q.get("low") or [None] * len(ts_list))[i] or min(o, c)
            d = _to_et(dt.datetime.fromtimestamp(int(ts), dt.timezone.utc)).strftime("%Y-%m-%d")
            out_bars[d] = {
                "o": float(o) * fac,
                "h": float(h) * fac,
                "l": float(lo) * fac,
                "c": float(a),
                "raw_o": float(o),
                "raw_h": float(h),
                "raw_l": float(lo),
                "raw_c": float(c),
            }
        out_divs: Dict[str, float] = {}
        for _, ev in raw_divs.items():
            d_ts = int(ev["date"])
            amt = float(ev["amount"])
            d_str = _to_et(dt.datetime.fromtimestamp(d_ts, dt.timezone.utc)).strftime("%Y-%m-%d")
            out_divs[d_str] = out_divs.get(d_str, 0.0) + amt
        return out_bars, out_divs

    for sym in ALL_ETFS:
        b, dv = _parse_yahoo_json(snapshot_dir / f"yahoo_{sym}.json")
        bars[sym] = b
        divs[sym] = dv

    yahoo_vix_bars, _ = _parse_yahoo_json(snapshot_dir / "yahoo_IDX_VIX.json")
    yahoo_vix3m_bars, _ = _parse_yahoo_json(snapshot_dir / "yahoo_IDX_VIX3M.json")
    yahoo_vix = {d: v["c"] for d, v in yahoo_vix_bars.items()}
    yahoo_vix3m = {d: v["c"] for d, v in yahoo_vix3m_bars.items()}

    def _parse_cboe_csv(path: Path) -> Dict[str, float]:
        out: Dict[str, float] = {}
        reader = csv.DictReader(io.StringIO(path.read_text(encoding="utf-8", errors="replace")))
        for row in reader:
            raw_d = (row.get("DATE") or "").strip()
            raw_c = (row.get("CLOSE") or "").strip()
            if not raw_d or not raw_c:
                continue
            try:
                mm, dd, yy = raw_d.split("/")
                iso = f"{int(yy):04d}-{int(mm):02d}-{int(dd):02d}"
                val = float(raw_c)
                if val > 0:
                    out[iso] = val
            except Exception:
                continue
        return out

    def _parse_fred_csv(path: Path) -> Dict[str, float]:
        out: Dict[str, float] = {}
        rows = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8", errors="replace"))))
        for row in rows[1:]:
            if len(row) < 2:
                continue
            d_str, val_s = row[0].strip(), row[1].strip()
            if not d_str or val_s in ("", "."):
                continue
            try:
                out[d_str] = float(val_s)
            except ValueError:
                continue
        return out

    cboe_vix = _parse_cboe_csv(snapshot_dir / "cboe_vix.csv")
    cboe_vix3m = _parse_cboe_csv(snapshot_dir / "cboe_vix3m.csv")
    fred_dff = _parse_fred_csv(snapshot_dir / "fred_DFF.csv")
    fred_t10y2y = _parse_fred_csv(snapshot_dir / "fred_T10Y2Y.csv")
    fred_vixcls = _parse_fred_csv(snapshot_dir / "fred_VIXCLS.csv")

    return {
        "manifest": manifest,
        "bars": bars,
        "divs": divs,
        "cboe_vix": cboe_vix,
        "cboe_vix3m": cboe_vix3m,
        "fred_dff": fred_dff,
        "fred_t10y2y": fred_t10y2y,
        "fred_vixcls": fred_vixcls,
        "yahoo_vix": yahoo_vix,
        "yahoo_vix3m": yahoo_vix3m,
    }


# ---------------------------------------------------------------------------
# 2. Causal Series Alignment & Exogenous Stress Signal Engine
# ---------------------------------------------------------------------------


def align_causal_series(
    nyse_dates: List[str],
    raw_series: Dict[str, float],
    lag_trading_days: int,
    eval_start_idx: int,
    max_stale_trading_days: int = MAX_STALE_TRADING_DAYS,
    series_name: str = "series",
) -> List[Optional[float]]:
    """Align external daily/7-day series to NYSE dates strictly causally.

    At NYSE index `i`, uses the latest observation whose calendar date is `<= nyse_dates[i - lag]`.
    Raises `RuntimeError('DATA_STALE_HALT')` if missing for `> max_stale_trading_days` consecutive
    NYSE trading days on or after `eval_start_idx`.
    """
    sorted_keys = sorted(raw_series.keys())
    n = len(nyse_dates)
    out: List[Optional[float]] = [None] * n
    ptr = -1
    last_fresh_idx: Optional[int] = None
    last_obs_key: Optional[str] = None

    for i in range(n):
        src_idx = i - lag_trading_days
        if src_idx < 0:
            continue
        cutoff_date = nyse_dates[src_idx]
        while (ptr + 1) < len(sorted_keys) and sorted_keys[ptr + 1] <= cutoff_date:
            ptr += 1
        if ptr < 0:
            if i >= eval_start_idx:
                raise RuntimeError(f"DATA_STALE_HALT: {series_name} unavailable on {nyse_dates[i]}")
            continue
        obs_key = sorted_keys[ptr]
        out[i] = raw_series[obs_key]
        if obs_key != last_obs_key:
            last_obs_key = obs_key
            last_fresh_idx = src_idx
        elif last_fresh_idx is not None and i >= eval_start_idx:
            # Count how many NYSE trading days elapsed since the observation date
            stale_td = src_idx - last_fresh_idx
            if stale_td > max_stale_trading_days:
                raise RuntimeError(
                    f"DATA_STALE_HALT: {series_name} stale for {stale_td} NYSE trading days on {nyse_dates[i]} "
                    f"(last obs {obs_key}, limit {max_stale_trading_days})"
                )
    return out


def build_causal_signals(
    nyse_dates: List[str],
    bars: BarsBySymbol,
    vix_src: Dict[str, float],
    vix3m_src: Optional[Dict[str, float]],
    dff_src: Dict[str, float],
    t10y2y_src: Dict[str, float],
    eval_start_idx: int,
    extra_lag_days: int = 0,
    vix_only_fallback: bool = False,
    force_zero_signals: bool = False,
) -> List[Dict[str, Any]]:
    """Build strictly causal exogenous stress flags for every NYSE date index."""
    n = len(nyse_dates)
    if force_zero_signals:
        return [
            {
                "vol_ratio": None,
                "vol_stress": 0,
                "credit_stress": 0,
                "hiking": 0,
                "curve_inv": 0,
                "rate_stress": 0,
                "macro_scale": 1.0,
            }
            for _ in range(n)
        ]

    cboe_lag = 1 + extra_lag_days
    fred_lag = 2 + extra_lag_days

    vix_aligned = align_causal_series(nyse_dates, vix_src, cboe_lag, eval_start_idx, series_name="VIX")
    vix3m_aligned = (
        align_causal_series(nyse_dates, vix3m_src, cboe_lag, eval_start_idx, series_name="VIX3M")
        if (vix3m_src is not None and not vix_only_fallback)
        else [None] * n
    )
    dff_aligned = align_causal_series(nyse_dates, dff_src, fred_lag, eval_start_idx, series_name="DFF")
    t10y2y_aligned = align_causal_series(nyse_dates, t10y2y_src, fred_lag, eval_start_idx, series_name="T10Y2Y")

    # Precompute daily HYG/IEF ratio aligned strictly at T-1 (or T-2 under extra_lag_days)
    hyg_ief_raw: Dict[str, float] = {}
    for d in nyse_dates:
        if d in bars["HYG"] and d in bars["IEF"] and bars["IEF"][d]["c"] > 0:
            hyg_ief_raw[d] = bars["HYG"][d]["c"] / bars["IEF"][d]["c"]
    cr_aligned = align_causal_series(nyse_dates, hyg_ief_raw, cboe_lag, eval_start_idx, series_name="HYG_IEF")

    # Compute rolling ratios strictly on aligned causal values (so index `i` uses ONLY <= i)
    raw_vr: List[Optional[float]] = [None] * n
    for i in range(n):
        if vix_only_fallback:
            raw_vr[i] = vix_aligned[i]
        elif vix_aligned[i] is not None and vix3m_aligned[i] is not None and vix3m_aligned[i] > 0:
            raw_vr[i] = vix_aligned[i] / vix3m_aligned[i]

    out: List[Dict[str, Any]] = []
    for i in range(n):
        # 1. Vol stress: 3-day SMA of VIX/VIX3M > 1.00 (or VIX > 25 in GFC-DIAGNOSTIC-ONLY fallback)
        vol_ratio: Optional[float] = None
        vol_stress = 0
        if i >= 2 and all(raw_vr[j] is not None for j in (i - 2, i - 1, i)):
            vol_ratio = (raw_vr[i - 2] + raw_vr[i - 1] + raw_vr[i]) / 3.0  # type: ignore[operator]
            if vix_only_fallback:
                vol_stress = 1 if vol_ratio > 25.0 else 0
            else:
                vol_stress = 1 if vol_ratio > 1.00 else 0

        # 2. Credit stress: HYG/IEF(t-1) < SMA_63(HYG/IEF) ending at t-1
        credit_stress = 0
        if i >= 62 and cr_aligned[i] is not None:
            win = [cr_aligned[j] for j in range(i - 62, i + 1) if cr_aligned[j] is not None]
            if len(win) == 63:
                sma63 = sum(win) / 63.0
                credit_stress = 1 if cr_aligned[i] < sma63 else 0

        # 3. Hiking: DFF(t-2) - DFF(t-128) >= 0.50 (126 trading days prior to t-2)
        hiking = 0
        if i >= 126 and dff_aligned[i] is not None and dff_aligned[i - 126] is not None:
            hiking = 1 if (dff_aligned[i] - dff_aligned[i - 126]) >= 0.50 else 0

        # 4. Curve inversion: T10Y2Y(t-2) < 0.00
        curve_inv = 0
        if t10y2y_aligned[i] is not None:
            curve_inv = 1 if t10y2y_aligned[i] < 0.0 else 0

        rate_stress = 1 if (hiking == 1 or curve_inv == 1) else 0
        n_vc = vol_stress + credit_stress
        macro_scale = 1.0 if n_vc == 0 else (0.75 if n_vc == 1 else 0.50)
        out.append(
            {
                "vol_ratio": vol_ratio,
                "vol_stress": vol_stress,
                "credit_stress": credit_stress,
                "hiking": hiking,
                "curve_inv": curve_inv,
                "rate_stress": rate_stress,
                "macro_scale": macro_scale,
            }
        )
    return out


# ---------------------------------------------------------------------------
# 3. Axis A Engine (Exact Core v1.2 Parity + Pre-Registered Overlay Rules)
# ---------------------------------------------------------------------------


def precompute_pod_targets(
    bars: BarsBySymbol,
    dates: List[str],
    start_idx: int,
    universe: List[str],
    lookback: int = 252,
) -> Dict[int, Tuple[Dict[str, Dict[str, float]], str]]:
    """Precompute strictly D-1 pod targets once per (bars, universe) for 8x faster identical replay."""
    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    cache: Dict[int, Tuple[Dict[str, Dict[str, float]], str]] = {}
    for idx in range(start_idx, len(dates)):
        closes_prior = prior_closes_before(bars, dates, idx, universe, lookback=lookback)
        w_etf, regime = pod_etf.compute_targets(closes_prior)
        w_rp3 = pod_rp3.compute_targets(closes_prior)
        cache[idx] = ({"pod_etf_vol_parity": w_etf, "pod_risk_parity_3": w_rp3}, regime)
    return cache


def run_axis_a_pretax(
    bars: BarsBySymbol,
    base_cfg: Dict[str, Any],
    dates: List[str],
    start_idx: int,
    signals: List[Dict[str, Any]],
    variant: str,
    cost_bps: float,
    nontech: bool = False,
    precomputed_pods: Optional[Dict[int, Tuple[Dict[str, Dict[str, float]], str]]] = None,
) -> Dict[str, Any]:
    """Run locked Core v1.2 baseline or Axis A variant (`A1`, `A2`, `A3`, `Ctrl1`, `Ctrl2`).

    When `variant == 'Core_v1_2_baseline'` (or signals forced to 0 on 5d), matches locked
    `hedge_fund.engine._step_one_day` to $0.00 max daily diff.
    """
    cfg = copy.deepcopy(base_cfg)
    cfg["cost_bps_per_side"] = float(cost_bps)

    use_overlay_scale = variant in ("A1_vol_credit_overlay_5d", "A3_combined_macro_overlay_21d")
    use_tlt_shy_tip = variant in ("A2_duration_carry_shield_5d", "A3_combined_macro_overlay_21d")
    use_tlt_bil = variant == "Ctrl2_A2_TLT_to_BIL_5d"
    reb_every = 21 if variant in ("A3_combined_macro_overlay_21d", "Ctrl1_Core_21d_esc") else int(cfg.get("rebalance_every_n_days", 5))

    base_u = list(NONTECH_UNIVERSE if nontech else CORE_UNIVERSE)
    universe = list(base_u)
    if use_tlt_shy_tip:
        for extra in ("SHY", "TIP"):
            if extra not in universe:
                universe.append(extra)
    cfg["universe"] = universe
    cfg["rebalance_every_n_days"] = reb_every

    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    cap = float(cfg.get("inception_capital_usd", 100_000.0))
    cio = make_cio_from_config(cfg, peak_equity=cap)
    cio_cfg = cio.cfg
    cost_rate = float(cost_bps) * 1e-4
    cash_sym = str(cfg.get("cash_sweep_symbol") or "BIL")
    cash_band = float(cfg.get("cash_sweep_band", 0.03))
    cash_min = float(cfg.get("cash_sweep_min_weight", 0.01))
    lookback = int(cfg.get("signal_lookback_days", 252))

    # State mirror of Core v1.2 engine.py
    eq_prev = cap
    peak_eq = cap
    held_w: Dict[str, float] = {}
    prev_regime = "MID_NEUTRAL"
    prev_risk_state = "NORMAL"
    last_reb_idx: Optional[int] = None
    cum_to = 0.0
    cum_cost = 0.0
    max_dd = 0.0

    # Causal HARD brake latency tracking (Pre-Mortem Critical #2)
    hard_entry_pending_idx: Optional[int] = None
    max_hard_brake_latency_td = 0
    signal_trigger_counts = {"h1": 0, "h2": 0}

    rows: List[Dict[str, Any]] = []
    rebal_events: List[Dict[str, Any]] = []

    for step_i, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        d_prev = dates[idx - 1]
        is_inception = step_i == 0
        day_idx = step_i + 1
        # 1. Overnight gap drift prev_close -> today_open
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

        # 2. Strictly D-1 pod signals
        if precomputed_pods is not None and idx in precomputed_pods:
            pod_targets, regime = precomputed_pods[idx]
        else:
            closes_prior = prior_closes_before(bars, dates, idx, universe, lookback=lookback)
            w_etf, regime = pod_etf.compute_targets(closes_prior)
            w_rp3 = pod_rp3.compute_targets(closes_prior)
            pod_targets = {"pod_etf_vol_parity": w_etf, "pod_risk_parity_3": w_rp3}

        regime_flip = (not is_inception) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        dd_scale_open, open_risk_state, _ = cio.update_equity_and_get_scale(eq_open)
        risk_escalation = (not is_inception) and (open_risk_state != prev_risk_state)

        # Track transition into HARD_THROTTLE from non-HARD
        if (not is_inception) and (open_risk_state == "HARD_THROTTLE") and (prev_risk_state != "HARD_THROTTLE"):
            hard_entry_pending_idx = step_i

        cadence_due = is_inception or (last_reb_idx is None) or ((day_idx - last_reb_idx) >= reb_every)
        rebalance_due = cadence_due or regime_flip or risk_escalation

        sig = signals[idx]
        traded_to = 0.0
        day_cost_usd = 0.0

        if rebalance_due:
            # Record whether exogenous signal actually fired on this rebalance day (for H1 zero-trigger audit)
            fired = False
            if use_overlay_scale and sig["macro_scale"] < 1.0:
                fired = True
            if (use_tlt_shy_tip or use_tlt_bil) and sig["rate_stress"] == 1:
                fired = True
            if fired:
                if d <= H1_END:
                    signal_trigger_counts["h1"] += 1
                else:
                    signal_trigger_counts["h2"] += 1

            cur_risky_open = {s: w for s, w in cur_w_open.items() if s in universe}
            # Exact CIO steps 1-3 with effective_scale = min(dd_scale, macro_scale) when Axis A overlay active
            eff_scale = min(dd_scale_open, sig["macro_scale"]) if use_overlay_scale else dd_scale_open
            netted: Dict[str, float] = {}
            for pod_id, w_map in sorted(pod_targets.items()):
                budget = cio_cfg.pod_budgets.get(pod_id, 0.0)
                if budget <= 0.0:
                    continue
                for sym, w in w_map.items():
                    contrib = budget * float(w) * eff_scale
                    netted[sym] = netted.get(sym, 0.0) + contrib

            capped: Dict[str, float] = {}
            for sym, w in netted.items():
                if abs(w) < 1e-4:
                    continue
                cap_w = cio_cfg.max_single_asset_weight
                if abs(w) > cap_w:
                    w = cap_w if w > 0 else -cap_w
                capped[sym] = w

            netted_gross = sum(abs(v) for v in capped.values())
            if netted_gross > cio_cfg.max_gross_leverage and netted_gross > 1e-9:
                ratio = cio_cfg.max_gross_leverage / netted_gross
                capped = {s: v * ratio for s, v in capped.items()}

            # POST-CIO TLT redirection (Pre-Mortem §3b: ONLY when A2/A3 or Ctrl2 enabled!)
            if (use_tlt_shy_tip or use_tlt_bil) and sig["rate_stress"] == 1 and "TLT" in capped and capped["TLT"] > 0:
                w_tlt = capped.pop("TLT")
                if use_tlt_shy_tip:
                    capped["SHY"] = capped.get("SHY", 0.0) + 0.5 * w_tlt
                    capped["TIP"] = capped.get("TIP", 0.0) + 0.5 * w_tlt
                elif use_tlt_bil:
                    # Drops TLT from risky targets -> automatically swept into BIL below
                    pass

            # CIO Step 4: exact Garleanu-Pedersen 3% no-trade band (cio_risk_allocator.py:117-131)
            band = cio_cfg.no_trade_band
            new_w: Dict[str, float] = {}
            for sym in sorted(set(cur_risky_open.keys()) | set(capped.keys())):
                cur = float(cur_risky_open.get(sym, 0.0))
                tgt = float(capped.get(sym, 0.0))
                sign_flip = (cur * tgt) < 0
                full_exit = abs(cur) > 1e-4 and abs(tgt) <= 1e-4
                fresh_entry = abs(cur) <= 1e-4 and abs(tgt) >= max(0.01, band * 0.5)
                exceeds_band = abs(tgt - cur) > band
                eff = tgt if (sign_flip or full_exit or fresh_entry or exceeds_band) else cur
                if abs(eff) > 1e-4:
                    new_w[sym] = round(eff, 5)

            # Exact BIL cash sweep (engine.py:311-322)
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

            if hard_entry_pending_idx is not None and open_risk_state == "HARD_THROTTLE":
                max_hard_brake_latency_td = max(max_hard_brake_latency_td, step_i - hard_entry_pending_idx)
                hard_entry_pending_idx = None

            last_reb_idx = day_idx
            for sym in sorted(set(cur_w_open.keys()) | set(new_w.keys())):
                dw = new_w.get(sym, 0.0) - cur_w_open.get(sym, 0.0)
                if abs(dw) <= 1e-4:
                    continue
                traded_to += abs(dw)
                day_cost_usd += abs(dw) * eq_open * cost_rate
            rebal_events.append({"date": d, "weights": dict(new_w)})
        else:
            new_w = dict(cur_w_open)

        # 3. Open -> Close PnL (exact engine.py:371-409)
        intraday_r = 0.0
        end_raw: Dict[str, float] = {}
        for sym, w in new_w.items():
            o1 = bars[sym][d]["o"]
            c1 = bars[sym][d]["c"]
            if o1 > 0 and c1 > 0:
                ri = (c1 / o1) - 1.0
                intraday_r += w * ri
                end_raw[sym] = w * (1.0 + ri) if w >= 0 else w * (1.0 - ri)
            else:
                end_raw[sym] = w

        cost_ret = (day_cost_usd / eq_prev) if eq_prev > 0 else 0.0
        day_ret = (1.0 + gap_r) * (1.0 + intraday_r) - 1.0 - cost_ret
        eq_close = max(1.0, eq_prev * (1.0 + day_ret))
        if eq_close > peak_eq:
            peak_eq = round(eq_close, 2)
        cio.peak_equity = max(cio.peak_equity, eq_close)
        dd_pct = ((eq_close / peak_eq) - 1.0) * 100.0 if peak_eq > 0 else 0.0
        if dd_pct < max_dd:
            max_dd = round(dd_pct, 2)

        denom_end = max(1e-6, 1.0 + intraday_r)
        end_w = {s: round(v / denom_end, 5) for s, v in end_raw.items() if abs(v) > 1e-5}
        held_w = end_w
        eq_prev = round(eq_close, 2)
        prev_regime = regime
        prev_risk_state = open_risk_state
        cum_to += traded_to
        cum_cost += day_cost_usd

        rows.append(
            {
                "date": d,
                "equity": eq_prev,
                "return": round(day_ret * 100.0, 3) / 100.0,
                "exact_return": day_ret,
                "dd_pct": round(dd_pct, 2),
                "rebalance_due": rebalance_due,
                "target_weights": dict(new_w),
                "end_weights": dict(end_w),
            }
        )

    return {
        "variant": variant,
        "rows": rows,
        "rebal_events": rebal_events,
        "summary": _summarize_pretax(rows, cum_to, max_dd),
        "max_hard_brake_latency_td": max_hard_brake_latency_td,
        "signal_trigger_counts": signal_trigger_counts,
    }


# ---------------------------------------------------------------------------
# 4. Axis B Engine (Zero-Equity FI/Credit Sleeves + Unified 70/30 Blend)
# ---------------------------------------------------------------------------


def _sleeve_targets_for_day(
    variant: str,
    bars: BarsBySymbol,
    dates: List[str],
    idx: int,
    sig: Dict[str, Any],
) -> Dict[str, float]:
    """Compute strictly D-1 target weights for Axis B zero-equity fixed-income sleeves."""
    if variant == "Null_BIL":
        return {"BIL": 1.0}
    if variant == "B1_credit_carry_vol_gate_21d":
        if sig["vol_stress"] == 0 and sig["credit_stress"] == 0:
            return {"HYG": 0.50, "LQD": 0.50}
        if sig["rate_stress"] == 0:
            return {"IEF": 1.0}
        return {"BIL": 1.0}
    if variant == "B2_rates_inflation_carry_21d":
        if sig["hiking"] == 1:
            return {"TIP": 0.50, "BIL": 0.50}
        if sig["curve_inv"] == 0:
            return {"IEF": 1.0}
        return {"BIL": 1.0}
    if variant == "B3_multi_fi_risk_parity_21d":
        assets = ["HYG", "LQD", "IEF", "TIP"]
        inv_vols: Dict[str, float] = {}
        for s in assets:
            rets: List[float] = []
            for j in range(max(1, idx - 63), idx):
                c0 = bars[s][dates[j - 1]]["c"]
                c1 = bars[s][dates[j]]["c"]
                if c0 > 0:
                    rets.append((c1 / c0) - 1.0)
            vol = statistics.stdev(rets) if len(rets) > 1 else 0.01
            inv_vols[s] = 1.0 / max(1e-6, vol)
        tot = sum(inv_vols.values())
        w = {s: inv_vols[s] / tot for s in assets}
        if sig["vol_stress"] == 1 or sig["credit_stress"] == 1:
            w["HYG"] = 0.0
            w["LQD"] = 0.0
        if sig["rate_stress"] == 1:
            w["IEF"] = 0.0
        active = {s: round(v, 5) for s, v in w.items() if v > 1e-4}
        bil_w = max(0.0, 1.0 - sum(active.values()))
        if bil_w > 1e-4:
            active["BIL"] = round(bil_w, 5)
        return active
    raise ValueError(f"Unknown Axis B sleeve: {variant}")


def run_axis_b_standalone_pretax(
    bars: BarsBySymbol,
    dates: List[str],
    start_idx: int,
    signals: List[Dict[str, Any]],
    variant: str,
    cost_bps: float,
) -> Dict[str, Any]:
    """Run standalone Axis B zero-equity FI sleeve (21d cadence, 3% band, D-1 -> D open)."""
    cost_rate = float(cost_bps) * 1e-4
    cap = 100_000.0
    eq_prev = cap
    peak_eq = cap
    held_w: Dict[str, float] = {}
    last_reb_step: Optional[int] = None
    cum_to = 0.0
    max_dd = 0.0
    rows: List[Dict[str, Any]] = []
    trigger_counts = {"h1": 0, "h2": 0}

    for step_i, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        d_prev = dates[idx - 1]
        gap_r = 0.0
        drifted_open: Dict[str, float] = {}
        for sym, w in held_w.items():
            c0 = bars[sym][d_prev]["c"]
            o1 = bars[sym][d]["o"]
            rg = (o1 / c0) - 1.0 if c0 > 0 else 0.0
            gap_r += w * rg
            drifted_open[sym] = w * (1.0 + rg)
        denom = max(1e-6, 1.0 + gap_r)
        cur_w_open = {s: v / denom for s, v in drifted_open.items() if abs(v) > 1e-6}
        eq_open = eq_prev * (1.0 + gap_r)

        rebalance_due = (step_i == 0) or (last_reb_step is None) or ((step_i - last_reb_step) >= 21)
        traded_to = 0.0
        day_cost = 0.0
        if rebalance_due:
            sig = signals[idx]
            tgt = _sleeve_targets_for_day(variant, bars, dates, idx, sig)
            if sig["vol_stress"] or sig["credit_stress"] or sig["rate_stress"]:
                if d <= H1_END:
                    trigger_counts["h1"] += 1
                else:
                    trigger_counts["h2"] += 1
            new_w: Dict[str, float] = {}
            for sym in sorted(set(cur_w_open.keys()) | set(tgt.keys())):
                cur = cur_w_open.get(sym, 0.0)
                t_w = tgt.get(sym, 0.0)
                if t_w == 0.0 or cur == 0.0 or abs(t_w - cur) > 0.03:
                    if t_w > 1e-4:
                        new_w[sym] = round(t_w, 5)
                else:
                    if cur > 1e-4:
                        new_w[sym] = round(cur, 5)
            # Normalize tiny drift so weights stay <= 1.00
            gsum = sum(new_w.values())
            if gsum > 1.0:
                new_w = {s: round(v / gsum, 5) for s, v in new_w.items()}
            for sym in sorted(set(cur_w_open.keys()) | set(new_w.keys())):
                dw = new_w.get(sym, 0.0) - cur_w_open.get(sym, 0.0)
                if abs(dw) > 1e-4:
                    traded_to += abs(dw)
                    day_cost += abs(dw) * eq_open * cost_rate
            last_reb_step = step_i
        else:
            new_w = {s: round(v, 5) for s, v in cur_w_open.items() if abs(v) > 1e-6}

        intraday_r = 0.0
        end_raw: Dict[str, float] = {}
        for sym, w in new_w.items():
            o1 = bars[sym][d]["o"]
            c1 = bars[sym][d]["c"]
            ri = (c1 / o1) - 1.0 if o1 > 0 else 0.0
            intraday_r += w * ri
            end_raw[sym] = w * (1.0 + ri)
        eq_close = max(1.0, eq_open * (1.0 + intraday_r) - day_cost)
        day_ret = (eq_close / eq_prev) - 1.0 if eq_prev > 0 else 0.0
        peak_eq = max(peak_eq, eq_close)
        dd_pct = ((eq_close / peak_eq) - 1.0) * 100.0
        max_dd = min(max_dd, dd_pct)
        held_w = {s: round((eq_open * v) / eq_close, 5) for s, v in end_raw.items() if abs(v) > 1e-6}
        eq_prev = round(eq_close, 2)
        cum_to += traded_to
        rows.append(
            {
                "date": d,
                "equity": eq_prev,
                "return": round(day_ret * 100.0, 3) / 100.0,
                "exact_return": day_ret,
                "dd_pct": round(dd_pct, 2),
                "rebalance_due": rebalance_due,
                "target_weights": dict(new_w),
            }
        )
    return {
        "variant": variant,
        "rows": rows,
        "summary": _summarize_pretax(rows, cum_to, max_dd),
        "signal_trigger_counts": trigger_counts,
    }


def run_unified_70_30_blend_pretax(
    bars: BarsBySymbol,
    dates: List[str],
    start_idx: int,
    core_res: Dict[str, Any],
    sleeve_res: Dict[str, Any],
    cost_bps: float,
    label: str,
) -> Dict[str, Any]:
    """Single unified brokerage account combining 0.70 * Core v1.2 + 0.30 * Sleeve (Pre-Mortem §3f)."""
    cost_rate = float(cost_bps) * 1e-4
    cap = 100_000.0
    eq_prev = cap
    peak_eq = cap
    held_w: Dict[str, float] = {}
    cum_to = 0.0
    max_dd = 0.0
    rows: List[Dict[str, Any]] = []
    c_rows = core_res["rows"]
    s_rows = sleeve_res["rows"]

    for step_i, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        d_prev = dates[idx - 1]
        gap_r = 0.0
        drifted_open: Dict[str, float] = {}
        for sym, w in held_w.items():
            c0 = bars[sym][d_prev]["c"]
            o1 = bars[sym][d]["o"]
            rg = (o1 / c0) - 1.0 if c0 > 0 else 0.0
            gap_r += w * rg
            drifted_open[sym] = w * (1.0 + rg)
        denom = max(1e-6, 1.0 + gap_r)
        cur_w_open = {s: v / denom for s, v in drifted_open.items() if abs(v) > 1e-6}
        eq_open = eq_prev * (1.0 + gap_r)

        rebalance_due = bool(c_rows[step_i]["rebalance_due"] or s_rows[step_i]["rebalance_due"])
        traded_to = 0.0
        day_cost = 0.0
        if rebalance_due:
            combined: Dict[str, float] = {}
            for s, w in c_rows[step_i]["target_weights"].items():
                combined[s] = combined.get(s, 0.0) + 0.70 * w
            for s, w in s_rows[step_i]["target_weights"].items():
                combined[s] = combined.get(s, 0.0) + 0.30 * w
            new_w = {s: round(v, 5) for s, v in combined.items() if v > 1e-4}
            for sym in sorted(set(cur_w_open.keys()) | set(new_w.keys())):
                dw = new_w.get(sym, 0.0) - cur_w_open.get(sym, 0.0)
                if abs(dw) > 1e-4:
                    traded_to += abs(dw)
                    day_cost += abs(dw) * eq_open * cost_rate
        else:
            new_w = {s: round(v, 5) for s, v in cur_w_open.items() if abs(v) > 1e-6}

        intraday_r = 0.0
        end_raw: Dict[str, float] = {}
        for sym, w in new_w.items():
            o1 = bars[sym][d]["o"]
            c1 = bars[sym][d]["c"]
            ri = (c1 / o1) - 1.0 if o1 > 0 else 0.0
            intraday_r += w * ri
            end_raw[sym] = w * (1.0 + ri)
        eq_close = max(1.0, eq_open * (1.0 + intraday_r) - day_cost)
        day_ret = (eq_close / eq_prev) - 1.0 if eq_prev > 0 else 0.0
        peak_eq = max(peak_eq, eq_close)
        dd_pct = ((eq_close / peak_eq) - 1.0) * 100.0
        max_dd = min(max_dd, dd_pct)
        held_w = {s: round((eq_open * v) / eq_close, 5) for s, v in end_raw.items() if abs(v) > 1e-6}
        eq_prev = round(eq_close, 2)
        cum_to += traded_to
        rows.append(
            {
                "date": d,
                "equity": eq_prev,
                "return": round(day_ret * 100.0, 3) / 100.0,
                "exact_return": day_ret,
                "dd_pct": round(dd_pct, 2),
                "rebalance_due": rebalance_due,
                "target_weights": dict(new_w),
            }
        )
    return {
        "variant": label,
        "rows": rows,
        "summary": _summarize_pretax(rows, cum_to, max_dd),
        "signal_trigger_counts": sleeve_res["signal_trigger_counts"],
    }


def build_monthly_60_40_schedule(dates: List[str], start_idx: int) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    prev_m = ""
    for step_i, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        rebal = (step_i == 0) or (d[:7] != prev_m)
        prev_m = d[:7]
        rows.append({"date": d, "rebalance_due": rebal, "target_weights": {"SPY": 0.60, "IEF": 0.40}})
    return rows


def build_bil_hold_schedule(dates: List[str], start_idx: int) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    prev_m = ""
    for step_i, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        # Monthly cash dividend reinvestment into BIL (zero forced selling)
        rebal = (step_i == 0) or (d[:7] != prev_m)
        prev_m = d[:7]
        rows.append({"date": d, "rebalance_due": rebal, "target_weights": {"BIL": 0.995}})
    return rows


# ---------------------------------------------------------------------------
# 5. Symmetric Causal Korean After-Tax Share Ledger (FIFO & Moving-Average)
# ---------------------------------------------------------------------------


def run_causal_after_tax_ledger(
    schedule_rows: List[Dict[str, Any]],
    bars: BarsBySymbol,
    divs: Dict[str, Dict[str, float]],
    cost_bps: float,
    cost_basis_method: str = "fifo",
    krw_per_usd: float = KRW_PER_USD_BASE,
    apply_taxes: bool = True,
) -> Dict[str, Any]:
    """Symmetric, 100% causal share-based ledger on split-only-adjusted raw prices + real cash divs.

    - Ex-dividend date `d`: ALL ETFs taxed identically at 15% US dividend withholding; 85% credited to cash.
    - Rebalance open `d`: Trades executed at `raw_o`, updating FIFO lots or moving-average basis.
    - Last NYSE trading day of each calendar year: Realized Korean 22% CGT (>2.5M KRW/yr, no loss
      carryforward) deducted strictly causally from cash (liquidating pro-rata only if cash < tax).
    - Guarantees ZERO future leakage on pre-cutoff dates (`<= 2020-03-16`).
    """
    cost_rate = float(cost_bps) * 1e-4
    cash = 100_000.0
    shares: Dict[str, float] = defaultdict(float)
    fifo_lots: Dict[str, Deque[List[float]]] = defaultdict(deque)  # [qty, unit_cost_incl_fee]
    ma_qty: Dict[str, float] = defaultdict(float)
    ma_basis: Dict[str, float] = defaultdict(float)

    realized_gain_yr = 0.0
    total_div_tax_usd = 0.0
    total_cgt_tax_usd = 0.0
    total_fee_usd = 0.0
    peak_eq = 100_000.0
    max_dd = 0.0
    prev_eq = 100_000.0
    out_rows: List[Dict[str, Any]] = []
    n = len(schedule_rows)

    def _sell_shares(sym: str, qty_sell: float, px: float, fee: float) -> float:
        nonlocal realized_gain_yr
        if qty_sell <= 1e-12:
            return 0.0
        proceeds_net = qty_sell * px - fee
        if cost_basis_method == "fifo":
            rem = qty_sell
            cost_sold = 0.0
            q_deque = fifo_lots[sym]
            while rem > 1e-12 and q_deque:
                lot_q, lot_uc = q_deque[0]
                take = min(rem, lot_q)
                cost_sold += take * lot_uc
                lot_q -= take
                rem -= take
                if lot_q <= 1e-12:
                    q_deque.popleft()
                else:
                    q_deque[0][0] = lot_q
            gain = proceeds_net - cost_sold
        elif cost_basis_method == "moving_avg":
            avg_uc = (ma_basis[sym] / ma_qty[sym]) if ma_qty[sym] > 1e-12 else px
            cost_sold = qty_sell * avg_uc
            ma_qty[sym] = max(0.0, ma_qty[sym] - qty_sell)
            ma_basis[sym] = max(0.0, ma_basis[sym] - cost_sold)
            if ma_qty[sym] < 1e-9:
                ma_qty[sym] = ma_basis[sym] = 0.0
            gain = proceeds_net - cost_sold
        else:
            raise ValueError(f"Unknown cost_basis_method: {cost_basis_method}")
        realized_gain_yr += gain
        return gain

    def _buy_shares(sym: str, qty_buy: float, px: float, fee: float) -> None:
        if qty_buy <= 1e-12:
            return
        total_cost = qty_buy * px + fee
        unit_cost = total_cost / qty_buy
        if cost_basis_method == "fifo":
            fifo_lots[sym].append([qty_buy, unit_cost])
        else:
            ma_qty[sym] += qty_buy
            ma_basis[sym] += total_cost

    for i, srow in enumerate(schedule_rows):
        d = srow["date"]
        # 1. Symmetric ex-dividend cash credit (15% US withholding on ALL ETFs)
        for sym in list(shares.keys()):
            sh = shares[sym]
            if sh <= 1e-9:
                continue
            div_ps = divs.get(sym, {}).get(d, 0.0)
            if div_ps > 0.0:
                gross_div = sh * div_ps
                div_tax = (gross_div * DIV_WITHHOLD_RATE) if apply_taxes else 0.0
                total_div_tax_usd += div_tax
                cash += gross_div - div_tax

        # 2. Rebalance at market open (`raw_o`) — sells before buys for deterministic cash ordering
        if srow["rebalance_due"]:
            eq_open = cash + sum(sh * bars[s][d]["raw_o"] for s, sh in shares.items() if sh > 1e-9)
            tgt_w = srow["target_weights"]
            all_syms = sorted(set(s for s, sh in shares.items() if sh > 1e-9) | set(tgt_w.keys()))
            deltas: List[Tuple[str, float, float]] = []
            for sym in all_syms:
                px = bars[sym][d]["raw_o"]
                if px <= 0:
                    continue
                tgt_sh = (tgt_w.get(sym, 0.0) * eq_open) / px
                dsh = tgt_sh - shares[sym]
                if abs(dsh) * px > 1.0:
                    deltas.append((sym, dsh, px))
            # Execute SELLs first, then BUYs
            for sym, dsh, px in deltas:
                if dsh < 0:
                    q_sell = min(shares[sym], -dsh)
                    fee = q_sell * px * cost_rate
                    total_fee_usd += fee
                    cash += q_sell * px - fee
                    shares[sym] = max(0.0, shares[sym] - q_sell)
                    _sell_shares(sym, q_sell, px, fee)
            for sym, dsh, px in deltas:
                if dsh > 0:
                    gross_buy = dsh * px
                    fee = gross_buy * cost_rate
                    # Cap buy if cash is slightly tight from fees
                    if gross_buy + fee > cash and cash > 0:
                        dsh = cash / (px * (1.0 + cost_rate))
                        gross_buy = dsh * px
                        fee = gross_buy * cost_rate
                    if dsh > 1e-9:
                        total_fee_usd += fee
                        cash -= gross_buy + fee
                        shares[sym] += dsh
                        _buy_shares(sym, dsh, px, fee)

        # 3. Causal calendar year-end CGT deduction on last NYSE trading day of the year
        is_eoy = (i == n - 1) or (schedule_rows[i + 1]["date"][:4] != d[:4])
        if is_eoy:
            if apply_taxes and realized_gain_yr > 0.0:
                taxable_krw = max(0.0, realized_gain_yr * krw_per_usd - DEDUCTION_KRW)
                cgt_usd = (taxable_krw * CGT_RATE) / krw_per_usd
                if cgt_usd > 0.0:
                    total_cgt_tax_usd += cgt_usd
                    if cash >= cgt_usd:
                        cash -= cgt_usd
                    else:
                        shortfall = cgt_usd - cash
                        cash = 0.0
                        # Pro-rata liquidation at close to settle year-end tax (realized in same year -> simple deduction)
                        port_val = sum(sh * bars[s][d]["raw_c"] for s, sh in shares.items() if sh > 1e-9)
                        if port_val > 1e-6:
                            frac = min(1.0, shortfall / port_val)
                            for sym in sorted(shares.keys()):
                                sh = shares[sym]
                                if sh <= 1e-9:
                                    continue
                                q_sell = sh * frac
                                px = bars[sym][d]["raw_c"]
                                fee = q_sell * px * cost_rate
                                total_fee_usd += fee
                                shares[sym] = max(0.0, sh - q_sell)
                                # Reduce tax lots causally (next-year impact minimal; deduct from lots cleanly)
                                _sell_shares(sym, q_sell, px, fee)
                                cash += max(0.0, q_sell * px - fee)
                            cash = max(0.0, cash - shortfall)
            # Reset calendar-year realized gain bucket (no loss carryforward)
            realized_gain_yr = 0.0

        eq_close = max(1.0, cash + sum(sh * bars[s][d]["raw_c"] for s, sh in shares.items() if sh > 1e-9))
        ret = (eq_close / prev_eq) - 1.0 if prev_eq > 0 else 0.0
        peak_eq = max(peak_eq, eq_close)
        dd_pct = ((eq_close / peak_eq) - 1.0) * 100.0
        max_dd = min(max_dd, dd_pct)
        out_rows.append({"date": d, "equity": eq_close, "return": ret, "dd_pct": dd_pct})
        prev_eq = eq_close

    rets = [r["return"] for r in out_rows]
    yrs = len(rets) / 252.0
    cagr = ((out_rows[-1]["equity"] / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0 if yrs > 0 else 0.0
    sd = statistics.stdev(rets) if len(rets) > 1 else 0.0
    raw_sr = ((sum(rets) / len(rets)) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    return {
        "rows": out_rows,
        "cagr_pct": round(cagr, 3),
        "raw_sharpe": round(raw_sr, 4),
        "mdd_pct": round(max_dd, 2),
        "end_equity_usd": round(out_rows[-1]["equity"], 2),
        "total_div_tax_usd": round(total_div_tax_usd, 2),
        "total_cgt_tax_usd": round(total_cgt_tax_usd, 2),
        "total_fee_usd": round(total_fee_usd, 2),
    }


# ---------------------------------------------------------------------------
# 6. Statistical Metrics: Excess Sharpe, Daily DSR(N), Null-Centered Paired Bootstrap, Holm
# ---------------------------------------------------------------------------


def _summarize_pretax(rows: List[Dict[str, Any]], cum_to: float, max_dd: float) -> Dict[str, Any]:
    rets = [r["exact_return"] for r in rows]
    n = len(rets)
    yrs = n / 252.0
    eq = rows[-1]["equity"]
    cagr = ((eq / 100_000.0) ** (1.0 / yrs) - 1.0) * 100.0 if (yrs > 0 and eq > 0) else -100.0
    sd = statistics.stdev(rets) if n > 1 else 0.0
    sr = ((sum(rets) / n) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    return {
        "cagr_pct": round(cagr, 3),
        "raw_sharpe": round(sr, 4),
        "mdd_pct": round(max_dd, 2),
        "turnover_x": round(cum_to / yrs, 2) if yrs > 0 else 0.0,
        "end_equity_usd": round(eq, 2),
    }


def excess_sharpe(strat_rets: List[float], bil_rets: List[float]) -> float:
    n = min(len(strat_rets), len(bil_rets))
    if n < 5:
        return 0.0
    ex = [a - b for a, b in zip(strat_rets[-n:], bil_rets[-n:])]
    sd = statistics.stdev(ex)
    return ((sum(ex) / n) / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0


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


def daily_dsr(excess_rets: List[float], n_trials: int = N_CUM_TOTAL) -> float:
    """Daily-unit Bailey-Lopez de Prado DSR (identical formula verified in Trial #22 audit)."""
    n = len(excess_rets)
    if n < 5:
        return 0.0
    m = sum(excess_rets) / n
    sd = statistics.stdev(excess_rets)
    if sd <= 1e-12:
        return 0.0
    sr_d = m / sd
    z = [(x - m) / sd for x in excess_rets]
    skew = sum(v ** 3 for v in z) / n
    kurt = sum(v ** 4 for v in z) / n
    gamma = 0.5772156649
    emax = (1.0 - gamma) * _inv_norm(1.0 - 1.0 / n_trials) + gamma * _inv_norm(1.0 - 1.0 / (n_trials * math.e))
    sr0_d = emax / math.sqrt(n - 1)
    den = math.sqrt(max(1e-12, 1.0 - skew * sr_d + ((kurt - 1.0) / 4.0) * sr_d * sr_d))
    return round(_norm_cdf((sr_d - sr0_d) * math.sqrt(n - 1) / den), 4)


def paired_null_centered_bootstrap(
    ex_cand: List[float],
    ex_base: List[float],
    b_reps: int = BOOTSTRAP_B,
    block_l: int = BOOTSTRAP_L_PRIMARY,
    seed: int = BOOTSTRAP_SEED,
) -> Dict[str, float]:
    """Paired circular stationary block bootstrap with null-centered one-sided p-value (Spec §4.3 G2)."""
    n = min(len(ex_cand), len(ex_base))
    a, b = ex_cand[-n:], ex_base[-n:]

    def _sr(vals: List[float]) -> float:
        m = sum(vals) / n
        v = sum((x - m) ** 2 for x in vals) / (n - 1)
        return (m / math.sqrt(max(1e-18, v))) * math.sqrt(252.0)

    delta_obs = _sr(a) - _sr(b)
    rng = random.Random(seed)
    p_jump = 1.0 / float(block_l)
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
    # Null-centered one-sided p-value: P(delta_b - delta_obs >= delta_obs)
    p_null_centered = sum(1 for db in diffs if (db - delta_obs) >= delta_obs) / float(b_reps)
    p_uncentered = sum(1 for db in diffs if db <= 0.0) / float(b_reps)
    return {
        "delta_obs": round(delta_obs, 4),
        "p_null_centered": round(p_null_centered, 4),
        "p_uncentered": round(p_uncentered, 4),
    }


def holm_bonferroni(pvals: Dict[str, float]) -> Dict[str, float]:
    """Exact Holm-Bonferroni step-down adjusted p-values across candidate family."""
    m = len(pvals)
    ordered = sorted(pvals.items(), key=lambda kv: kv[1])
    adjusted: Dict[str, float] = {}
    running_max = 0.0
    for rank, (k, p) in enumerate(ordered):
        adj = min(1.0, p * (m - rank))
        running_max = max(running_max, adj)
        adjusted[k] = round(running_max, 4)
    return adjusted


def date_aligned_corr(rows_a: List[Dict[str, Any]], rows_b: List[Dict[str, Any]], start: str, end: str) -> float:
    """Strictly date-aligned Pearson correlation on pre-tax daily returns."""
    map_a = {r["date"]: r["exact_return"] for r in rows_a if start <= r["date"] <= end}
    map_b = {r["date"]: r["exact_return"] for r in rows_b if start <= r["date"] <= end}
    common = sorted(set(map_a) & set(map_b))
    if len(common) < 5:
        return float("nan")
    xs = [map_a[d] for d in common]
    ys = [map_b[d] for d in common]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return round(num / (dx * dy), 4) if (dx > 1e-12 and dy > 1e-12) else 0.0


def slice_excess_sharpe(
    strat_rows: List[Dict[str, Any]],
    bil_rows: List[Dict[str, Any]],
    start: str,
    end: str,
) -> float:
    sr = [r["return"] for r in strat_rows if start <= r["date"] <= end]
    br = [r["return"] for r in bil_rows if start <= r["date"] <= end]
    return round(excess_sharpe(sr, br), 4)


def slice_cum_return_pct(rows: List[Dict[str, Any]], start: str, end: str) -> float:
    part = [r for r in rows if start <= r["date"] <= end]
    if len(part) < 2:
        return 0.0
    return round(((part[-1]["equity"] / part[0]["equity"]) - 1.0) * 100.0, 2)


# ---------------------------------------------------------------------------
# 7. End-to-End Trial #24 Orchestrator (Strictly Mechanical G1-G7 Evaluation)
# ---------------------------------------------------------------------------


def run_locked_prod_core_rows(
    bars: BarsBySymbol,
    cfg: Dict[str, Any],
    dates: List[str],
    start_idx: int,
) -> List[Dict[str, Any]]:
    """Run exact locked `hedge_fund.engine._step_one_day` day-by-day for row-level parity."""
    st = init_empty_state(cfg)
    pod_etf = ETFVolParityPod()
    pod_rp3 = RiskParity3Pod()
    cio = make_cio_from_config(cfg, peak_equity=float(st["inception_capital_usd"]))
    for idx in range(start_idx, len(dates)):
        _step_one_day(st, cfg, bars, dates, idx, pod_etf, pod_rp3, cio)
    return list(st["equity_history"])


def run_full_trial24(
    snapshot_dir: Path = DEFAULT_SNAPSHOT_DIR,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
    spec_path: Path = DEFAULT_SPEC_PATH,
    b_reps: int = BOOTSTRAP_B,
) -> Dict[str, Any]:
    snap = verify_and_load_snapshot(snapshot_dir, manifest_path)
    bars = snap["bars"]
    divs = snap["divs"]
    base_cfg = load_config()

    # Common NYSE dates across all 11 ETFs up to PRIMARY_END
    common_dates = sorted(
        set.intersection(*(set(bars[s].keys()) for s in ALL_ETFS))
    )
    dates = [d for d in common_dates if d <= PRIMARY_END]
    start_idx = next(i for i, d in enumerate(dates) if d >= PRIMARY_START)

    # Precompute strictly D-1 Core & Non-Tech pod targets once (zero logic change; verified to $0.00)
    lookback = int(base_cfg.get("signal_lookback_days", 252))
    pods_core = precompute_pod_targets(bars, dates, start_idx, list(CORE_UNIVERSE), lookback=lookback)
    pods_nontech = precompute_pod_targets(bars, dates, start_idx, list(NONTECH_UNIVERSE), lookback=lookback)

    # 1. Build signals first, then verify exact $0.00 parity vs locked production Core v1.2 at 8bp & 26bp
    #    on BOTH zero-signal A1/A2 AND live-signal Core_v1_2_baseline (prevents any signal leakage into baseline!)
    signals_zero = build_causal_signals(
        dates, bars, snap["cboe_vix"], snap["cboe_vix3m"], snap["fred_dff"], snap["fred_t10y2y"],
        start_idx, force_zero_signals=True,
    )
    signals_primary = build_causal_signals(
        dates, bars, snap["cboe_vix"], snap["cboe_vix3m"], snap["fred_dff"], snap["fred_t10y2y"],
        start_idx, extra_lag_days=0,
    )
    parity_checks: Dict[str, float] = {}
    for bps in (8.0, 26.0):
        pcfg = copy.deepcopy(base_cfg)
        pcfg["cost_bps_per_side"] = bps
        pcfg["universe"] = list(CORE_UNIVERSE)
        prod_rows = run_locked_prod_core_rows(bars, pcfg, dates, start_idx)
        prod_map = {r["date"]: r["equity_usd"] for r in prod_rows}
        # Baseline with LIVE primary signals must STILL match locked Core v1.2 to $0.00!
        res_live_base = run_axis_a_pretax(
            bars, base_cfg, dates, start_idx, signals_primary, "Core_v1_2_baseline", cost_bps=bps, precomputed_pods=pods_core
        )
        max_diff_live = max(abs(r["equity"] - prod_map[r["date"]]) for r in res_live_base["rows"])
        parity_checks[f"Core_v1_2_baseline_live_sig_{int(bps)}bp_max_usd_diff"] = round(max_diff_live, 6)
        if max_diff_live > 1e-6:
            raise RuntimeError(f"PARITY_FAIL_LIVE_BASE@{bps}bp max_diff=${max_diff_live:.6f}")
        for check_var in ("Core_v1_2_baseline", "A1_vol_credit_overlay_5d", "A2_duration_carry_shield_5d"):
            res = run_axis_a_pretax(
                bars, base_cfg, dates, start_idx, signals_zero, check_var, cost_bps=bps, precomputed_pods=pods_core
            )
            max_diff = max(abs(r["equity"] - prod_map[r["date"]]) for r in res["rows"])
            parity_checks[f"{check_var}_{int(bps)}bp_max_usd_diff"] = round(max_diff, 6)
            if max_diff > 1e-6:
                raise RuntimeError(f"PARITY_FAIL: {check_var}@{bps}bp max_diff=${max_diff:.6f}")

    # 2. G7 pipeline parity signals (Yahoo ^VIX / ^VIX3M, FRED VIXCLS) and +1d extra lag signals (T-2 / T-3)
    signals_yahoo_vix = build_causal_signals(
        dates, bars, snap["yahoo_vix"], snap["yahoo_vix3m"], snap["fred_dff"], snap["fred_t10y2y"],
        start_idx, extra_lag_days=0,
    )
    signals_fred_vix = build_causal_signals(
        dates, bars, snap["fred_vixcls"], snap["cboe_vix3m"], snap["fred_dff"], snap["fred_t10y2y"],
        start_idx, extra_lag_days=0,
    )
    signals_lag_plus1 = build_causal_signals(
        dates, bars, snap["cboe_vix"], snap["cboe_vix3m"], snap["fred_dff"], snap["fred_t10y2y"],
        start_idx, extra_lag_days=1,
    )

    # Helper to run full suite (pretax + causal FIFO & moving-avg after-tax) for a given signal set, bps, nontech
    def _eval_suite(sig_set: List[Dict[str, Any]], bps: float, nontech: bool = False) -> Dict[str, Any]:
        bil_sched = build_bil_hold_schedule(dates, start_idx)
        bil_at_fifo = run_causal_after_tax_ledger(bil_sched, bars, divs, cost_bps=bps, cost_basis_method="fifo", apply_taxes=True)
        bil_pre = run_causal_after_tax_ledger(bil_sched, bars, divs, cost_bps=bps, cost_basis_method="fifo", apply_taxes=False)
        bil_at_rets = [r["return"] for r in bil_at_fifo["rows"]]
        bil_pre_rets = [r["return"] for r in bil_pre["rows"]]

        m6040_sched = build_monthly_60_40_schedule(dates, start_idx)
        m6040_fifo = run_causal_after_tax_ledger(m6040_sched, bars, divs, cost_bps=bps, cost_basis_method="fifo", apply_taxes=True)
        m6040_ma = run_causal_after_tax_ledger(m6040_sched, bars, divs, cost_bps=bps, cost_basis_method="moving_avg", apply_taxes=True)
        m6040_exsr_fifo = round(excess_sharpe([r["return"] for r in m6040_fifo["rows"]], bil_at_rets), 4)

        pods_use = pods_nontech if nontech else pods_core
        core_base = run_axis_a_pretax(bars, base_cfg, dates, start_idx, sig_set, "Core_v1_2_baseline", bps, nontech=nontech, precomputed_pods=pods_use)
        null_bil_sleeve = run_axis_b_standalone_pretax(bars, dates, start_idx, sig_set, "Null_BIL", bps)
        null_70_30 = run_unified_70_30_blend_pretax(bars, dates, start_idx, core_base, null_bil_sleeve, bps, "Null_70Core_30BIL")

        out: Dict[str, Any] = {
            "bil_at": bil_at_fifo,
            "bil_pre": bil_pre,
            "m6040_fifo": {**m6040_fifo, "ex_sr": m6040_exsr_fifo},
            "m6040_ma": m6040_ma,
            "entries": {},
        }

        def _pack(name: str, pre_obj: Dict[str, Any], standalone_obj: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
            fifo = run_causal_after_tax_ledger(pre_obj["rows"], bars, divs, cost_bps=bps, cost_basis_method="fifo", apply_taxes=True)
            ma = run_causal_after_tax_ledger(pre_obj["rows"], bars, divs, cost_bps=bps, cost_basis_method="moving_avg", apply_taxes=True)
            pre_exsr = round(excess_sharpe([r["exact_return"] for r in pre_obj["rows"]], bil_pre_rets), 4)
            fifo_exsr = round(excess_sharpe([r["return"] for r in fifo["rows"]], bil_at_rets), 4)
            ma_exsr = round(excess_sharpe([r["return"] for r in ma["rows"]], bil_at_rets), 4)
            res = {
                "pre": {**pre_obj["summary"], "ex_sr": pre_exsr},
                "fifo": {k: v for k, v in fifo.items() if k != "rows"} | {"ex_sr": fifo_exsr},
                "ma": {k: v for k, v in ma.items() if k != "rows"} | {"ex_sr": ma_exsr},
                "pre_rows": pre_obj["rows"],
                "fifo_rows": fifo["rows"],
                "max_hard_brake_latency_td": pre_obj.get("max_hard_brake_latency_td", 0),
                "signal_trigger_counts": pre_obj.get("signal_trigger_counts", {"h1": 0, "h2": 0}),
            }
            if standalone_obj is not None:
                st_fifo = run_causal_after_tax_ledger(standalone_obj["rows"], bars, divs, cost_bps=bps, cost_basis_method="fifo", apply_taxes=True)
                res["standalone_pre_rows"] = standalone_obj["rows"]
                res["standalone_pre"] = standalone_obj["summary"]
                res["standalone_fifo_ex_sr"] = round(excess_sharpe([r["return"] for r in st_fifo["rows"]], bil_at_rets), 4)
                res["standalone_fifo_cagr"] = st_fifo["cagr_pct"]
            return res

        out["entries"]["Core_v1_2_baseline"] = _pack("Core_v1_2_baseline", core_base)
        out["entries"]["Null_70Core_30BIL"] = _pack("Null_70Core_30BIL", null_70_30)

        for var in ("A1_vol_credit_overlay_5d", "A2_duration_carry_shield_5d", "A3_combined_macro_overlay_21d", "Ctrl1_Core_21d_esc", "Ctrl2_A2_TLT_to_BIL_5d"):
            pre_obj = run_axis_a_pretax(bars, base_cfg, dates, start_idx, sig_set, var, bps, nontech=nontech, precomputed_pods=pods_use)
            out["entries"][var] = _pack(var, pre_obj)

        for bvar in ("B1_credit_carry_vol_gate_21d", "B2_rates_inflation_carry_21d", "B3_multi_fi_risk_parity_21d"):
            st_obj = run_axis_b_standalone_pretax(bars, dates, start_idx, sig_set, bvar, bps)
            bl_obj = run_unified_70_30_blend_pretax(bars, dates, start_idx, core_base, st_obj, bps, bvar)
            out["entries"][bvar] = _pack(bvar, bl_obj, standalone_obj=st_obj)

        return out

    s8 = _eval_suite(signals_primary, 8.0, nontech=False)
    s26 = _eval_suite(signals_primary, 26.0, nontech=False)
    nt8 = _eval_suite(signals_primary, 8.0, nontech=True)
    nt26 = _eval_suite(signals_primary, 26.0, nontech=True)
    s26_yvix = _eval_suite(signals_yahoo_vix, 26.0, nontech=False)
    s26_fvix = _eval_suite(signals_fred_vix, 26.0, nontech=False)
    s26_lag1 = _eval_suite(signals_lag_plus1, 26.0, nontech=False)

    # 3. Look-Ahead Mutation Test (post-2020-03-16 OHLC x2.5, low x0.3, divs x2.5, external signals inverted)
    mut_bars = copy.deepcopy(bars)
    mut_divs = copy.deepcopy(divs)
    for sym in ALL_ETFS:
        for d, b in mut_bars[sym].items():
            if d > LOOKAHEAD_CUTOFF:
                b["o"] *= 2.5
                b["h"] *= 2.5
                b["l"] *= 0.3
                b["c"] *= 2.5
                b["raw_o"] *= 2.5
                b["raw_h"] *= 2.5
                b["raw_l"] *= 0.3
                b["raw_c"] *= 2.5
        for d in list(mut_divs[sym].keys()):
            if d > LOOKAHEAD_CUTOFF:
                mut_divs[sym][d] *= 2.5
    mut_vix = {d: (v * 3.0 if d > LOOKAHEAD_CUTOFF else v) for d, v in snap["cboe_vix"].items()}
    mut_vix3m = {d: (v * 0.4 if d > LOOKAHEAD_CUTOFF else v) for d, v in snap["cboe_vix3m"].items()}
    mut_dff = {d: (v + 10.0 if d > LOOKAHEAD_CUTOFF else v) for d, v in snap["fred_dff"].items()}
    mut_t10 = {d: (-5.0 if d > LOOKAHEAD_CUTOFF else v) for d, v in snap["fred_t10y2y"].items()}
    sig_mut = build_causal_signals(dates, mut_bars, mut_vix, mut_vix3m, mut_dff, mut_t10, start_idx)
    mut_core = run_axis_a_pretax(mut_bars, base_cfg, dates, start_idx, sig_mut, "Core_v1_2_baseline", 26.0)

    lookahead_ok: Dict[str, bool] = {}
    for cid in CANDIDATE_IDS + CONTROL_IDS:
        if cid.startswith("B"):
            st_m = run_axis_b_standalone_pretax(mut_bars, dates, start_idx, sig_mut, cid, 26.0)
            pre_m = run_unified_70_30_blend_pretax(mut_bars, dates, start_idx, mut_core, st_m, 26.0, cid)
        else:
            pre_m = run_axis_a_pretax(mut_bars, base_cfg, dates, start_idx, sig_mut, cid, 26.0)
        fifo_m = run_causal_after_tax_ledger(pre_m["rows"], mut_bars, mut_divs, cost_bps=26.0, cost_basis_method="fifo", apply_taxes=True)
        orig_pre = [r for r in s26["entries"][cid]["pre_rows"] if r["date"] <= LOOKAHEAD_CUTOFF]
        mut_pre = [r for r in pre_m["rows"] if r["date"] <= LOOKAHEAD_CUTOFF]
        orig_fifo = [r for r in s26["entries"][cid]["fifo_rows"] if r["date"] <= LOOKAHEAD_CUTOFF]
        mut_fifo = [r for r in fifo_m["rows"] if r["date"] <= LOOKAHEAD_CUTOFF]
        pre_same = all(a["equity"] == b["equity"] and a["return"] == b["return"] for a, b in zip(orig_pre, mut_pre))
        fifo_same = all(a["equity"] == b["equity"] and a["return"] == b["return"] for a, b in zip(orig_fifo, mut_fifo))
        lookahead_ok[cid] = bool(pre_same and fifo_same and len(orig_pre) > 2400)

    # 4. Paired Null-Centered Stationary Block Bootstrap (L=20 primary + L=10, 40) & Holm across 6 candidates
    bil_at26_rets = [r["return"] for r in s26["bil_at"]["rows"]]
    raw_p_l20: Dict[str, float] = {}
    boot_stats: Dict[str, Dict[str, Any]] = {}
    for cid in CANDIDATE_IDS:
        base_key = "Null_70Core_30BIL" if cid.startswith("B") else "Core_v1_2_baseline"
        ex_c = [r["return"] - b for r, b in zip(s26["entries"][cid]["fifo_rows"], bil_at26_rets)]
        ex_b = [r["return"] - b for r, b in zip(s26["entries"][base_key]["fifo_rows"], bil_at26_rets)]
        b20 = paired_null_centered_bootstrap(ex_c, ex_b, b_reps=b_reps, block_l=20, seed=BOOTSTRAP_SEED)
        b10 = paired_null_centered_bootstrap(ex_c, ex_b, b_reps=b_reps, block_l=10, seed=BOOTSTRAP_SEED)
        b40 = paired_null_centered_bootstrap(ex_c, ex_b, b_reps=b_reps, block_l=40, seed=BOOTSTRAP_SEED)
        raw_p_l20[cid] = b20["p_null_centered"]
        boot_stats[cid] = {
            "vs_baseline_L20": b20,
            "vs_baseline_L10": b10,
            "vs_baseline_L40": b40,
            "dsr_at26_ex_n96": daily_dsr(ex_c, n_trials=N_CUM_TOTAL),
        }
        if cid == "A3_combined_macro_overlay_21d":
            ex_ctrl1 = [r["return"] - b for r, b in zip(s26["entries"]["Ctrl1_Core_21d_esc"]["fifo_rows"], bil_at26_rets)]
            boot_stats[cid]["vs_ctrl1_L20"] = paired_null_centered_bootstrap(ex_c, ex_ctrl1, b_reps=b_reps, block_l=20, seed=BOOTSTRAP_SEED)
    holm_p = holm_bonferroni(raw_p_l20)

    # 5. Strictly Mechanical G1-G7 Gate Evaluation for All 6 Candidates
    m6040_26 = s26["m6040_fifo"]
    gate_eval: Dict[str, Dict[str, Any]] = {}
    for cid in CANDIDATE_IDS:
        is_b = cid.startswith("B")
        base_key = "Null_70Core_30BIL" if is_b else "Core_v1_2_baseline"
        e8, b8 = s8["entries"][cid], s8["entries"][base_key]
        e26, b26 = s26["entries"][cid], s26["entries"][base_key]
        en8, bn8 = nt8["entries"][cid], nt8["entries"][base_key]
        en26, bn26 = nt26["entries"][cid], nt26["entries"][base_key]

        # G1: beats baseline on ExSR AND net CAGR at 8bp & 26bp, pre-tax & after-tax (FIFO + MA); A3 also beats Ctrl1
        def _beats_all(cand: Dict[str, Any], base: Dict[str, Any]) -> bool:
            return (
                cand["pre"]["ex_sr"] > base["pre"]["ex_sr"]
                and cand["pre"]["cagr_pct"] > base["pre"]["cagr_pct"]
                and cand["fifo"]["ex_sr"] > base["fifo"]["ex_sr"]
                and cand["fifo"]["cagr_pct"] > base["fifo"]["cagr_pct"]
                and cand["ma"]["ex_sr"] > base["ma"]["ex_sr"]
                and cand["ma"]["cagr_pct"] > base["ma"]["cagr_pct"]
            )

        g1 = _beats_all(e8, b8) and _beats_all(e26, b26)
        if cid == "A3_combined_macro_overlay_21d":
            g1 = g1 and _beats_all(e8, s8["entries"]["Ctrl1_Core_21d_esc"]) and _beats_all(e26, s26["entries"]["Ctrl1_Core_21d_esc"])

        # G2: Holm p < 0.05 (L=20) + L=10/40 p_raw < 0.10 + after-tax Ex-Return DSR(N=96) >= 0.95 (+ A3 vs Ctrl1 p<0.05)
        bs = boot_stats[cid]
        g2 = (
            bs["vs_baseline_L20"]["delta_obs"] > 0.0
            and holm_p[cid] < 0.05
            and bs["vs_baseline_L10"]["p_null_centered"] < 0.10
            and bs["vs_baseline_L40"]["p_null_centered"] < 0.10
            and bs["dsr_at26_ex_n96"] >= 0.95
        )
        if cid == "A3_combined_macro_overlay_21d":
            g2 = g2 and (bs["vs_ctrl1_L20"]["delta_obs"] > 0.0) and (bs["vs_ctrl1_L20"]["p_null_centered"] < 0.05)

        # G3: Walk-Forward H1 & H2 on continuous causal FIFO 26bp Excess Sharpe
        h1_c = slice_excess_sharpe(e26["fifo_rows"], s26["bil_at"]["rows"], PRIMARY_START, H1_END)
        h1_b = slice_excess_sharpe(b26["fifo_rows"], s26["bil_at"]["rows"], PRIMARY_START, H1_END)
        h2_c = slice_excess_sharpe(e26["fifo_rows"], s26["bil_at"]["rows"], H2_START, PRIMARY_END)
        h2_b = slice_excess_sharpe(b26["fifo_rows"], s26["bil_at"]["rows"], H2_START, PRIMARY_END)
        h1_zero_trig = e26["signal_trigger_counts"]["h1"] == 0
        g3 = ((h1_c >= h1_b) if h1_zero_trig else (h1_c > h1_b)) and (h2_c > h2_b)
        if cid == "A3_combined_macro_overlay_21d":
            h1_ctrl = slice_excess_sharpe(s26["entries"]["Ctrl1_Core_21d_esc"]["fifo_rows"], s26["bil_at"]["rows"], PRIMARY_START, H1_END)
            h2_ctrl = slice_excess_sharpe(s26["entries"]["Ctrl1_Core_21d_esc"]["fifo_rows"], s26["bil_at"]["rows"], H2_START, PRIMARY_END)
            g3 = g3 and (h1_c > h1_ctrl) and (h2_c > h2_ctrl)

        # G4: Non-Tech beats baseline on 8bp & 26bp FIFO ExSR + 60/40 hurdle
        nt_ok = (en8["fifo"]["ex_sr"] > bn8["fifo"]["ex_sr"]) and (en26["fifo"]["ex_sr"] > bn26["fifo"]["ex_sr"])
        vs_6040_ok = (e26["fifo"]["ex_sr"] >= m6040_26["ex_sr"]) or (
            (e26["fifo"]["mdd_pct"] >= m6040_26["mdd_pct"] + 5.0)
            and (e26["fifo"]["ex_sr"] >= m6040_26["ex_sr"] - 0.10)
        )
        g4 = nt_ok and vs_6040_ok

        # G5: Axis B true diversification
        if is_b:
            corr_full = date_aligned_corr(e8["standalone_pre_rows"], s8["entries"]["Core_v1_2_baseline"]["pre_rows"], PRIMARY_START, PRIMARY_END)
            corr_covid = date_aligned_corr(e8["standalone_pre_rows"], s8["entries"]["Core_v1_2_baseline"]["pre_rows"], *CRISIS_WINDOWS["2020_covid"])
            corr_2022 = date_aligned_corr(e8["standalone_pre_rows"], s8["entries"]["Core_v1_2_baseline"]["pre_rows"], *CRISIS_WINDOWS["2022_bear"])
            g5 = (
                corr_full < 0.25
                and corr_covid < 0.40
                and corr_2022 < 0.40
                and e8["standalone_fifo_ex_sr"] > 0.0
                and e26["standalone_fifo_ex_sr"] > 0.0
            )
            g5_detail = {
                "corr_full_8bp": corr_full,
                "corr_covid_8bp": corr_covid,
                "corr_2022_8bp": corr_2022,
                "standalone_fifo_ex_sr_8bp": e8["standalone_fifo_ex_sr"],
                "standalone_fifo_ex_sr_26bp": e26["standalone_fifo_ex_sr"],
            }
        else:
            g5 = True
            g5_detail = {"note": "N/A -> PASS (Axis A)"}

        # G6: MDD (pre & FIFO, 8bp & 26bp) no worse by >0.5%p + HARD brake latency <= 1d + Lookahead PASS
        mdd_ok = (
            e8["pre"]["mdd_pct"] >= b8["pre"]["mdd_pct"] - 0.5
            and e8["fifo"]["mdd_pct"] >= b8["fifo"]["mdd_pct"] - 0.5
            and e26["pre"]["mdd_pct"] >= b26["pre"]["mdd_pct"] - 0.5
            and e26["fifo"]["mdd_pct"] >= b26["fifo"]["mdd_pct"] - 0.5
        )
        brake_ok = True if is_b else (e8["max_hard_brake_latency_td"] <= 1 and e26["max_hard_brake_latency_td"] <= 1)
        g6 = mdd_ok and brake_ok and lookahead_ok[cid]

        # G7: Pipeline parity (Yahoo ^VIX/^VIX3M & FRED VIXCLS CAGR diff < 0.15%p) + +1d lag keeps positive ExSR delta
        yvix_diff = abs(s26_yvix["entries"][cid]["fifo"]["cagr_pct"] - e26["fifo"]["cagr_pct"])
        fvix_diff = abs(s26_fvix["entries"][cid]["fifo"]["cagr_pct"] - e26["fifo"]["cagr_pct"])
        lag1_delta = round(s26_lag1["entries"][cid]["fifo"]["ex_sr"] - s26_lag1["entries"][base_key]["fifo"]["ex_sr"], 4)
        g7 = (yvix_diff < 0.15) and (fvix_diff < 0.15) and (lag1_delta > 0.0)

        gates = {"G1": g1, "G2": g2, "G3": g3, "G4": g4, "G5": g5, "G6": g6, "G7": g7}
        gate_eval[cid] = {
            "gates": gates,
            "passed_count": sum(1 for v in gates.values() if v),
            "all_7_passed": all(gates.values()),
            "h1_zero_triggers_flag": h1_zero_trig,
            "wf_fifo26_exsr": {"H1_cand": h1_c, "H1_base": h1_b, "H2_cand": h2_c, "H2_base": h2_b},
            "holm_p_l20": holm_p[cid],
            "bootstrap": bs,
            "g5_detail": g5_detail,
            "g6_detail": {"mdd_ok": mdd_ok, "brake_ok": brake_ok, "max_hard_latency_td": e26["max_hard_brake_latency_td"], "lookahead_ok": lookahead_ok[cid]},
            "g7_detail": {"yahoo_vix_cagr_diff_pp": round(yvix_diff, 4), "fred_vix_cagr_diff_pp": round(fvix_diff, 4), "lag_plus1_exsr_delta": lag1_delta},
            "crisis_8bp_cum_pct": {k: slice_cum_return_pct(e8["pre_rows"], a, b) for k, (a, b) in CRISIS_WINDOWS.items()},
        }

    # Secondary Exploratory GFC Diagnostic (2007-11-30..2026-12-04, NON-PRIMARY)
    gfc_start_idx = next(i for i, d in enumerate(dates) if d >= GFC_START)
    sig_gfc_vix25 = build_causal_signals(
        dates, bars, snap["cboe_vix"], None, snap["fred_dff"], snap["fred_t10y2y"],
        gfc_start_idx, vix_only_fallback=True,
    )
    gfc_diag: Dict[str, Any] = {}
    gfc_core = run_axis_a_pretax(bars, base_cfg, dates, gfc_start_idx, sig_gfc_vix25, "Core_v1_2_baseline", 8.0)
    gfc_diag["Core_v1_2_baseline"] = {
        "gfc_2008_09_to_2009_03_cum_pct": slice_cum_return_pct(gfc_core["rows"], "2008-09-01", "2009-03-09"),
        "full_19y_cagr_8bp": gfc_core["summary"]["cagr_pct"],
        "full_19y_mdd_8bp": gfc_core["summary"]["mdd_pct"],
    }
    for var in ("A1_vol_credit_overlay_5d", "A2_duration_carry_shield_5d", "A3_combined_macro_overlay_21d", "Ctrl1_Core_21d_esc"):
        r_g = run_axis_a_pretax(bars, base_cfg, dates, gfc_start_idx, sig_gfc_vix25, var, 8.0)
        gfc_diag[var] = {
            "gfc_2008_09_to_2009_03_cum_pct": slice_cum_return_pct(r_g["rows"], "2008-09-01", "2009-03-09"),
            "full_19y_cagr_8bp": r_g["summary"]["cagr_pct"],
            "full_19y_mdd_8bp": r_g["summary"]["mdd_pct"],
        }

    # Compact summary tables (strip raw daily rows for JSON serialization)
    def _compact(suite: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "bil_at_cagr": suite["bil_at"]["cagr_pct"],
            "m6040_fifo": {k: v for k, v in suite["m6040_fifo"].items() if k != "rows"},
            "entries": {
                k: {
                    "pre": v["pre"],
                    "fifo": v["fifo"],
                    "ma": v["ma"],
                    "triggers": v["signal_trigger_counts"],
                }
                for k, v in suite["entries"].items()
            },
        }

    passed_candidates = [cid for cid in CANDIDATE_IDS if gate_eval[cid]["all_7_passed"]]
    trial_passed = len(passed_candidates) > 0

    return {
        "study_id": "c2_macro_credit_vol_regime",
        "sealed_trial": 24,
        "result_trial": 25,
        "spec_sha256_lf": hashlib.sha256(spec_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "spec_sha256_raw": hashlib.sha256(spec_path.read_bytes()).hexdigest(),
        "data_bundle_sha256": snap["manifest"]["bundle_sha256"],
        "primary_window": [PRIMARY_START, PRIMARY_END],
        "n_trading_days": len(dates) - start_idx,
        "n_cum_total": N_CUM_TOTAL,
        "parity_checks": parity_checks,
        "lookahead_all_pass": all(lookahead_ok.values()),
        "lookahead_by_config": lookahead_ok,
        "passed_candidates": passed_candidates,
        "trial_passed": trial_passed,
        "mechanical_verdict": "PASS_CANDIDATE_FOUND" if trial_passed else "REJECT_0_OF_6_PASSED",
        "gates_by_candidate": gate_eval,
        "summary_8bp": _compact(s8),
        "summary_26bp": _compact(s26),
        "summary_nontech_8bp": _compact(nt8),
        "summary_nontech_26bp": _compact(nt26),
        "gfc_2008_diagnostic_vix25_only": gfc_diag,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run C-2 Trial #24 pre-registered macro/credit/vol study")
    ap.add_argument("--out-json", type=str, default="", help="Optional path to save full JSON summary")
    ap.add_argument("--bootstrap-b", type=int, default=BOOTSTRAP_B, help="Bootstrap replicates (spec=2000)")
    args = ap.parse_args()

    res = run_full_trial24(b_reps=args.bootstrap_b)
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=" * 84)
    print(f"C-2 TRIAL #24 MECHANICAL VERDICT: {res['mechanical_verdict']} ({len(res['passed_candidates'])}/6 PASS)")
    print(f"Parity max USD diffs: {res['parity_checks']}")
    print(f"Look-ahead all PASS : {res['lookahead_all_pass']}")
    print("=" * 84)
    print(
        f"Benchmarks (26bp FIFO AT): BIL={res['summary_26bp']['bil_at_cagr']:.2f}% | "
        f"60/40={res['summary_26bp']['m6040_fifo']['cagr_pct']:.2f}% (ExSR={res['summary_26bp']['m6040_fifo']['ex_sr']:.3f}, MDD={res['summary_26bp']['m6040_fifo']['mdd_pct']:.2f}%)"
    )
    print("-" * 84)
    for k in ("Core_v1_2_baseline", "Ctrl1_Core_21d_esc", "Ctrl2_A2_TLT_to_BIL_5d", "Null_70Core_30BIL") + tuple(CANDIDATE_IDS):
        e8 = res["summary_8bp"]["entries"][k]
        e26 = res["summary_26bp"]["entries"][k]
        nt26 = res["summary_nontech_26bp"]["entries"][k]
        g_str = ""
        if k in res["gates_by_candidate"]:
            ge = res["gates_by_candidate"][k]
            flags = "".join(g if ok else "." for g, ok in ge["gates"].items())
            g_str = (
                f" | {ge['passed_count']}/7 [{flags}] "
                f"p_holm={ge['holm_p_l20']:.3f} DSR96={ge['bootstrap']['dsr_at26_ex_n96']:.3f}"
            )
        print(
            f"{k:31s} | 8bpAT {e8['fifo']['cagr_pct']:5.2f}% ExSR {e8['fifo']['ex_sr']:5.3f} "
            f"| 26bpAT {e26['fifo']['cagr_pct']:5.2f}% ExSR {e26['fifo']['ex_sr']:5.3f} MDD {e26['fifo']['mdd_pct']:6.2f}% "
            f"| NT26 ExSR {nt26['fifo']['ex_sr']:5.3f}{g_str}"
        )


if __name__ == "__main__":
    main()
