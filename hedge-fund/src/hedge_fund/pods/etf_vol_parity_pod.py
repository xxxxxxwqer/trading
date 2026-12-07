"""Core US ETF Pods (Zero Survivorship Bias, Low-Turnover, Strictly D-1 Causal).

Includes:
  - ETFVolParityPod : 60-day EWMA inverse-volatility (1/sigma) across SPY/QQQ/TLT/GLD/XLK with AA6 SPY stress throttle.
  - RiskParity3Pod  : 20-day realized-vol inverse-volatility across SPY/TLT/GLD scaled to 10% target annualized vol.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple


def ewma_vol_annualized(closes: List[float], com: float = 60.0, min_periods: int = 20, ann: float = 261.0) -> Optional[float]:
    if len(closes) < min_periods + 1:
        return None
    rets = [(closes[i] / closes[i - 1]) - 1.0 for i in range(1, len(closes)) if closes[i - 1] > 0 and closes[i] > 0]
    if len(rets) < min_periods:
        return None
    alpha = 1.0 / (1.0 + max(1.0, com))
    decay = 1.0 - alpha
    num = den = 0.0
    for r in rets:
        num = decay * num + r * r
        den = decay * den + 1.0
    var = (num / den) if den > 0 else 0.0
    return math.sqrt(ann * var) if var > 1e-12 else None


def realized_vol_annualized(closes: List[float], window: int) -> Optional[float]:
    if len(closes) < window + 1:
        return None
    sl = closes[-(window + 1) :]
    rets = [math.log(sl[i] / sl[i - 1]) for i in range(1, len(sl)) if sl[i] > 0 and sl[i - 1] > 0]
    if len(rets) < max(5, window - 2):
        return None
    m = sum(rets) / len(rets)
    var = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, var))


def classify_spy_regime(spy_closes: List[float]) -> str:
    """AA6 SPY volatility + SMA50 regime classifier using strictly completed D-1 closes."""
    rv20 = realized_vol_annualized(spy_closes, 20)
    rv60 = realized_vol_annualized(spy_closes, 60)
    if rv20 is None:
        return "MID_NEUTRAL"
    sma50 = sum(spy_closes[-50:]) / 50.0 if len(spy_closes) >= 50 else None
    last_c = spy_closes[-1]
    ratio = (rv20 / rv60) if (rv60 and rv60 > 1e-6) else None
    below50 = bool(sma50 and last_c < sma50)
    if rv20 >= 0.28 or (ratio is not None and ratio >= 1.50) or (below50 and rv20 >= 0.22):
        return "HIGH_STRESS"
    if not below50 and rv20 < 0.20 and (ratio is None or ratio < 1.30):
        return "CALM_UP"
    return "MID_NEUTRAL"


class ETFVolParityPod:
    """Core Pod 1: Multi-Asset EWMA Vol-Parity across Equities, Bonds, and Gold."""

    def __init__(
        self,
        tickers: Tuple[str, ...] = ("SPY", "QQQ", "TLT", "GLD", "XLK"),
        equity_tickers: Tuple[str, ...] = ("SPY", "QQQ", "XLK"),
        stress_equity_scale: float = 0.45,
        max_single_weight: float = 0.35,
    ) -> None:
        self.tickers = tickers
        self.equity_tickers = set(equity_tickers)
        self.stress_equity_scale = stress_equity_scale
        self.max_single_weight = max_single_weight

    def compute_targets(self, closes_by_sym: Dict[str, List[float]]) -> Tuple[Dict[str, float], str]:
        regime = classify_spy_regime(closes_by_sym.get("SPY", []))
        inv: Dict[str, float] = {}
        for sym in self.tickers:
            sig = ewma_vol_annualized(closes_by_sym.get(sym, []))
            if sig and sig > 0.02:
                mult = self.stress_equity_scale if (regime == "HIGH_STRESS" and sym in self.equity_tickers) else 1.0
                inv[sym] = mult / sig
        if not inv:
            return {}, regime
        tot = sum(inv.values())
        targets = {s: round(min(self.max_single_weight, (v / tot) * 0.98), 5) for s, v in inv.items()}
        return targets, regime


class RiskParity3Pod:
    """Core Pod 2: Defensive SPY/TLT/GLD 10% Target-Volatility Risk Parity."""

    def __init__(self, tickers: Tuple[str, str, str] = ("SPY", "TLT", "GLD"), target_vol_ann: float = 0.10) -> None:
        self.tickers = tickers
        self.target_vol_ann = target_vol_ann

    def compute_targets(self, closes_by_sym: Dict[str, List[float]]) -> Dict[str, float]:
        vols: Dict[str, float] = {}
        inv: Dict[str, float] = {}
        for sym in self.tickers:
            rv = realized_vol_annualized(closes_by_sym.get(sym, []), 20)
            if rv and rv > 0.02:
                vols[sym] = rv
                inv[sym] = 1.0 / rv
        if len(inv) < len(self.tickers):
            return {}
        tot = sum(inv.values())
        base = {s: v / tot for s, v in inv.items()}
        est_vol = sum(base[s] * vols[s] for s in base)
        scale = min(1.0, self.target_vol_ann / max(est_vol, 0.02))
        return {s: round(base[s] * scale, 5) for s in base}
