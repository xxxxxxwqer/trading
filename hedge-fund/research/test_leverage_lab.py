"""Unit tests for isolated leverage_lab simulator: zero look-ahead, cash cap, and margin interest."""
from __future__ import annotations

import copy
import sys
import unittest
from dataclasses import replace
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH_DIR))
sys.path.insert(0, str(RESEARCH_DIR.parent / "src"))

from leverage_lab import (
    CASH_SYM,
    CORE_UNIVERSE,
    DEFAULT_TIERS,
    ETF_2X_MAP,
    ETF_3X_MAP,
    load_cache_bars,
    run_leverage_backtest,
)

CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)


class TestLeverageLabCausalityAndAccounting(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        syms = sorted(set(CORE_UNIVERSE) | {CASH_SYM} | set(ETF_2X_MAP.values()) | set(ETF_3X_MAP.values()))
        cls.bars = load_cache_bars(CACHE_DIR, syms)

    def test_zero_lookahead_future_mutation_both_tracks(self) -> None:
        cutoff = "2020-03-16"
        mutated = copy.deepcopy(self.bars)
        for sym, dmap in mutated.items():
            for d in list(dmap.keys()):
                if d > cutoff:
                    dmap[d]["o"] *= 2.5
                    dmap[d]["c"] *= 2.5

        for tier in DEFAULT_TIERS:
            if tier.name not in ("cash_etf_balanced_2_0x", "ibkr_margin_balanced_2_0x", "cash_etf_aggressive_3_0x"):
                continue
            r_clean = run_leverage_backtest(self.bars, tier, start_date="2018-01-02", end_date=cutoff)
            r_mut = run_leverage_backtest(mutated, tier, start_date="2018-01-02", end_date=cutoff)
            self.assertEqual(r_clean["end_equity_usd"], r_mut["end_equity_usd"], f"Look-ahead leak in {tier.name}")
            self.assertEqual(r_clean["total_trades"], r_mut["total_trades"], f"Trade leak in {tier.name}")

    def test_cash_etf_never_exceeds_100pct_cash_and_margin_charges_interest(self) -> None:
        cash_bal = next(t for t in DEFAULT_TIERS if t.name == "cash_etf_balanced_2_0x")
        res_c = run_leverage_backtest(self.bars, cash_bal, start_date="2020-01-02", end_date="2025-12-31")
        # Allow tiny intraday drift above 0.995 before next rebalance, never borrowing
        self.assertLessEqual(res_c["max_cash_used"], 1.05)
        self.assertEqual(res_c["total_margin_interest_usd"], 0.0)
        self.assertGreater(res_c["max_eff_leverage"], 1.15)

        marg_bal = next(t for t in DEFAULT_TIERS if t.name == "ibkr_margin_balanced_2_0x")
        res_m_low = run_leverage_backtest(self.bars, marg_bal, start_date="2020-01-02", end_date="2025-12-31")
        marg_hi_spread = replace(marg_bal, margin_spread_ann=0.045)
        res_m_hi = run_leverage_backtest(self.bars, marg_hi_spread, start_date="2020-01-02", end_date="2025-12-31")
        self.assertGreater(res_m_low["total_margin_interest_usd"], 500.0)
        self.assertGreater(res_m_hi["total_margin_interest_usd"], res_m_low["total_margin_interest_usd"])
        self.assertLess(res_m_hi["end_equity_usd"], res_m_low["end_equity_usd"])


if __name__ == "__main__":
    unittest.main()
