"""Unit & causality tests for C-2 Trial #24 pre-registered macro/credit/vol study."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import c2_macro_credit_vol_trial24 as c2  # noqa: E402
from hedge_fund.engine import load_config  # noqa: E402


class TestC2Trial24(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.snap = c2.verify_and_load_snapshot()
        cls.bars = cls.snap["bars"]
        cls.divs = cls.snap["divs"]
        cls.base_cfg = load_config()
        common = sorted(set.intersection(*(set(cls.bars[s].keys()) for s in c2.ALL_ETFS)))
        cls.dates = [d for d in common if d <= c2.PRIMARY_END]
        cls.start_idx = next(i for i, d in enumerate(cls.dates) if d >= c2.PRIMARY_START)

    def test_snapshot_manifest_sha256_integrity(self) -> None:
        self.assertEqual(self.snap["manifest"]["file_count"], 18)
        self.assertEqual(len(self.snap["manifest"]["bundle_sha256"]), 64)

    def test_exact_zero_dollar_parity_vs_locked_core_and_zero_signals(self) -> None:
        sig_zero = c2.build_causal_signals(
            self.dates, self.bars, self.snap["cboe_vix"], self.snap["cboe_vix3m"],
            self.snap["fred_dff"], self.snap["fred_t10y2y"], self.start_idx, force_zero_signals=True,
        )
        sig_live = c2.build_causal_signals(
            self.dates, self.bars, self.snap["cboe_vix"], self.snap["cboe_vix3m"],
            self.snap["fred_dff"], self.snap["fred_t10y2y"], self.start_idx, extra_lag_days=0,
        )
        pods = c2.precompute_pod_targets(self.bars, self.dates, self.start_idx, list(c2.CORE_UNIVERSE))
        for bps in (8.0, 26.0):
            pcfg = copy.deepcopy(self.base_cfg)
            pcfg["cost_bps_per_side"] = bps
            pcfg["universe"] = list(c2.CORE_UNIVERSE)
            prod_rows = c2.run_locked_prod_core_rows(self.bars, pcfg, self.dates, self.start_idx)
            prod_map = {r["date"]: r["equity_usd"] for r in prod_rows}
            # Critical regression check: live exogenous signals must NEVER leak into Core_v1_2_baseline!
            res_live = c2.run_axis_a_pretax(self.bars, self.base_cfg, self.dates, self.start_idx, sig_live, "Core_v1_2_baseline", cost_bps=bps, precomputed_pods=pods)
            max_diff_live = max(abs(r["equity"] - prod_map[r["date"]]) for r in res_live["rows"])
            self.assertEqual(max_diff_live, 0.0, f"Core_v1_2_baseline(live_sig)@{bps}bp parity diff={max_diff_live}")
            for variant in ("Core_v1_2_baseline", "A1_vol_credit_overlay_5d", "A2_duration_carry_shield_5d"):
                res = c2.run_axis_a_pretax(self.bars, self.base_cfg, self.dates, self.start_idx, sig_zero, variant, cost_bps=bps, precomputed_pods=pods)
                self.assertEqual(len(res["rows"]), len(prod_rows))
                max_diff = max(abs(r["equity"] - prod_map[r["date"]]) for r in res["rows"])
                self.assertEqual(max_diff, 0.0, f"{variant}@{bps}bp parity diff={max_diff}")

    def test_staleness_cap_triggers_data_stale_halt(self) -> None:
        nyse = [f"2020-01-{d:02d}" for d in range(1, 20)]
        # Missing for 6 consecutive trading days after 2020-01-05 -> must HALT
        stale_series = {"2020-01-01": 15.0, "2020-01-05": 16.0}
        with self.assertRaises(RuntimeError) as ctx:
            c2.align_causal_series(nyse, stale_series, lag_trading_days=1, eval_start_idx=4, max_stale_trading_days=5, series_name="TEST")
        self.assertIn("DATA_STALE_HALT", str(ctx.exception))

        # Gap of exactly 5 trading days -> must PASS
        ok_series = {"2020-01-01": 15.0, "2020-01-06": 16.0, "2020-01-11": 17.0, "2020-01-16": 18.0}
        aligned = c2.align_causal_series(nyse, ok_series, lag_trading_days=1, eval_start_idx=4, max_stale_trading_days=5, series_name="TEST")
        self.assertEqual(aligned[-1], 18.0)

    def test_causal_after_tax_ledger_fifo_vs_ma_and_symmetric_div(self) -> None:
        # Synthetic 4-day 2-year ledger: buy 500sh @ $100, buy 500sh @ $120, receive $2/sh div, sell 500sh @ $140
        synth_bars = {
            "AAA": {
                "2020-12-29": {"raw_o": 100.0, "raw_c": 100.0},
                "2020-12-30": {"raw_o": 120.0, "raw_c": 120.0},
                "2020-12-31": {"raw_o": 140.0, "raw_c": 140.0},
                "2021-01-04": {"raw_o": 140.0, "raw_c": 140.0},
            }
        }
        synth_divs = {"AAA": {"2020-12-31": 2.0}}
        sched = [
            {"date": "2020-12-29", "rebalance_due": True, "target_weights": {"AAA": 0.50}},   # buy 500 @ 100
            {"date": "2020-12-30", "rebalance_due": True, "target_weights": {"AAA": 1.00}},   # buy ~416.67 @ 120
            {"date": "2020-12-31", "rebalance_due": True, "target_weights": {"AAA": 0.50}},   # div + sell ~half @ 140 + EOY tax
            {"date": "2021-01-04", "rebalance_due": False, "target_weights": {"AAA": 0.50}},
        ]
        fifo = c2.run_causal_after_tax_ledger(sched, synth_bars, synth_divs, cost_bps=0.0, cost_basis_method="fifo", apply_taxes=True)
        ma = c2.run_causal_after_tax_ledger(sched, synth_bars, synth_divs, cost_bps=0.0, cost_basis_method="moving_avg", apply_taxes=True)
        # FIFO sells cheaper $100 lot first -> higher realized gain -> strictly higher CGT than moving-avg
        self.assertGreater(fifo["total_cgt_tax_usd"], ma["total_cgt_tax_usd"])
        # Symmetric 15% dividend tax on ~916.67 shares * $2 * 0.15 ≈ $275
        self.assertAlmostEqual(fifo["total_div_tax_usd"], 916.6667 * 2.0 * 0.15, delta=1.0)
        # No tax deducted before year-end (2020-12-30 equity unaffected by 2020-12-31 gain)
        self.assertEqual(fifo["rows"][1]["equity"], ma["rows"][1]["equity"])

    def test_lookahead_future_mutation_pretax_and_aftertax_bit_identical(self) -> None:
        sig_orig = c2.build_causal_signals(
            self.dates, self.bars, self.snap["cboe_vix"], self.snap["cboe_vix3m"],
            self.snap["fred_dff"], self.snap["fred_t10y2y"], self.start_idx,
        )
        mut_bars = copy.deepcopy(self.bars)
        mut_divs = copy.deepcopy(self.divs)
        for s in c2.ALL_ETFS:
            for d, b in mut_bars[s].items():
                if d > c2.LOOKAHEAD_CUTOFF:
                    for k in ("o", "h", "c", "raw_o", "raw_h", "raw_c"):
                        b[k] *= 2.5
                    b["l"] *= 0.3
                    b["raw_l"] *= 0.3
            for d in list(mut_divs[s].keys()):
                if d > c2.LOOKAHEAD_CUTOFF:
                    mut_divs[s][d] *= 2.5
        mut_vix = {d: (v * 3.0 if d > c2.LOOKAHEAD_CUTOFF else v) for d, v in self.snap["cboe_vix"].items()}
        mut_dff = {d: (v + 8.0 if d > c2.LOOKAHEAD_CUTOFF else v) for d, v in self.snap["fred_dff"].items()}
        sig_mut = c2.build_causal_signals(
            self.dates, mut_bars, mut_vix, self.snap["cboe_vix3m"], mut_dff, self.snap["fred_t10y2y"], self.start_idx,
        )

        # Check Axis A (A3) and Axis B (B3) both pre-tax and causal FIFO after-tax
        a3_o = c2.run_axis_a_pretax(self.bars, self.base_cfg, self.dates, self.start_idx, sig_orig, "A3_combined_macro_overlay_21d", 26.0)
        a3_m = c2.run_axis_a_pretax(mut_bars, self.base_cfg, self.dates, self.start_idx, sig_mut, "A3_combined_macro_overlay_21d", 26.0)
        f3_o = c2.run_causal_after_tax_ledger(a3_o["rows"], self.bars, self.divs, 26.0, "fifo", apply_taxes=True)
        f3_m = c2.run_causal_after_tax_ledger(a3_m["rows"], mut_bars, mut_divs, 26.0, "fifo", apply_taxes=True)
        for ro, rm in zip(f3_o["rows"], f3_m["rows"]):
            if ro["date"] <= c2.LOOKAHEAD_CUTOFF:
                self.assertEqual(ro["equity"], rm["equity"], f"A3 FIFO lookahead mismatch on {ro['date']}")

        core_o = c2.run_axis_a_pretax(self.bars, self.base_cfg, self.dates, self.start_idx, sig_orig, "Core_v1_2_baseline", 26.0)
        core_m = c2.run_axis_a_pretax(mut_bars, self.base_cfg, self.dates, self.start_idx, sig_mut, "Core_v1_2_baseline", 26.0)
        b3s_o = c2.run_axis_b_standalone_pretax(self.bars, self.dates, self.start_idx, sig_orig, "B3_multi_fi_risk_parity_21d", 26.0)
        b3s_m = c2.run_axis_b_standalone_pretax(mut_bars, self.dates, self.start_idx, sig_mut, "B3_multi_fi_risk_parity_21d", 26.0)
        b3_o = c2.run_unified_70_30_blend_pretax(self.bars, self.dates, self.start_idx, core_o, b3s_o, 26.0, "B3")
        b3_m = c2.run_unified_70_30_blend_pretax(mut_bars, self.dates, self.start_idx, core_m, b3s_m, 26.0, "B3")
        fb3_o = c2.run_causal_after_tax_ledger(b3_o["rows"], self.bars, self.divs, 26.0, "fifo", apply_taxes=True)
        fb3_m = c2.run_causal_after_tax_ledger(b3_m["rows"], mut_bars, mut_divs, 26.0, "fifo", apply_taxes=True)
        for ro, rm in zip(fb3_o["rows"], fb3_m["rows"]):
            if ro["date"] <= c2.LOOKAHEAD_CUTOFF:
                self.assertEqual(ro["equity"], rm["equity"], f"B3 FIFO lookahead mismatch on {ro['date']}")

    def test_holm_and_bootstrap_sanity(self) -> None:
        adj = c2.holm_bonferroni({"c1": 0.01, "c2": 0.02, "c3": 0.04})
        self.assertEqual(adj["c1"], 0.03)
        self.assertEqual(adj["c2"], 0.04)
        self.assertEqual(adj["c3"], 0.04)
        # Identical series -> delta_obs == 0 -> null-centered p near 0.50 (never < 0.05)
        r = [0.001 * ((i % 5) - 2) for i in range(300)]
        bs = c2.paired_null_centered_bootstrap(r, r, b_reps=200, block_l=10, seed=42)
        self.assertEqual(bs["delta_obs"], 0.0)
        self.assertGreater(bs["p_null_centered"], 0.4)


if __name__ == "__main__":
    unittest.main()
