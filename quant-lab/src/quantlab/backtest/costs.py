"""Transaction cost model, charged on every change of position.

cost per unit of traded notional (fraction) at bar t:
    commission_per_share / price_t           (e.g. $0.0035 per share)
  + slippage_bps / 1e4                         (half spread + adverse fill, in basis points)
  + impact_coef * sigma_daily * sqrt(participation)   (square-root impact; off by default)

Worked example, SPY at $600, 1x notional, one-way:
  commission 0.0035/600 = 0.06 bp ; realistic half spread+slippage ~ 0.1-0.2 bp
  -> real-world ~0.2 bp. The DEFAULT here is 1.0 bp of slippage: deliberately conservative,
     because free IEX data cannot show true spreads and minute bars hide intrabar path.
Small caps: spreads of 5-20 bp are common -> set slippage_bps accordingly.

Korean retail brokers charge a commission proportional to the traded AMOUNT instead of per share:
0.25% (25 bp) standard online rate, 0.07% (7 bp) with the common promotional rate (2026).
That is 100-400x the US per-share commission above, so it gets its own term `commission_bps`.
See docs/quant_context.md AF1 (numbers) and G2 (account feasibility check).
The SEC fee on sells (~0.2 bp) is ignored.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd


# One-way commission presets for the account-feasibility check (quant_context G2).
ACCOUNT_PRESETS: dict[str, dict] = {
    "us": {"commission_per_share": 0.0035, "commission_bps": 0.0},      # US broker, per-share
    "kr_event": {"commission_per_share": 0.0, "commission_bps": 7.0},   # Korean broker, promo 0.07%
    "kr_base": {"commission_per_share": 0.0, "commission_bps": 25.0},   # Korean broker, standard 0.25%
}


@dataclass(frozen=True)
class CostModel:
    commission_per_share: float = 0.0035
    slippage_bps: float = 1.0
    commission_bps: float = 0.0          # commission as bp of traded amount (Korean brokers)
    impact_coef: float = 0.0
    capital: float = 100_000.0  # only used by the impact term

    def scaled(self, k: float) -> "CostModel":
        """Multiply every cost component by k (cost stress test: 0x, 1x, 2x, 3x)."""
        return replace(self, commission_per_share=self.commission_per_share * k,
                       slippage_bps=self.slippage_bps * k, commission_bps=self.commission_bps * k,
                       impact_coef=self.impact_coef * k)

    @classmethod
    def for_account(cls, account: str, slippage_bps: float = 1.0, **kw) -> "CostModel":
        """Cost model for a named account preset (see ACCOUNT_PRESETS), keeping the slippage assumption."""
        if account not in ACCOUNT_PRESETS:
            raise ValueError(f"unknown account preset {account!r}; choose from {list(ACCOUNT_PRESETS)}")
        return cls(slippage_bps=slippage_bps, **ACCOUNT_PRESETS[account], **kw)

    def one_way_bps(self, price: float | None = None) -> float:
        """Approximate one-way cost in bp (per-share part needs a price; impact ignored)."""
        per_share = self.commission_per_share / price * 1e4 if (price and self.commission_per_share) else 0.0
        return per_share + self.slippage_bps + self.commission_bps

    def rate(self, price: pd.DataFrame, volume: pd.DataFrame | None = None,
             daily_sigma: pd.DataFrame | None = None, traded: pd.DataFrame | None = None) -> pd.DataFrame:
        """Cost as a fraction of traded notional, same shape as `price`."""
        r = self.commission_per_share / price + (self.slippage_bps + self.commission_bps) / 1e4
        if self.impact_coef and volume is not None and daily_sigma is not None and traded is not None:
            shares = traded.abs() * self.capital / price
            adv = volume.groupby(volume.index.date).transform("sum").replace(0, np.nan)
            r = r + self.impact_coef * daily_sigma * np.sqrt((shares / adv).fillna(0))
        return r
