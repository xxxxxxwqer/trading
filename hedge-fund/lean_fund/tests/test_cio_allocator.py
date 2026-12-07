"""Unit tests for the Central CIO Risk Allocator, Cross-Pod Netting, Drawdown Throttle, and Multi-Asset Pods."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pods.cio_risk_allocator import CIOConfig, CIORiskAllocator
from pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod, classify_spy_regime
from pods.fx_futures_trend_pod import FXFuturesTrendPod


class TestCIORiskAllocator(unittest.TestCase):
    def test_cross_pod_order_netting_saves_turnover(self) -> None:
        cio = CIORiskAllocator(
            CIOConfig(
                pod_budgets={"pod_core": 0.50, "pod_sat": 0.50},
                no_trade_band=0.01,
            )
        )
        # Core longs SPY (+0.40 -> +0.20 portfolio), Satellite shorts SPY (-0.30 -> -0.15 portfolio)
        alloc = cio.allocate(
            pod_targets={"pod_core": {"SPY": 0.40}, "pod_sat": {"SPY": -0.30}},
            current_weights={},
            current_equity=100_000.0,
        )
        self.assertAlmostEqual(alloc.final_weights["SPY"], 0.05, places=4)
        self.assertAlmostEqual(alloc.raw_gross_before_netting, 0.35, places=4)
        self.assertAlmostEqual(alloc.netted_gross, 0.05, places=4)
        self.assertAlmostEqual(alloc.netting_saved_weight, 0.30, places=4)

    def test_drawdown_warn_and_hard_throttle(self) -> None:
        cio = CIORiskAllocator(
            CIOConfig(
                pod_budgets={"pod_core": 1.0},
                dd_warn_threshold=-0.05,
                dd_warn_scale=0.50,
                dd_hard_threshold=-0.10,
                dd_hard_scale=0.25,
                no_trade_band=0.01,
            )
        )
        # Peak = 100k -> Normal
        a0 = cio.allocate({"pod_core": {"SPY": 0.30}}, {}, 100_000.0)
        self.assertEqual(a0.risk_state, "NORMAL")
        self.assertAlmostEqual(a0.final_weights["SPY"], 0.30, places=4)

        # Drawdown -6% -> Warn Throttle (0.50x)
        a1 = cio.allocate({"pod_core": {"SPY": 0.30}}, a0.final_weights, 94_000.0)
        self.assertEqual(a1.risk_state, "WARN_THROTTLE")
        self.assertAlmostEqual(a1.final_weights["SPY"], 0.15, places=4)

        # Drawdown -11% -> Hard Throttle (0.25x)
        a2 = cio.allocate({"pod_core": {"SPY": 0.30}}, a1.final_weights, 89_000.0)
        self.assertEqual(a2.risk_state, "HARD_THROTTLE")
        self.assertAlmostEqual(a2.final_weights["SPY"], 0.075, places=4)

    def test_hard_kill_switch_flattens_to_cash(self) -> None:
        cio = CIORiskAllocator(
            CIOConfig(
                pod_budgets={"pod_core": 1.0},
                dd_hard_threshold=-0.10,
                hard_flatten_on_breach=True,
                no_trade_band=0.03,
            )
        )
        cio.allocate({"pod_core": {"SPY": 0.30}}, {}, 100_000.0)
        killed = cio.allocate({"pod_core": {"SPY": 0.30}}, {"SPY": 0.30}, 89_500.0)
        self.assertEqual(killed.risk_state, "KILL_SWITCH_FLAT")
        self.assertEqual(killed.final_weights, {})
        self.assertAlmostEqual(killed.order_deltas["SPY"], -0.30, places=4)

    def test_no_trade_band_blocks_micro_churn(self) -> None:
        cio = CIORiskAllocator(CIOConfig(pod_budgets={"pod_core": 1.0}, no_trade_band=0.05))
        # Current weight 0.25, target 0.27 (drift 2% <= 5% band) -> ZERO orders!
        alloc = cio.allocate({"pod_core": {"SPY": 0.27}}, {"SPY": 0.25}, 100_000.0)
        self.assertEqual(alloc.order_deltas, {})
        self.assertAlmostEqual(alloc.final_weights["SPY"], 0.25, places=4)

    def test_etf_and_fx_pods_behave_causally_across_regimes(self) -> None:
        # Realistic calm uptrend with ~8% annualized daily volatility -> CALM_UP
        def make_series(base: float, drift: float, amp: float, n: int = 90) -> list[float]:
            vals = [base]
            for i in range(1, n):
                step = drift + (amp if i % 2 == 0 else -amp)
                vals.append(vals[-1] * (1.0 + step))
            return vals

        calm_spy = make_series(100.0, 0.0008, 0.004)
        self.assertEqual(classify_spy_regime(calm_spy), "CALM_UP")

        # Sharp volatile crash -> HIGH_STRESS
        stress_spy = make_series(100.0, 0.0002, 0.004, 60)
        for i in range(30):
            stress_spy.append(stress_spy[-1] * (0.972 if i % 2 == 0 else 1.012))
        self.assertEqual(classify_spy_regime(stress_spy), "HIGH_STRESS")

        pod_etf = ETFVolParityPod()
        pod_rp3 = RiskParity3Pod()
        pod_sat = FXFuturesTrendPod(tickers=("EURUSD", "USDJPY"))

        closes = {
            "SPY": calm_spy,
            "QQQ": make_series(100.0, 0.0012, 0.006),
            "TLT": make_series(100.0, 0.0003, 0.005),
            "GLD": make_series(100.0, 0.0005, 0.005),
            "XLK": make_series(100.0, 0.0014, 0.006),
            "EURUSD": make_series(1.10, -0.0018, 0.003),  # clear downtrend -> SHORT!
            "USDJPY": make_series(140.0, 0.0018, 0.003),  # clear uptrend -> LONG!
        }
        w_etf, reg = pod_etf.compute_targets(closes)
        w_rp3 = pod_rp3.compute_targets(closes)
        w_sat = pod_sat.compute_targets(closes)

        self.assertEqual(reg, "CALM_UP")
        self.assertGreater(sum(w_etf.values()), 0.50)
        self.assertEqual(set(w_rp3.keys()), {"SPY", "TLT", "GLD"})
        self.assertLess(w_sat["EURUSD"], 0.0)   # Short FX downtrend!
        self.assertGreater(w_sat["USDJPY"], 0.0)  # Long FX uptrend!


if __name__ == "__main__":
    unittest.main()
