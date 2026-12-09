"""Isolated Leveraged Hedge Fund Research Lab (Zero impact on Core v1.2 locked files).

Compares two realistic execution architectures across 3 risk tiers (Conservative 1.5x, Balanced 2.0x, Aggressive 3.0x):
  - Track A (`cash_etf`): 100% cash-account compliant (sum(cash weights) <= 1.0, ZERO margin calls, replicable in Korean brokerages)
    using minimum-decay 1x/2x/3x US Leveraged ETF blending (SSO/QLD/ROM/UBT/UGL & UPRO/TQQQ/TECL/TMF).
  - Track B (`ibkr_margin`): Holds Core 1x ETFs directly with dynamic volatility targeting and deducts realistic daily
    IBKR Pro margin interest = (trailing 63d realized BIL T-Bill yield + 1.50% spread) whenever gross > 1.0x.

Strict quantitative invariants:
  - 100% pure Python stdlib (no numpy/pandas DLL dependencies).
  - Strict D-1 zero look-ahead: all signals, portfolio realized vols, and drawdown checks use ONLY closes < date t;
    rebalances execute at Open[t] using total-return adjusted OHLC ratios.
  - Honest friction modeling: tests both 8bp/side (IBKR / KR promo) and 26bp/side (KR base retail).
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HEDGE_FUND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))

from hedge_fund.data import BarsBySymbol
from hedge_fund.pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod

CORE_UNIVERSE: Tuple[str, ...] = ("SPY", "QQQ", "TLT", "GLD", "XLK")
CASH_SYM = "BIL"

ETF_2X_MAP: Dict[str, str] = {
    "SPY": "SSO",
    "QQQ": "QLD",
    "XLK": "ROM",
    "TLT": "UBT",
    "GLD": "UGL",
}

ETF_3X_MAP: Dict[str, str] = {
    "SPY": "UPRO",
    "QQQ": "TQQQ",
    "XLK": "TECL",
    "TLT": "TMF",
    # UGLD (3x Gold) delisted in 2020 -> zero-survivorship honest cap at 2x Gold (UGL)
    "GLD": "UGL",
}


@dataclass(frozen=True)
class LeverageTierConfig:
    name: str
    label_kr: str
    track: str                 # "cash_etf" | "ibkr_margin" | "baseline_1x"
    target_vol: float          # Annualized target portfolio vol (e.g. 0.10, 0.13, 0.18)
    max_leverage: float        # Hard cap on effective gross exposure (1.5, 2.0, 3.0)
    dd_warn: float             # Drawdown threshold for warn throttle (negative)
    dd_warn_scale: float
    dd_hard: float             # Drawdown threshold for hard throttle (negative)
    dd_hard_scale: float
    no_trade_band: float       # Weight drift tolerance per traded ticker
    cost_bps_per_side: float = 8.0
    margin_spread_ann: float = 0.015   # IBKR Pro ~FedFunds/SOFR + 1.50%
    allow_3x_etfs: bool = False        # Only for Aggressive cash_etf (3x tier)
    enable_dd_throttle: bool = True
    universe: Tuple[str, ...] = CORE_UNIVERSE
    rebalance_every_n_days: int = 5
    cash_sweep_band: float = 0.03


DEFAULT_TIERS: List[LeverageTierConfig] = [
    # Baseline Core v1.2 (1.0x reference)
    LeverageTierConfig(
        name="core_v1_2_baseline_1x",
        label_kr="기존 Core v1.2 (1.0x 기준선)",
        track="baseline_1x",
        target_vol=0.07,
        max_leverage=1.0,
        dd_warn=-0.05,
        dd_warn_scale=0.50,
        dd_hard=-0.10,
        dd_hard_scale=0.25,
        no_trade_band=0.03,
    ),
    # 1. Conservative Boost (1.5x)
    LeverageTierConfig(
        name="cash_etf_conservative_1_5x",
        label_kr="[Track A 현금ETF] 보수적 증폭형 (최대 1.5x)",
        track="cash_etf",
        target_vol=0.10,
        max_leverage=1.50,
        dd_warn=-0.08,
        dd_warn_scale=0.60,
        dd_hard=-0.14,
        dd_hard_scale=0.30,
        no_trade_band=0.04,
        allow_3x_etfs=False,
    ),
    LeverageTierConfig(
        name="ibkr_margin_conservative_1_5x",
        label_kr="[Track B IBKR마진] 보수적 증폭형 (최대 1.5x)",
        track="ibkr_margin",
        target_vol=0.10,
        max_leverage=1.50,
        dd_warn=-0.08,
        dd_warn_scale=0.60,
        dd_hard=-0.14,
        dd_hard_scale=0.30,
        no_trade_band=0.04,
    ),
    # 2. Balanced (2.0x)
    LeverageTierConfig(
        name="cash_etf_balanced_2_0x",
        label_kr="[Track A 현금ETF] 균형형 (최대 2.0x)",
        track="cash_etf",
        target_vol=0.13,
        max_leverage=2.00,
        dd_warn=-0.11,
        dd_warn_scale=0.55,
        dd_hard=-0.18,
        dd_hard_scale=0.25,
        no_trade_band=0.05,
        allow_3x_etfs=False,
    ),
    LeverageTierConfig(
        name="ibkr_margin_balanced_2_0x",
        label_kr="[Track B IBKR마진] 균형형 (최대 2.0x)",
        track="ibkr_margin",
        target_vol=0.13,
        max_leverage=2.00,
        dd_warn=-0.11,
        dd_warn_scale=0.55,
        dd_hard=-0.18,
        dd_hard_scale=0.25,
        no_trade_band=0.05,
    ),
    # 3. Aggressive (3.0x)
    LeverageTierConfig(
        name="cash_etf_aggressive_3_0x",
        label_kr="[Track A 현금ETF] 공격형 (최대 3.0x, 3x ETF 혼합)",
        track="cash_etf",
        target_vol=0.18,
        max_leverage=3.00,
        dd_warn=-0.15,
        dd_warn_scale=0.50,
        dd_hard=-0.24,
        dd_hard_scale=0.25,
        no_trade_band=0.06,
        allow_3x_etfs=True,
    ),
    LeverageTierConfig(
        name="ibkr_margin_aggressive_3_0x",
        label_kr="[Track B IBKR마진] 공격형 (최대 3.0x)",
        track="ibkr_margin",
        target_vol=0.18,
        max_leverage=3.00,
        dd_warn=-0.15,
        dd_warn_scale=0.50,
        dd_hard=-0.24,
        dd_hard_scale=0.25,
        no_trade_band=0.06,
    ),
]


def load_cache_bars(cache_dir: Path, symbols: List[str]) -> BarsBySymbol:
    out: BarsBySymbol = {}
    for sym in symbols:
        p = cache_dir / f"{sym}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing cache file {p}")
        rows = json.loads(p.read_text(encoding="utf-8"))
        out[sym] = {
            r["d"]: {
                "o": float(r["o"]),
                "h": float(r["h"]),
                "l": float(r["l"]),
                "c": float(r["c"]),
                "raw_c": float(r["c"]),
            }
            for r in rows
            if float(r["c"]) > 0
        }
    return out


def build_gfc_backfilled_leveraged_bars(
    bars: BarsBySymbol,
    annual_etf_er: float = 0.0095,
    financing_spread: float = 0.0040,
) -> Tuple[BarsBySymbol, Dict[str, Dict[str, float]]]:
    """Extend leveraged ETF series backward to 2007-09-01 ONLY for dates before real ETF inception,
    using exact daily-reset formula r_kx = k*r_1x - (k-1)*(rf + spread)/252 - er/252,
    AND measure calibration accuracy vs real ETFs on overlapping 2010-2026 dates!
    """
    out: BarsBySymbol = {s: dict(m) for s, m in bars.items()}
    bil = bars[CASH_SYM]
    bil_dates = sorted(bil.keys())
    bil_idx = {d: i for i, d in enumerate(bil_dates)}

    def est_rf_annual(d: str) -> float:
        i = bil_idx.get(d, -1)
        if i < 21:
            return 0.02
        c0 = bil[bil_dates[max(0, i - 63)]]["c"]
        c1 = bil[bil_dates[i - 1]]["c"]
        n = i - 1 - max(0, i - 63)
        if c0 <= 0 or n <= 0:
            return 0.02
        return max(0.0, min(0.10, ((c1 / c0) ** (252.0 / n)) - 1.0))

    specs: List[Tuple[str, str, float]] = [
        (u, lev, 2.0) for u, lev in ETF_2X_MAP.items()
    ] + [
        (u, lev, 3.0) for u, lev in ETF_3X_MAP.items() if lev != "UGL"
    ]

    calibration: Dict[str, Dict[str, float]] = {}
    for under, lev_sym, k in specs:
        u_map = bars[under]
        real_map = bars.get(lev_sym, {})
        u_dates = sorted(set(u_map.keys()) & set(bil.keys()))
        real_dates = sorted(set(real_map.keys()) & set(u_dates))
        if not real_dates:
            continue
        first_real = real_dates[0]

        # 1. Measure proxy accuracy vs real ETF over 2010-06-01..end
        overlap = [d for d in real_dates if d >= "2010-06-01"]
        if len(overlap) > 252:
            real_cagr = ((real_map[overlap[-1]]["c"] / real_map[overlap[0]]["c"]) ** (252.0 / (len(overlap) - 1)) - 1.0) * 100.0
            sim_px = 1.0
            for j in range(1, len(overlap)):
                d0, d1 = overlap[j - 1], overlap[j]
                ru = (u_map[d1]["c"] / u_map[d0]["c"]) - 1.0
                rf = est_rf_annual(d1)
                r_sim = k * ru - (k - 1.0) * (rf + financing_spread) / 252.0 - annual_etf_er / 252.0
                sim_px = max(1e-6, sim_px * (1.0 + r_sim))
            sim_cagr = (sim_px ** (252.0 / (len(overlap) - 1)) - 1.0) * 100.0
            calibration[lev_sym] = {
                "real_cagr_pct": round(real_cagr, 2),
                "proxy_cagr_pct": round(sim_cagr, 2),
                "diff_pp": round(sim_cagr - real_cagr, 2),
                "first_real_date": first_real,
            }

        # 2. Backfill strictly BEFORE first_real so real data is NEVER modified
        merged = dict(real_map)
        pre_dates = [d for d in u_dates if d <= first_real]
        if len(pre_dates) >= 2:
            # Walk backward from first_real close
            next_c = float(real_map[first_real]["c"])
            for j in range(len(pre_dates) - 1, 0, -1):
                d_prev, d_cur = pre_dates[j - 1], pre_dates[j]
                ru_cc = (u_map[d_cur]["c"] / u_map[d_prev]["c"]) - 1.0
                ru_co = (u_map[d_cur]["o"] / u_map[d_prev]["c"]) - 1.0
                rf = est_rf_annual(d_cur)
                drag = (k - 1.0) * (rf + financing_spread) / 252.0 + annual_etf_er / 252.0
                r_cc = max(-0.90, k * ru_cc - drag)
                prev_c = next_c / (1.0 + r_cc)
                r_co = max(-0.85, k * ru_co - drag * 0.5)
                cur_o = prev_c * (1.0 + r_co)
                if d_cur not in merged:
                    merged[d_cur] = {
                        "o": cur_o,
                        "h": max(cur_o, next_c),
                        "l": min(cur_o, next_c),
                        "c": next_c,
                        "raw_c": next_c,
                    }
                if d_prev not in merged:
                    merged[d_prev] = {
                        "o": prev_c,
                        "h": prev_c,
                        "l": prev_c,
                        "c": prev_c,
                        "raw_c": prev_c,
                    }
                next_c = prev_c
        out[lev_sym] = merged

    return out, calibration


def _realized_portfolio_vol_d1(
    bars: BarsBySymbol,
    dates: List[str],
    date_idx: int,
    weights: Dict[str, float],
    window: int,
) -> Optional[float]:
    """Annualized realized volatility of fixed portfolio weights over strictly D-1 returns."""
    if date_idx <= window + 1 or not weights:
        return None
    gross = sum(abs(v) for v in weights.values())
    if gross <= 1e-6:
        return None
    rets: List[float] = []
    start = date_idx - window
    for idx in range(start, date_idx):
        d0 = dates[idx - 1]
        d1 = dates[idx]
        rp = 0.0
        for sym, w in weights.items():
            c0 = bars[sym][d0]["c"]
            c1 = bars[sym][d1]["c"]
            if c0 > 0 and c1 > 0:
                rp += w * ((c1 / c0) - 1.0)
        rets.append(rp)
    if len(rets) < max(10, window - 2):
        return None
    m = sum(rets) / len(rets)
    var = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, var))


def _estimate_tbill_annual_d1(bars: BarsBySymbol, dates: List[str], date_idx: int) -> float:
    """Strictly D-1 trailing 63-trading-day realized annualized yield of BIL."""
    if CASH_SYM not in bars or date_idx < 25:
        return 0.02
    w = min(63, date_idx - 1)
    d0 = dates[date_idx - 1 - w]
    d1 = dates[date_idx - 1]
    c0 = bars[CASH_SYM][d0]["c"]
    c1 = bars[CASH_SYM][d1]["c"]
    if c0 <= 0 or c1 <= 0:
        return 0.02
    ann = ((c1 / c0) ** (252.0 / w)) - 1.0
    return max(0.0, min(0.10, ann))


def _map_effective_to_cash_etf_weights(
    eff_targets: Dict[str, float],
    allow_3x: bool,
) -> Dict[str, float]:
    """Convert desired effective exposures `eff_targets` (sum = G_t <= 2.0 or 3.0)
    into 100% cash-account ETF weights (sum(cash) <= 1.00) with MINIMUM volatility decay:
      - G_t <= 1.0: 100% 1x ETFs (residual cash goes to BIL outside this function).
      - 1.0 < G_t <= 2.0: blend (2 - G_t) in 1x ETFs + (G_t - 1) in 2x ETFs (exact sum = 1.00 cash!).
      - 2.0 < G_t <= 3.0 (allow_3x=True): blend 2x + 3x ETFs (Gold capped at 2x UGL, cash normalized <= 1.00).
    """
    eff_clean = {s: max(0.0, float(v)) for s, v in eff_targets.items() if float(v) > 1e-4}
    g_tot = sum(eff_clean.values())
    if g_tot <= 1e-6:
        return {}
    if g_tot <= 1.0:
        return {s: round(v, 5) for s, v in eff_clean.items()}

    # Shares summing to 1.0
    shares = {s: v / g_tot for s, v in eff_clean.items()}
    cash_w: Dict[str, float] = {}

    if g_tot <= 2.0 or not allow_3x:
        g_clamped = min(2.0, g_tot)
        alpha_2x = g_clamped - 1.0
        alpha_1x = 2.0 - g_clamped
        for s, p in shares.items():
            w1 = alpha_1x * p
            w2 = alpha_2x * p
            if w1 > 1e-4:
                cash_w[s] = cash_w.get(s, 0.0) + w1
            if w2 > 1e-4:
                s2 = ETF_2X_MAP[s]
                cash_w[s2] = cash_w.get(s2, 0.0) + w2
        return {s: round(v, 5) for s, v in cash_w.items() if v > 1e-4}

    # 2.0 < g_tot <= 3.0 with 3x ETFs enabled (Gold has max 2x ETF UGL)
    g_clamped = min(3.0, g_tot)
    alpha_3x = g_clamped - 2.0
    alpha_2x = 3.0 - g_clamped
    for s, p in shares.items():
        if ETF_3X_MAP[s] == ETF_2X_MAP[s]:
            # Gold: put full share p into 2x UGL (gives 2.0*p effective exposure cleanly within 1.0 cash)
            s2 = ETF_2X_MAP[s]
            cash_w[s2] = cash_w.get(s2, 0.0) + p
        else:
            w2 = alpha_2x * p
            w3 = alpha_3x * p
            if w2 > 1e-4:
                s2 = ETF_2X_MAP[s]
                cash_w[s2] = cash_w.get(s2, 0.0) + w2
            if w3 > 1e-4:
                s3 = ETF_3X_MAP[s]
                cash_w[s3] = cash_w.get(s3, 0.0) + w3

    # Safety clamp so sum(cash_w) never exceeds 0.995
    tot_cash = sum(cash_w.values())
    if tot_cash > 0.995:
        sc = 0.995 / tot_cash
        cash_w = {s: v * sc for s, v in cash_w.items()}
    return {s: round(v, 5) for s, v in cash_w.items() if v > 1e-4}


def run_leverage_backtest(
    bars: BarsBySymbol,
    tier: LeverageTierConfig,
    start_date: str = "2010-06-01",
    end_date: Optional[str] = None,
    start_capital: float = 100_000.0,
) -> Dict[str, Any]:
    """Run strictly D-1 causal backtest for a single LeverageTierConfig."""
    universe = list(tier.universe)
    needed_syms = list(universe) + [CASH_SYM]
    if tier.track == "cash_etf":
        for u in universe:
            if ETF_2X_MAP[u] not in needed_syms:
                needed_syms.append(ETF_2X_MAP[u])
            if tier.allow_3x_etfs and ETF_3X_MAP[u] not in needed_syms:
                needed_syms.append(ETF_3X_MAP[u])

    sets = [set(bars.get(s, {}).keys()) for s in needed_syms]
    dates = sorted(set.intersection(*sets))
    if end_date:
        dates = [d for d in dates if d <= end_date]

    start_idx = next((i for i, d in enumerate(dates) if d >= start_date), len(dates))
    start_idx = max(start_idx, 65)
    if start_idx >= len(dates) - 2:
        raise ValueError(f"Insufficient common dates for {tier.name} from {start_date}")

    eq_tickers = tuple(s for s in ("SPY", "QQQ", "XLK") if s in universe)
    pod_etf = ETFVolParityPod(tickers=tuple(universe), equity_tickers=eq_tickers)
    rp3_tickers = tuple(s for s in ("SPY", "TLT", "GLD") if s in universe)
    pod_rp3 = RiskParity3Pod(tickers=rp3_tickers)  # type: ignore[arg-type]

    eq = start_capital
    peak = start_capital
    max_dd = 0.0
    held_w: Dict[str, float] = {}
    last_reb_day: Optional[int] = None
    prev_regime = "MID_NEUTRAL"
    prev_risk_state = "NORMAL"
    cost_rate = tier.cost_bps_per_side * 1e-4

    daily_rets: List[float] = []
    daily_dates: List[str] = []
    equity_curve: List[Tuple[str, float]] = []
    eff_lev_series: List[float] = []
    cash_sum_max = 0.0
    min_margin_equity_ratio = 1.0
    margin_call_days = 0
    total_turnover = 0.0
    total_cost_usd = 0.0
    total_margin_interest_usd = 0.0
    throttle_days = 0
    total_trades = 0

    def effective_leverage_of(w_map: Dict[str, float]) -> float:
        lev = 0.0
        inv_2x = set(ETF_2X_MAP.values())
        inv_3x = set(ETF_3X_MAP.values()) - {"UGL"}
        for s, w in w_map.items():
            if s == CASH_SYM:
                continue
            if s in inv_3x:
                lev += 3.0 * abs(w)
            elif s in inv_2x:
                lev += 2.0 * abs(w)
            else:
                lev += abs(w)
        return lev

    for step_n, idx in enumerate(range(start_idx, len(dates))):
        d = dates[idx]
        d_prev = dates[idx - 1]
        is_inception = step_n == 0

        # 1. Overnight gap Close[d_prev] -> Open[d]
        gap_r = 0.0
        drifted_open: Dict[str, float] = {}
        for sym, w in held_w.items():
            c0 = bars[sym][d_prev]["c"]
            o1 = bars[sym][d]["o"]
            if c0 > 0 and o1 > 0:
                rg = (o1 / c0) - 1.0
                gap_r += w * rg
                drifted_open[sym] = w * (1.0 + rg)
            else:
                drifted_open[sym] = w

        # Check margin maintenance ratio before rebalance (if borrowed > 0)
        denom_open = max(1e-6, 1.0 + gap_r)
        cur_w_open = {s: v / denom_open for s, v in drifted_open.items() if abs(v) > 1e-6}
        eq_open = eq * (1.0 + gap_r)

        # 2. Strictly D-1 signals using completed closes strictly BEFORE date d
        sl_start = max(0, idx - 252)
        sl_dates = dates[sl_start:idx]
        closes_prior = {s: [float(bars[s][x]["c"]) for x in sl_dates] for s in universe}

        w_etf, regime = pod_etf.compute_targets(closes_prior)
        w_rp3 = pod_rp3.compute_targets(closes_prior)

        # Aggregate Core 60/40 unlevered risky target
        w_core_raw: Dict[str, float] = {}
        for s, v in w_etf.items():
            w_core_raw[s] = w_core_raw.get(s, 0.0) + 0.60 * v
        for s, v in w_rp3.items():
            w_core_raw[s] = w_core_raw.get(s, 0.0) + 0.40 * v
        # Enforce 35% base single-asset concentration cap before scaling
        w_core: Dict[str, float] = {s: min(0.35, v) for s, v in w_core_raw.items() if v > 1e-4}
        core_gross = sum(w_core.values())
        if core_gross > 1.0:
            w_core = {s: v / core_gross for s, v in w_core.items()}
            core_gross = 1.0

        # Drawdown state at Open[d] (from D-1 peak & Open[d] equity)
        if eq_open > peak:
            peak = eq_open
        open_dd = (eq_open / peak) - 1.0 if peak > 0 else 0.0
        if not tier.enable_dd_throttle:
            dd_scale, open_risk_state = 1.0, "NORMAL"
        elif open_dd <= tier.dd_hard:
            dd_scale, open_risk_state = tier.dd_hard_scale, "HARD_THROTTLE"
        elif open_dd <= tier.dd_warn:
            dd_scale, open_risk_state = tier.dd_warn_scale, "WARN_THROTTLE"
        else:
            dd_scale, open_risk_state = 1.0, "NORMAL"

        regime_flip = (not is_inception) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        risk_esc = (not is_inception) and (open_risk_state != prev_risk_state)
        cadence_due = is_inception or (last_reb_day is None) or ((step_n - last_reb_day) >= tier.rebalance_every_n_days)
        rebalance_due = cadence_due or regime_flip or risk_esc

        day_cost_usd = 0.0
        if rebalance_due:
            if tier.track == "baseline_1x":
                eff_targets = {s: v * dd_scale for s, v in w_core.items()}
                desired_w = dict(eff_targets)
            else:
                # Dynamic D-1 realized portfolio vol targeting (max of fast 20d & slow 60d vol!)
                vol20 = _realized_portfolio_vol_d1(bars, dates, idx, w_core, 20)
                vol60 = _realized_portfolio_vol_d1(bars, dates, idx, w_core, 60)
                vols = [v for v in (vol20, vol60) if v is not None and v > 0.015]
                port_vol = max(vols) if vols else 0.08
                vol_mult = min(tier.max_leverage / max(core_gross, 0.25), max(0.35, tier.target_vol / port_vol))
                # High-stress regime safety cap: never exceed 1.0x during HIGH_STRESS shock!
                stress_cap = 1.0 if regime == "HIGH_STRESS" else tier.max_leverage
                eff_gross_target = min(stress_cap, tier.max_leverage, core_gross * vol_mult * dd_scale)
                scale_factor = (eff_gross_target / core_gross) if core_gross > 1e-6 else 0.0
                eff_targets = {s: v * scale_factor for s, v in w_core.items()}

                if tier.track == "cash_etf":
                    desired_w = _map_effective_to_cash_etf_weights(eff_targets, allow_3x=tier.allow_3x_etfs)
                else:
                    desired_w = {s: round(v, 5) for s, v in eff_targets.items() if v > 1e-4}

            # Apply Garleanu-Pedersen No-Trade Band per traded risky symbol
            new_w: Dict[str, float] = {}
            all_risky = sorted((set(cur_w_open.keys()) | set(desired_w.keys())) - {CASH_SYM})
            for sym in all_risky:
                cur = cur_w_open.get(sym, 0.0)
                tgt = desired_w.get(sym, 0.0)
                full_exit = abs(cur) > 1e-4 and abs(tgt) <= 1e-4
                fresh_entry = abs(cur) <= 1e-4 and abs(tgt) >= max(0.015, tier.no_trade_band * 0.5)
                exceeds = abs(tgt - cur) > tier.no_trade_band
                eff = tgt if (full_exit or fresh_entry or exceeds or is_inception) else cur
                if abs(eff) > 1e-4:
                    new_w[sym] = round(eff, 5)

            # Enforce hard cap on cash_etf sum <= 0.995 AFTER no-trade band
            risky_sum = sum(abs(v) for v in new_w.values())
            if tier.track in ("cash_etf", "baseline_1x") and risky_sum > 0.995:
                sc = 0.995 / risky_sum
                new_w = {s: round(v * sc, 5) for s, v in new_w.items()}
                risky_sum = sum(abs(v) for v in new_w.values())
            elif tier.track == "ibkr_margin" and risky_sum > tier.max_leverage:
                sc = tier.max_leverage / risky_sum
                new_w = {s: round(v * sc, 5) for s, v in new_w.items()}
                risky_sum = sum(abs(v) for v in new_w.values())

            # BIL cash sweep ONLY when risky_sum < 0.99 (unborrowed idle cash)
            target_idle = max(0.0, 0.99 - risky_sum)
            cur_cash = cur_w_open.get(CASH_SYM, 0.0)
            sweep_chg = (
                abs(target_idle - cur_cash) > tier.cash_sweep_band
                or (cur_cash < 1e-4 and target_idle >= 0.02)
                or target_idle < 0.02
            )
            eff_cash = target_idle if sweep_chg else min(cur_cash, max(0.0, 0.995 - risky_sum))
            if eff_cash >= 0.02:
                new_w[CASH_SYM] = round(eff_cash, 5)

            last_reb_day = step_n
            for sym in sorted(set(cur_w_open.keys()) | set(new_w.keys())):
                dw = new_w.get(sym, 0.0) - cur_w_open.get(sym, 0.0)
                if abs(dw) <= 1e-4:
                    continue
                total_turnover += abs(dw)
                total_trades += 1
                day_cost_usd += abs(dw) * eq_open * cost_rate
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
                end_raw[sym] = w * (1.0 + ri)
            else:
                end_raw[sym] = w

        # 4. Realistic IBKR Margin Borrowing Cost whenever sum(weights) > 1.0 (Track B)
        gross_invested = sum(abs(v) for v in new_w.values())
        borrowed_frac = max(0.0, gross_invested - 1.0)
        margin_ret_drag = 0.0
        if tier.track == "ibkr_margin" and borrowed_frac > 1e-5:
            rf_ann = _estimate_tbill_annual_d1(bars, dates, idx)
            margin_rate_ann = rf_ann + tier.margin_spread_ann
            margin_ret_drag = borrowed_frac * (margin_rate_ann / 252.0)
            total_margin_interest_usd += eq_open * margin_ret_drag

        cost_ret = (day_cost_usd / eq) if eq > 0 else 0.0
        day_ret = (1.0 + gap_r) * (1.0 + intra_r) - 1.0 - cost_ret - margin_ret_drag
        eq_close = max(1.0, eq * (1.0 + day_ret))
        total_cost_usd += day_cost_usd

        if eq_close > peak:
            peak = eq_close
        dd_now = (eq_close / peak) - 1.0
        if dd_now < max_dd:
            max_dd = dd_now

        # Drift closing weights cleanly
        denom_end = max(1e-6, 1.0 + intra_r - margin_ret_drag)
        held_w = {s: v / denom_end for s, v in end_raw.items() if abs(v) > 1e-5}
        end_gross = sum(abs(v) for v in held_w.values())
        if tier.track == "cash_etf":
            cash_sum_max = max(cash_sum_max, end_gross)
        elif tier.track == "ibkr_margin" and end_gross > 1.0:
            eq_ratio = 1.0 / end_gross
            min_margin_equity_ratio = min(min_margin_equity_ratio, eq_ratio)
            if eq_ratio < 0.25:
                margin_call_days += 1

        if open_risk_state != "NORMAL":
            throttle_days += 1

        eq = eq_close
        prev_regime = regime
        prev_risk_state = open_risk_state
        daily_rets.append(day_ret)
        daily_dates.append(d)
        equity_curve.append((d, eq_close))
        eff_lev_series.append(effective_leverage_of(held_w))

    # Summary statistics
    n_days = len(daily_rets)
    years = n_days / 252.0
    cagr = ((eq / start_capital) ** (1.0 / years) - 1.0) * 100.0 if years > 0 else 0.0
    mean_r = sum(daily_rets) / n_days
    std_r = statistics.stdev(daily_rets) if n_days > 1 else 0.0
    ann_vol = std_r * math.sqrt(252.0) * 100.0
    sharpe = (mean_r / std_r) * math.sqrt(252.0) if std_r > 1e-12 else 0.0

    # Excess Sharpe over BIL
    excess_rets: List[float] = []
    for k in range(1, len(daily_dates)):
        d0, d1 = daily_dates[k - 1], daily_dates[k]
        rf_d = (bars[CASH_SYM][d1]["c"] / bars[CASH_SYM][d0]["c"]) - 1.0
        excess_rets.append(daily_rets[k] - rf_d)
    ex_std = statistics.stdev(excess_rets) if len(excess_rets) > 1 else 0.0
    excess_sharpe = ((sum(excess_rets) / len(excess_rets)) / ex_std) * math.sqrt(252.0) if ex_std > 1e-12 else 0.0

    calmar = (cagr / abs(max_dd * 100.0)) if abs(max_dd) > 1e-6 else 0.0

    # Sub-period returns & max drawdowns
    def sub_stats(d_from: str, d_to: str) -> Dict[str, float]:
        sub = [(dt_s, v) for dt_s, v in equity_curve if d_from <= dt_s <= d_to]
        if len(sub) < 20:
            return {"ret_pct": 0.0, "cagr_pct": 0.0, "mdd_pct": 0.0}
        ret = ((sub[-1][1] / sub[0][1]) - 1.0) * 100.0
        yrs = len(sub) / 252.0
        cg = ((sub[-1][1] / sub[0][1]) ** (1.0 / yrs) - 1.0) * 100.0 if yrs > 0 else 0.0
        pk = sub[0][1]
        mdd_s = 0.0
        for _, v in sub:
            if v > pk:
                pk = v
            dd_s = (v / pk) - 1.0
            if dd_s < mdd_s:
                mdd_s = dd_s
        return {"ret_pct": round(ret, 1), "cagr_pct": round(cg, 2), "mdd_pct": round(mdd_s * 100.0, 2)}

    return {
        "name": tier.name,
        "label_kr": tier.label_kr,
        "track": tier.track,
        "cost_bps": tier.cost_bps_per_side,
        "start_date": daily_dates[0],
        "end_date": daily_dates[-1],
        "trading_days": n_days,
        "years": round(years, 2),
        "end_equity_usd": round(eq, 2),
        "cagr_pct": round(cagr, 2),
        "ann_vol_pct": round(ann_vol, 2),
        "sharpe": round(sharpe, 2),
        "excess_sharpe": round(excess_sharpe, 2),
        "mdd_pct": round(max_dd * 100.0, 2),
        "calmar": round(calmar, 2),
        "avg_eff_leverage": round(sum(eff_lev_series) / len(eff_lev_series), 2),
        "max_eff_leverage": round(max(eff_lev_series), 2),
        "avg_annual_turnover_x": round(total_turnover / years, 2),
        "total_trades": total_trades,
        "total_cost_usd": round(total_cost_usd, 2),
        "total_margin_interest_usd": round(total_margin_interest_usd, 2),
        "throttle_pct_days": round(100.0 * throttle_days / n_days, 1),
        "max_cash_used": round(cash_sum_max, 4),
        "min_margin_equity_ratio": round(min_margin_equity_ratio, 3),
        "margin_call_days": margin_call_days,
        "sub_2008_gfc": sub_stats("2008-01-01", "2009-03-31"),
        "sub_2010_2021_zirp": sub_stats("2010-06-01", "2021-12-31"),
        "sub_2020_covid": sub_stats("2020-02-01", "2020-05-31"),
        "sub_2022_shock": sub_stats("2022-01-01", "2022-12-31"),
        "sub_2022_2026_highrate": sub_stats("2022-01-01", "2026-12-31"),
    }
