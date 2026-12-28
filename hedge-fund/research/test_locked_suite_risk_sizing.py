#!/usr/bin/env python3
"""Unit tests for hedge-fund/research/locked_suite_risk_sizing_report.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH_DIR))

import locked_suite_risk_sizing_report as rsr  # noqa: E402


class TestLockedSuiteRiskSizing(unittest.TestCase):
    def test_drawdown_and_underwater_exact(self) -> None:
        # 1.0 -> 1.1 (+10% peak) -> 0.88 (-20% dd, uw=1) -> 0.99 (uw=2) -> 1.10 (recover, uw=0)
        rets = [0.10, -0.20, 0.125, (1.10 / 0.99) - 1.0]
        mdd, uw = rsr.compute_drawdown_and_underwater(rets)
        self.assertAlmostEqual(mdd, -20.0, places=4)
        self.assertEqual(uw, 2)

    def test_bootstrap_deterministic_and_monotonic_quantiles(self) -> None:
        # Synthetic volatile 500-day series
        series = [0.008 if i % 3 != 0 else -0.015 for i in range(500)]
        r1 = rsr.moving_block_bootstrap_risk(series, horizon_days=252, block_len=21, n_draws=300, seed=42)
        r2 = rsr.moving_block_bootstrap_risk(series, horizon_days=252, block_len=21, n_draws=300, seed=42)
        self.assertEqual(r1, r2)
        # Worse tails are more negative: p99 <= p95 <= p50 <= 0
        self.assertLessEqual(r1["p99_worst_mdd_pct"], r1["p95_worst_mdd_pct"])
        self.assertLessEqual(r1["p95_worst_mdd_pct"], r1["p50_mdd_pct"])
        self.assertLessEqual(r1["p50_mdd_pct"], 0.0)
        # Longer tail underwater duration: p95 >= p50 >= 0
        self.assertGreaterEqual(r1["p95_underwater_months"], r1["p50_underwater_months"])
        self.assertGreaterEqual(r1["p50_underwater_months"], 0.0)

    def test_monthly_60_40_zero_return_cost_drag(self) -> None:
        # Flat prices -> only initial 100% entry cost at 10bp = -0.10%
        dates = ["2020-01-02", "2020-01-03", "2020-02-03"]
        flat = {d: {"d": d, "o": 100.0, "h": 100.0, "l": 100.0, "c": 100.0} for d in dates}
        bars = {"SPY": flat, "IEF": flat}
        eqs, rets = rsr.simulate_monthly_60_40(bars, dates, cost_bps_per_side=10.0)
        self.assertAlmostEqual(eqs[-1], 99900.0, places=4)
        self.assertAlmostEqual(rets[0], -0.001, places=6)
        self.assertAlmostEqual(rets[1], 0.0, places=6)
        self.assertAlmostEqual(rets[2], 0.0, places=6)


if __name__ == "__main__":
    unittest.main()
