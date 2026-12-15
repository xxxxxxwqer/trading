#!/usr/bin/env python3
"""Unit tests for scripts/arena_30d_postmortem.py (pre-registered Day-30 seal)."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import arena_30d_postmortem as pm  # noqa: E402


def _make_weekdays(start: date, count: int) -> list[str]:
    out: list[str] = []
    cur = start
    while len(out) < count:
        if cur.weekday() < 5:
            out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


def _make_curve(dates: list[str], daily_rets: list[float], initial: float = 10000.0) -> tuple[list[dict], float]:
    """Build intraday-multi-point equity_curve (2 ticks/day) so EOD collapse is tested."""
    curve: list[dict] = []
    eq = initial
    peak = initial
    for d, r in zip(dates, daily_rets):
        # Intraday midpoint tick (should be ignored in favor of final tick for that date)
        mid_eq = eq * (1.0 + 0.5 * r)
        curve.append(
            {
                "timestamp": f"{d}T11:30:00-05:00",
                "trading_date_et": d,
                "equity": round(mid_eq, 6),
                "cash": round(mid_eq * 0.5, 6),
                "positions_value": round(mid_eq * 0.5, 6),
                "daily_return_pct": round(0.5 * r * 100.0, 4),
                "drawdown_pct": 0.0,
            }
        )
        eq = eq * (1.0 + r)
        peak = max(peak, eq)
        dd = (eq / peak - 1.0) * 100.0
        curve.append(
            {
                "timestamp": f"{d}T16:00:00-05:00",
                "trading_date_et": d,
                "equity": round(eq, 6),
                "cash": round(eq * 0.4, 6),
                "positions_value": round(eq * 0.6, 6),
                "daily_return_pct": round(r * 100.0, 4),
                "drawdown_pct": round(dd, 4),
            }
        )
    return curve, eq


def _build_synthetic_30d_state(root: Path) -> list[str]:
    dates = _make_weekdays(date(2026, 11, 24), 30)
    (root / "agents").mkdir(parents=True, exist_ok=True)
    comp = {
        "status": "COMPLETED",
        "trading_days_completed": 30,
        "total_trading_days": 30,
        "current_trading_date_et": dates[-1],
        "active_trading_dates": dates,
        "cycles_run": 300,
        "monitor_ticks_run": 1500,
        "started_at_utc": "2026-11-24T14:30:00Z",
        "completed_at_utc": "2027-01-08T21:05:00Z",
        "strategy_integrity_verified": True,
    }
    (root / "competition_state.json").write_text(json.dumps(comp), encoding="utf-8")

    # Deterministic synthetic daily return paths
    spy_rets = [0.002 if i % 3 != 0 else -0.003 for i in range(30)]
    rand_rets = [-0.0015 if i % 2 == 0 else 0.0005 for i in range(30)]
    mega_rets = [0.003 if i % 4 != 0 else -0.004 for i in range(30)]
    coded_active_rets = [0.004 if i % 3 != 0 else -0.002 for i in range(30)]
    coded_zero_rets = [0.0 for _ in range(30)]
    style_rets = [0.0015 if i % 2 == 0 else -0.0005 for i in range(30)]
    # LLM active: negative on fallback days (dates[5], dates[12]), positive on clean days
    llm_active_rets = [
        -0.02 if i in (5, 12) else (0.003 if i % 2 == 0 else 0.001) for i in range(30)
    ]
    llm_zero_rets = [0.0 for _ in range(30)]

    def write_agent(
        aid: str,
        name: str,
        category: str,
        rets: list[float],
        trades: list[dict],
        positions: dict,
        rejections: list[dict],
    ) -> None:
        curve, final_eq = _make_curve(dates, rets)
        payload = {
            "agent_id": aid,
            "name": name,
            "category": category,
            "status": "ACTIVE",
            "initial_cash": 10000.0,
            "equity": round(final_eq, 6),
            "cash": round(final_eq, 6),
            "max_drawdown_pct": min(pt["drawdown_pct"] for pt in curve),
            "equity_curve": curve,
            "trades": trades,
            "positions": positions,
            "rejections": rejections,
        }
        (root / "agents" / f"{aid}.json").write_text(json.dumps(payload), encoding="utf-8")

    write_agent(
        "ctrl_spy",
        "Control SPY",
        "Control / Benchmark",
        spy_rets,
        [
            {
                "side": "BUY",
                "ticker": "SPY",
                "notional_dollars": 9500.0,
                "spread_cost_dollars": 1.0,
                "slippage_cost_dollars": 0.5,
                "commission_dollars": 0.0,
                "realized_pnl": 0.0,
                "exit_reason": "",
            }
        ],
        {"SPY": {"ticker": "SPY", "unrealized_pnl": 100.0}},
        [],
    )
    write_agent(
        "ctrl_random",
        "Control Random",
        "Control / Benchmark",
        rand_rets,
        [
            {
                "side": "BUY",
                "ticker": "AAPL",
                "notional_dollars": 5000.0,
                "spread_cost_dollars": 5.0,
                "slippage_cost_dollars": 4.0,
                "commission_dollars": 1.0,
                "realized_pnl": 0.0,
                "exit_reason": "",
            },
            {
                "side": "SELL",
                "ticker": "AAPL",
                "notional_dollars": 4900.0,
                "spread_cost_dollars": 5.0,
                "slippage_cost_dollars": 4.0,
                "commission_dollars": 1.0,
                "realized_pnl": -100.0,
                "exit_reason": "STOP_LOSS",
            },
        ],
        {},
        [
            {"reason": "MAX_POSITIONS", "ticker": "TSLA"},
            {"reason": "MAX_POSITIONS", "ticker": "NVDA"},
            {"reason": "NO_STOP_LOSS", "ticker": "AMD"},
        ],
    )
    write_agent(
        "megacap5_hold",
        "MegaCap 5 Hold",
        "Control / Benchmark",
        mega_rets,
        [
            {
                "side": "BUY",
                "ticker": "MSFT",
                "notional_dollars": 8000.0,
                "spread_cost_dollars": 2.0,
                "slippage_cost_dollars": 1.0,
                "commission_dollars": 0.0,
                "realized_pnl": 0.0,
                "exit_reason": "",
            }
        ],
        {"MSFT": {"ticker": "MSFT", "unrealized_pnl": 350.0}},
        [],
    )
    write_agent(
        "coded_trend",
        "Coded Trend",
        "Coded Strategy",
        coded_active_rets,
        [
            {
                "side": "BUY",
                "ticker": "NVDA",
                "notional_dollars": 6000.0,
                "spread_cost_dollars": 3.0,
                "slippage_cost_dollars": 2.0,
                "commission_dollars": 0.5,
                "realized_pnl": 0.0,
                "exit_reason": "",
            },
            {
                "side": "SELL",
                "ticker": "NVDA",
                "notional_dollars": 6400.0,
                "spread_cost_dollars": 3.0,
                "slippage_cost_dollars": 2.0,
                "commission_dollars": 0.5,
                "realized_pnl": 400.0,
                "exit_reason": "TAKE_PROFIT",
            },
            {
                "side": "BUY",
                "ticker": "MSFT",
                "notional_dollars": 4000.0,
                "spread_cost_dollars": 2.0,
                "slippage_cost_dollars": 1.0,
                "commission_dollars": 0.0,
                "realized_pnl": 0.0,
                "exit_reason": "",
            },
            {
                "side": "SELL",
                "ticker": "MSFT",
                "notional_dollars": 3900.0,
                "spread_cost_dollars": 2.0,
                "slippage_cost_dollars": 1.0,
                "commission_dollars": 0.0,
                "realized_pnl": -100.0,
                "exit_reason": "STOP_LOSS",
            },
        ],
        {},
        [{"reason": "MAX_SECTOR_EXPOSURE", "ticker": "AMD"}],
    )
    write_agent(
        "claude_rmp",
        "Claude RMP (Zero Trade)",
        "Coded Strategy",
        coded_zero_rets,
        [],
        {},
        [],
    )
    write_agent(
        "style_berkshire",
        "Style Berkshire",
        "Filing-Style Learned",
        style_rets,
        [
            {
                "side": "BUY",
                "ticker": "BRK-B",
                "notional_dollars": 3000.0,
                "spread_cost_dollars": 1.5,
                "slippage_cost_dollars": 0.5,
                "commission_dollars": 0.0,
                "realized_pnl": 0.0,
                "exit_reason": "",
            }
        ],
        {"BRK-B": {"ticker": "BRK-B", "unrealized_pnl": 150.0}},
        [],
    )
    write_agent(
        "llm_catalyst",
        "LLM Catalyst",
        "LLM Trader (Gemini Flash)",
        llm_active_rets,
        [
            {
                "side": "BUY",
                "ticker": "META",
                "notional_dollars": 5000.0,
                "spread_cost_dollars": 2.5,
                "slippage_cost_dollars": 1.5,
                "commission_dollars": 0.0,
                "realized_pnl": 0.0,
                "exit_reason": "",
            },
            {
                "side": "SELL",
                "ticker": "META",
                "notional_dollars": 5100.0,
                "spread_cost_dollars": 2.5,
                "slippage_cost_dollars": 1.5,
                "commission_dollars": 0.0,
                "realized_pnl": 100.0,
                "exit_reason": "AGENT_SIGNAL",
            },
        ],
        {},
        [],
    )
    write_agent(
        "llm_cautious",
        "LLM Cautious",
        "LLM Trader (Gemini Flash)",
        llm_zero_rets,
        [],
        {},
        [],
    )

    llm_logs = [
        {
            "timestamp_utc": f"{dates[1]}T15:00:00Z",
            "trading_date_et": dates[1],
            "agent_id": "llm_catalyst",
            "action": "BUY",
            "ticker": "META",
            "confidence": 0.72,
            "is_fallback": False,
            "reasoning": "Strong catalyst breakout",
        },
        {
            "timestamp_utc": f"{dates[5]}T15:00:00Z",
            "trading_date_et": dates[5],
            "agent_id": "llm_catalyst",
            "action": "HOLD",
            "ticker": None,
            "confidence": 0.0,
            "is_fallback": True,
            "reasoning": "Gemini API HTTP 429 RESOURCE_EXHAUSTED quota exceeded",
        },
        {
            "timestamp_utc": f"{dates[12]}T15:00:00Z",
            "trading_date_et": dates[12],
            "agent_id": "llm_catalyst",
            "action": "HOLD",
            "ticker": None,
            "confidence": 0.0,
            "is_fallback": True,
            "reasoning": "Gemini API HTTP 503 UNAVAILABLE model overloaded",
        },
        {
            "timestamp_utc": f"{dates[12]}T15:00:00Z",
            "trading_date_et": dates[12],
            "agent_id": "llm_cautious",
            "action": "HOLD",
            "ticker": None,
            "confidence": 0.0,
            "is_fallback": True,
            "reasoning": "Gemini API HTTP 503 UNAVAILABLE",
        },
        {
            "timestamp_utc": f"{dates[15]}T15:00:00Z",
            "trading_date_et": dates[15],
            "agent_id": "llm_cautious",
            "action": "HOLD",
            "ticker": None,
            "confidence": 0.65,
            "is_fallback": False,
            "reasoning": "Waiting for higher conviction setup",
        },
    ]
    (root / "llm_cycle_logs.json").write_text(json.dumps(llm_logs), encoding="utf-8")
    return dates


class TestArena30dPostmortem(unittest.TestCase):
    def test_live_state_fails_closed_before_day_30(self) -> None:
        """Live repo state (Day 13 < 30) MUST trigger COMPETITION_IN_PROGRESS_GUARD (exit 2)."""
        live_comp = json.loads((REPO_ROOT / "state" / "competition_state.json").read_text(encoding="utf-8"))
        if int(live_comp.get("trading_days_completed", 0)) >= int(live_comp.get("total_trading_days", 30)):
            self.skipTest("Competition already completed >= 30 days")

        with tempfile.TemporaryDirectory() as tmp:
            out_md = Path(tmp) / "should_not_exist.md"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "arena_30d_postmortem.py"),
                    "--repo-root",
                    str(REPO_ROOT),
                    "--out-md",
                    str(out_md),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, pm.EXIT_INCOMPLETE_GUARD)
            self.assertIn("COMPETITION_IN_PROGRESS_GUARD", proc.stderr)
            self.assertFalse(out_md.exists(), "Guard must write zero output files on refusal")

    def test_math_expected_max_normal_and_ppf(self) -> None:
        # Exact theoretical E[max(Z_1, Z_2)] = 1 / sqrt(pi) ~= 0.56418958
        self.assertAlmostEqual(pm.expected_max_iid_normal(2), 1.0 / math.sqrt(math.pi), places=4)
        # Known E[max(Z_1..Z_32)] ~= 2.0697
        e32 = pm.expected_max_iid_normal(32)
        self.assertGreater(e32, 2.04)
        self.assertLess(e32, 2.10)
        # Standard normal 97.5% quantile ~= 1.959964
        self.assertAlmostEqual(pm.norm_ppf(0.975), 1.9599639845, places=6)

    def test_llm_log_snapshot_merge_and_dedup(self) -> None:
        s1 = [
            {"timestamp_utc": "2026-11-24T15:00:00Z", "agent_id": "llm_macro", "action": "HOLD", "is_fallback": False},
            {"timestamp_utc": "2026-11-25T15:00:00Z", "agent_id": "llm_macro", "action": "BUY", "is_fallback": False},
        ]
        # Overlapping newer snapshot (as happens with 120-entry rolling window)
        s2 = [
            {"timestamp_utc": "2026-11-25T15:00:00Z", "agent_id": "llm_macro", "action": "BUY", "is_fallback": False},
            {"timestamp_utc": "2026-12-10T15:00:00Z", "agent_id": "llm_macro", "action": "HOLD", "is_fallback": True},
        ]
        merged = pm.merge_llm_log_snapshots([s1, s2])
        self.assertEqual(len(merged), 3)
        self.assertEqual(merged[0]["timestamp_utc"], "2026-11-24T15:00:00Z")
        self.assertEqual(merged[-1]["timestamp_utc"], "2026-12-10T15:00:00Z")

    def test_synthetic_30d_full_postmortem_and_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            state_dir = tmp_path / "state"
            _build_synthetic_30d_state(state_dir)

            out_md = tmp_path / "report.md"
            out_json = tmp_path / "report.json"

            rc = pm.main(
                [
                    "--repo-root",
                    str(REPO_ROOT),
                    "--state-dir",
                    str(state_dir),
                    "--no-git-history",
                    "--bootstrap-draws",
                    "500",
                    "--out-md",
                    str(out_md),
                    "--out-json",
                    str(out_json),
                ]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(out_md.is_file())
            self.assertTrue(out_json.is_file())

            data = json.loads(out_json.read_text(encoding="utf-8"))
            md = out_md.read_text(encoding="utf-8")

            # Verify strict cohort separation (controls isolated)
            cohorts_by_name = {c["cohort"]: c for c in data["cohorts"]}
            self.assertEqual(cohorts_by_name["Control — Market / Random"]["count"], 2)
            self.assertEqual(cohorts_by_name["Benchmark — Static Hold"]["count"], 1)
            self.assertEqual(cohorts_by_name["Rule-Based Quant"]["count"], 2)
            self.assertEqual(cohorts_by_name["Filing-Style Learned"]["count"], 1)
            self.assertEqual(cohorts_by_name["LLM Trader (Gemini Flash)"]["count"], 2)
            self.assertEqual(
                cohorts_by_name["Combined Rule-Based (Coded + Filing-Style, Ex-Controls)"]["count"],
                3,
            )

            # Verify operational metrics
            op = data["operational_audit"]
            zero_ids = sorted(z["agent_id"] for z in op["zero_trade_agents"])
            self.assertEqual(zero_ids, ["claude_rmp", "llm_cautious"])
            self.assertEqual(op["rejections_total_all"], 4)
            self.assertEqual(op["rejections_ctrl_random"], 3)
            self.assertEqual(op["rejections_ex_ctrl_random_total"], 1)
            self.assertEqual(op["rejections_ex_ctrl_random_by_agent"][0]["agent_id"], "coded_trend")

            # Verify Top-1 concentration on coded_trend: NVDA=+400, MSFT=-100 -> 400/(400+100) = 80%
            agents_by_id = {a["agent_id"]: a for a in data["agents"]}
            ct = agents_by_id["coded_trend"]
            self.assertEqual(ct["top1_ticker"], "NVDA")
            self.assertAlmostEqual(ct["top1_abs_pnl_share_pct"], 80.0, places=2)
            # Friction: NVDA buy 5.5 + sell 5.5 + MSFT buy 3.0 + sell 3.0 = 17.0
            self.assertAlmostEqual(ct["total_friction_usd"], 17.0, places=2)
            # Gross turnover: (6000+6400+4000+3900)/10000 = 2.03x
            self.assertAlmostEqual(ct["gross_turnover_x"], 2.03, places=3)

            # Verify LLM forced-HOLD dual diagnostics
            llm = data["llm_diagnostics"]
            self.assertEqual(llm["total_llm_decisions"], 5)
            self.assertEqual(llm["total_forced_hold_fallbacks"], 3)
            self.assertEqual(llm["distinct_dates_with_429"], 1)
            self.assertEqual(llm["distinct_dates_with_503"], 1)
            cat_diag = next(x for x in llm["per_agent"] if x["agent_id"] == "llm_catalyst")
            self.assertEqual(cat_diag["clean_days_count"], 28)
            self.assertEqual(cat_diag["fallback_days_count"], 2)
            # Clean days had strictly positive returns (+0.3% / +0.1%), fallback days had -2% each
            self.assertGreater(cat_diag["clean_days_return_pct_diagnostic"], cat_diag["all_days_return_pct"])
            self.assertLess(cat_diag["fallback_days_return_pct_diagnostic"], -3.5)

            # Verify mandatory non-proof banner & luck_vs_skill disclaimer in Markdown
            self.assertIn("서술 통계 — 통계적 승패·알파 판정 아님", md)
            self.assertIn("luck_vs_skill", md)
            self.assertNotIn("INVALID_PREMATURE_RUN", md)
            # Verify seal fingerprints populated
            self.assertIsNotNone(data["seal_fingerprints"]["spec_sha256_lf"])
            self.assertIsNotNone(data["seal_fingerprints"]["script_sha256_lf"])

    def test_git_history_reconstruction_in_temp_repo(self) -> None:
        """Verify git cat-file --batch recovers older trimmed LLM log entries from git history."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            state_dir = repo / "state"
            state_dir.mkdir(parents=True, exist_ok=True)
            log_file = state_dir / "llm_cycle_logs.json"

            def run_git(*args: str) -> None:
                res = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"git {args} failed: {res.stderr}")

            run_git("init")
            run_git("config", "user.email", "test@example.com")
            run_git("config", "user.name", "Test")

            # Commit 1: early Day 1 entries
            log_file.write_text(
                json.dumps(
                    [
                        {
                            "timestamp_utc": "2026-11-24T15:00:00Z",
                            "trading_date_et": "2026-11-24",
                            "agent_id": "llm_macro",
                            "action": "BUY",
                            "is_fallback": False,
                            "reasoning": "Day 1",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            run_git("add", "state/llm_cycle_logs.json")
            run_git("commit", "-m", "day1")

            # Commit 2: Day 1 trimmed out (rolling cap simulation), only Day 15 remains
            log_file.write_text(
                json.dumps(
                    [
                        {
                            "timestamp_utc": "2026-12-15T15:00:00Z",
                            "trading_date_et": "2026-12-15",
                            "agent_id": "llm_macro",
                            "action": "HOLD",
                            "is_fallback": True,
                            "reasoning": "HTTP 429 quota",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            run_git("add", "state/llm_cycle_logs.json")
            run_git("commit", "-m", "day15-trimmed")

            recon = pm.reconstruct_llm_logs_from_git(
                repo_root=repo,
                rel_log_path="state/llm_cycle_logs.json",
                live_log_file=log_file,
                use_git_history=True,
            )
            self.assertEqual(recon["commits_scanned"], 2)
            self.assertEqual(recon["commits_parsed"], 2)
            self.assertEqual(recon["live_file_entries"], 1)
            self.assertEqual(recon["total_unique_entries"], 2)
            self.assertEqual(recon["first_date_et"], "2026-11-24")
            self.assertEqual(recon["last_date_et"], "2026-12-15")


if __name__ == "__main__":
    unittest.main()
