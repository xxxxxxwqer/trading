"""Satellite FX & Futures Trend Pod (Long & Short, Strictly D-1 Causal).

Exploits multi-week trend persistence across FX Majors (EURUSD, USDJPY, GBPUSD) and
Micro Index/Commodity Futures (MES, MNQ, MGC) using 60-day time-series momentum confirmed
by 50-day SMA alignment and 60-day EWMA inverse-volatility sizing.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from .etf_vol_parity_pod import ewma_vol_annualized


class FXFuturesTrendPod:
    """Long/Short volatility-targeted trend follower across FX & Futures."""

    def __init__(
        self,
        tickers: Tuple[str, ...] = ("EURUSD", "USDJPY", "GBPUSD", "MES", "MNQ", "MGC"),
        mom_lookback: int = 60,
        sma_lookback: int = 50,
        min_mom_abs: float = 0.01,
        target_vol_ann: float = 0.12,
        max_single_weight: float = 0.28,
        max_gross: float = 1.0,
    ) -> None:
        self.tickers = tickers
        self.mom_lookback = mom_lookback
        self.sma_lookback = sma_lookback
        self.min_mom_abs = min_mom_abs
        self.target_vol_ann = target_vol_ann
        self.max_single_weight = max_single_weight
        self.max_gross = max_gross

    def compute_targets(self, closes_by_sym: Dict[str, List[float]]) -> Dict[str, float]:
        n = max(1, len(self.tickers))
        raw: Dict[str, float] = {}
        for sym in self.tickers:
            closes = closes_by_sym.get(sym, [])
            if len(closes) < max(self.mom_lookback + 1, self.sma_lookback):
                continue
            c_last = closes[-1]
            c_prev = closes[-(self.mom_lookback + 1)]
            if c_prev <= 0 or c_last <= 0:
                continue
            r_mom = (c_last / c_prev) - 1.0
            sma = sum(closes[-self.sma_lookback :]) / self.sma_lookback
            sig = ewma_vol_annualized(closes, com=60.0, min_periods=20)
            if sig is None or sig < 0.02:
                continue

            direction = 0.0
            if r_mom > self.min_mom_abs and c_last > sma:
                direction = 1.0
            elif r_mom < -self.min_mom_abs and c_last < sma:
                direction = -1.0

            if direction != 0.0:
                w = direction * min(self.max_single_weight, (self.target_vol_ann / sig) / n * 2.5)
                raw[sym] = w

        gross = sum(abs(v) for v in raw.values())
        if gross > self.max_gross and gross > 1e-9:
            scale = self.max_gross / gross
            raw = {s: v * scale for s, v in raw.items()}

        return {s: round(v, 5) for s, v in raw.items()}
