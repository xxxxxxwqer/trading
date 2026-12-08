"""Unit tests for the Stage-2 Mechanical Quant Audit Gate and Satellite Trial Logger."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hedge_fund.audit import (
    check_config_guardrails,
    check_locks,
    evaluate_satellite_gate,
    scan_code_safety_and_lookahead,
)
from hedge_fund.engine import load_config


class TestAuditGate(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_config(ROOT / "config.json")

    def test_live_config_and_locks_pass_guardrails(self) -> None:
        res_cfg = check_config_guardrails(self.cfg)
        self.assertTrue(res_cfg.passed, res_cfg.detail)

        res_scan = scan_code_safety_and_lookahead(ROOT)
        self.assertTrue(res_scan.passed, res_scan.detail)

        res_lock = check_locks(ROOT / "state" / "fund_state.json", ROOT)
        self.assertTrue(res_lock.passed, res_lock.detail)

    def test_immutable_git_tag_lock_catches_simultaneous_code_and_state_tamper(self) -> None:
        # Even when state matches current files, a mismatch against the immutable git tag MUST FAIL
        fake_tag_hashes = {
            "config.json": "0000000000000000",
            "src/hedge_fund/engine.py": "0000000000000000",
            "src/hedge_fund/pods/cio_risk_allocator.py": "0000000000000000",
            "src/hedge_fund/pods/etf_vol_parity_pod.py": "0000000000000000",
        }
        res = check_locks(ROOT / "state" / "fund_state.json", ROOT, expected_tag_hashes=fake_tag_hashes)
        self.assertFalse(res.passed)
        self.assertIn("immutable git tag", res.detail)

    def test_guardrails_reject_research_pod_with_budget_or_zero_cost(self) -> None:
        bad1 = copy.deepcopy(self.cfg)
        bad1["pods"]["pod_fx_futures_trend"]["budget"] = 0.20
        self.assertFalse(check_config_guardrails(bad1).passed)

        bad2 = copy.deepcopy(self.cfg)
        bad2["cost_bps_per_side"] = 0.0
        self.assertFalse(check_config_guardrails(bad2).passed)

        bad3 = copy.deepcopy(self.cfg)
        bad3["pods"]["pod_etf_vol_parity"]["budget"] = 0.80  # 0.80 + 0.40 = 1.20 > 1.0
        self.assertFalse(check_config_guardrails(bad3).passed)

    def test_static_scan_catches_negative_shift_and_live_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "src").mkdir()
            (p / "src" / "leaky.py").write_text("x = df['close'].shift(-1)\n", encoding="utf-8")
            res = scan_code_safety_and_lookahead(p)
            self.assertFalse(res.passed)
            self.assertIn("shift(-k)", res.detail)

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "src").mkdir()
            (p / "src" / "danger.py").write_text('URL = "https://api.alpaca.markets/v2"\n', encoding="utf-8")
            res = scan_code_safety_and_lookahead(p)
            self.assertFalse(res.passed)
            self.assertIn("Non-paper", res.detail)

    def test_satellite_gate_rejects_weak_and_approves_accretive_trial(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tlog = Path(tmp) / "trials.jsonl"

            # Weak satellite (like our initial Yahoo 0.14 trial) -> MUST FAIL
            fail_res = evaluate_satellite_gate(
                trial_name="fx_v1_yahoo",
                sat_sharpe=0.14,
                core_sharpe=1.03,
                blended_sharpe=0.94,
                sat_mdd_pct=-29.0,
                turnover_x=13.3,
                trading_days=5516,
                record_trial=True,
                trials_path=tlog,
            )
            self.assertFalse(fail_res.passed)
            self.assertEqual(fail_res.total_trials_logged, 1)

            # Strong low-correlation satellite improving blended Sharpe -> MUST PASS
            pass_res = evaluate_satellite_gate(
                trial_name="fx_v2_qc_carry_tsmom",
                sat_sharpe=0.68,
                core_sharpe=0.95,
                blended_sharpe=1.06,
                sat_mdd_pct=-14.5,
                turnover_x=6.8,
                trading_days=2500,
                record_trial=True,
                trials_path=tlog,
            )
            self.assertTrue(pass_res.passed)
            self.assertEqual(pass_res.total_trials_logged, 2)

            lines = [json.loads(x) for x in tlog.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(lines), 2)
            self.assertFalse(lines[0]["passed"])
            self.assertTrue(lines[1]["passed"])


if __name__ == "__main__":
    unittest.main()
