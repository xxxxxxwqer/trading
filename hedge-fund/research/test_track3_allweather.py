"""Unit tests for Track #3 All-Weather Multi-Strategy Alpha (Zero Look-Ahead, Reg T cap, borrow/margin drag)."""
from __future__ import annotations

import copy
import sys
import unittest
from dataclasses import replace
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH_DIR))

from track3_allweather_alpha import (
    ALL_SECTORS,
    CASH_SYM,
    GLOBAL_EQ,
    INVERSE_MAP,
    MACRO_TSMOM_SYMS,
    Track3Spec,
    load_bars,
    run_track3_backtest,
)

CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)


class TestTrack3AllWeatherAlpha(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        syms = sorted(set(ALL_SECTORS) | set(GLOBAL_EQ) | set(MACRO_TSMOM_SYMS) | {CASH_SYM} | set(INVERSE_MAP.values()))
        cls.bars = load_bars(CACHE_DIR, syms)

    def test_zero_lookahead_future_mutation_cash_and_longshort(self) -> None:
        cutoff = "2020-03-16"
        mut = copy.deepcopy(self.bars)
        for sym, dmap in mut.items():
            for d in list(dmap.keys()):
                if d > cutoff:
                    dmap[d]["o"] *= 2.5
                    dmap[d]["c"] *= 2.5

        specs = [
            Track3Spec("t_cash", "Cash", "blend_cash", target_vol=0.0, max_gross=1.0, allow_direct_short=False),
            Track3Spec("t_ls", "LS", "blend_ls", target_vol=0.13, max_gross=1.85, allow_direct_short=True),
        ]
        for sp in specs:
            r1 = run_track3_backtest(self.bars, sp, start_date="2018-01-02", end_date=cutoff)
            r2 = run_track3_backtest(mut, sp, start_date="2018-01-02", end_date=cutoff)
            self.assertEqual(r1["end_equity_usd"], r2["end_equity_usd"], f"Look-ahead leak in {sp.name}")
            self.assertEqual(r1["total_trades"], r2["total_trades"], f"Trade leak in {sp.name}")

    def test_regt_strict_compliance_and_cost_monotonicity(self) -> None:
        sp_cash = Track3Spec("t_cash", "Cash", "blend_cash", target_vol=0.0, max_gross=1.0, allow_direct_short=False)
        rc = run_track3_backtest(self.bars, sp_cash, start_date="2015-01-02", end_date="2026-12-04")
        self.assertLessEqual(rc["max_gross"], 1.05)
        self.assertEqual(rc["total_margin_int_usd"], 0.0)
        self.assertEqual(rc["total_short_fee_usd"], 0.0)
        self.assertEqual(rc["regt_violations_gt2x"], 0)

        sp_ls = Track3Spec("t_ls", "LS", "blend_ls", target_vol=0.13, max_gross=1.85, allow_direct_short=True)
        r_base = run_track3_backtest(self.bars, sp_ls, start_date="2015-01-02", end_date="2026-12-04")
        self.assertEqual(r_base["regt_violations_gt2x"], 0)
        self.assertGreaterEqual(r_base["min_eq_ratio"], 0.50)
        self.assertGreater(r_base["total_short_fee_usd"], 100.0)

        r_hi_fee = run_track3_backtest(self.bars, replace(sp_ls, cost_bps_per_side=26.0), start_date="2015-01-02", end_date="2026-12-04")
        self.assertLess(r_hi_fee["end_equity_usd"], r_base["end_equity_usd"])


if __name__ == "__main__":
    unittest.main()
