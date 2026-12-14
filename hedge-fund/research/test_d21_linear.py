"""Unit tests for isolated production-parity d21-linear research harness."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
HEDGE_FUND_ROOT = RESEARCH_DIR.parent
sys.path.insert(0, str(HEDGE_FUND_ROOT / "src"))
sys.path.insert(0, str(RESEARCH_DIR))
sys.path.insert(0, str(HEDGE_FUND_ROOT / "tests"))

from d21_linear_v1_2_candidate import (
    compute_dd_scale,
    daily_dsr,
    kr_after_tax_series,
    precompute_d1_signals,
    run_production_parity_variant,
)
from hedge_fund.engine import common_trading_dates
from hedge_fund.leveraged_engine import load_leveraged_config, required_leveraged_symbols, run_leveraged_suite_backtest
from test_leveraged_fund import make_synthetic_leveraged_bars


class TestD21LinearResearch(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_leveraged_config(HEDGE_FUND_ROOT / "leveraged_config.json")

    def test_v1_1_baseline_matches_locked_production_engine_exactly(self) -> None:
        bars = make_synthetic_leveraged_bars(130)
        dates = common_trading_dates(bars, required_leveraged_symbols(self.cfg))
        start_idx = 70
        sigs = precompute_d1_signals(bars, dates, start_idx, list(self.cfg["universe"]), str(self.cfg["cash_sweep_symbol"]))
        res_harness = run_production_parity_variant(bars, self.cfg, dates, sigs, mode="v1_1_baseline")
        res_prod = run_leveraged_suite_backtest(bars, self.cfg, start_date=dates[start_idx])
        for sid in res_prod:
            self.assertEqual(res_harness[sid]["cagr_pct"], res_prod[sid]["cagr_pct"], sid)
            self.assertEqual(res_harness[sid]["mdd_pct"], res_prod[sid]["mdd_pct"], sid)

    def test_continuous_linear_dd_scale_boundaries(self) -> None:
        s_ok, st_ok = compute_dd_scale(-0.05, -0.11, 0.55, -0.18, 0.25, "linear")
        self.assertEqual((s_ok, st_ok), (1.0, "NORMAL"))
        s_warn, _ = compute_dd_scale(-0.11, -0.11, 0.55, -0.18, 0.25, "linear")
        self.assertAlmostEqual(s_warn, 1.0, places=6)
        s_mid, _ = compute_dd_scale(-0.145, -0.11, 0.55, -0.18, 0.25, "linear")
        self.assertAlmostEqual(s_mid, 0.625, places=6)
        s_hard, st_hard = compute_dd_scale(-0.18, -0.11, 0.55, -0.18, 0.25, "linear")
        self.assertEqual((s_hard, st_hard), (0.25, "HARD_THROTTLE"))
        s_deep, _ = compute_dd_scale(-0.30, -0.11, 0.55, -0.18, 0.25, "linear")
        self.assertEqual(s_deep, 0.25)

    def test_d21_linear_zero_lookahead_future_mutation(self) -> None:
        bars_a = make_synthetic_leveraged_bars(120)
        bars_b = copy.deepcopy(bars_a)
        dates = common_trading_dates(bars_a, required_leveraged_symbols(self.cfg))
        cut = 100
        for sym in bars_b:
            for d in dates[cut:]:
                bars_b[sym][d]["o"] *= 2.5
                bars_b[sym][d]["c"] *= 2.5
                bars_b[sym][d]["h"] *= 2.5
                bars_b[sym][d]["l"] *= 2.5
        s_a = precompute_d1_signals(bars_a, dates[:cut], 70, list(self.cfg["universe"]), str(self.cfg["cash_sweep_symbol"]))
        s_b = precompute_d1_signals(bars_b, dates[:cut], 70, list(self.cfg["universe"]), str(self.cfg["cash_sweep_symbol"]))
        r_a = run_production_parity_variant(bars_a, self.cfg, dates[:cut], s_a, mode="d21_linear_pure")
        r_b = run_production_parity_variant(bars_b, self.cfg, dates[:cut], s_b, mode="d21_linear_pure")
        for sid in r_a:
            self.assertEqual(r_a[sid]["rows"], r_b[sid]["rows"], sid)

    def test_daily_dsr_and_kr_after_tax_sanity(self) -> None:
        # Synthetic SR_ann ~ 1.0 over 4155 days, N=31 trials -> DSR must exceed 0.95
        rets = [0.0004 + (0.0063 if i % 2 == 0 else -0.0063) for i in range(4155)]
        self.assertGreater(daily_dsr(rets, n_trials=31), 0.95)
        # Moving-average realized CGT: buy 100 @ 100, buy 100 @ 200 (avg=150), sell 100 @ 250 -> gain $10,000
        rows = [
            {"date": "2024-01-02", "equity": 100_000.0, "return": 0.0, "dd": 0.0, "bil_usd": 0.0, "bil_c": 91.0},
            {"date": "2024-12-31", "equity": 110_000.0, "return": 0.10, "dd": 0.0, "bil_usd": 0.0, "bil_c": 91.0},
        ]
        trades = [
            {"date": "2024-01-02", "symbol": "SPY", "side": "BUY", "shares": 100.0, "price": 100.0, "fee": 0.0},
            {"date": "2024-06-03", "symbol": "SPY", "side": "BUY", "shares": 100.0, "price": 200.0, "fee": 0.0},
            {"date": "2024-12-31", "symbol": "SPY", "side": "SELL", "shares": 100.0, "price": 250.0, "fee": 0.0},
        ]
        at = kr_after_tax_series(rows, trades)
        # Deduction = 2.5M / 1300 = $1923.0769; taxable = 10000 - 1923.0769 = $8076.9231; tax = 22% = $1776.9231
        self.assertAlmostEqual(at["rows"][-1]["equity"], 110_000.0 - 1776.9231, places=1)


if __name__ == "__main__":
    unittest.main()
