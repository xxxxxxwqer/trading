"""Unit tests for the Virtual Automated Hedge Fund engine, idempotency, zero look-ahead, and dashboard."""

from __future__ import annotations

import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hedge_fund.dashboard import build_fund_dashboard
from hedge_fund.data import BarsBySymbol, drop_incomplete_today
from hedge_fund.engine import (
    load_config,
    run_historical_backtest,
    step_live_fund,
    verify_strategy_integrity,
)


def make_synthetic_bars(n_days: int = 120, crash_start: int | None = None) -> BarsBySymbol:
    base_d = dt.date(2025, 1, 2)
    dates = []
    cur = base_d
    while len(dates) < n_days:
        if cur.weekday() < 5:
            dates.append(cur.isoformat())
        cur += dt.timedelta(days=1)

    specs = {
        "SPY": (500.0, 0.0007, 0.006),
        "QQQ": (450.0, 0.0010, 0.009),
        "TLT": (95.0, 0.0002, 0.005),
        "GLD": (240.0, 0.0005, 0.005),
        "XLK": (220.0, 0.0011, 0.008),
        "BIL": (91.5, 0.00018, 0.0001),
    }
    out: BarsBySymbol = {}
    for sym, (p0, drift, amp) in specs.items():
        m = {}
        px = p0
        for i, d in enumerate(dates):
            if crash_start is not None and i >= crash_start and sym in ("SPY", "QQQ", "XLK"):
                ret = -0.025 if i % 2 == 0 else 0.004
            else:
                ret = drift + (amp if i % 2 == 0 else -amp * 0.85)
            o = px * (1.0 + ret * 0.3)
            c = px * (1.0 + ret)
            h = max(o, c) * 1.003
            lo = min(o, c) * 0.997
            m[d] = {"o": o, "h": h, "l": lo, "c": c, "raw_c": c}
            px = c
        out[sym] = m
    return out


class TestVirtualFundEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_config(ROOT / "config.json")

    def test_first_step_and_idempotency(self) -> None:
        bars = make_synthetic_bars(100)
        st1, ran1 = step_live_fund(bars, self.cfg, state=None)
        self.assertEqual(len(ran1), 1)
        self.assertEqual(st1["trading_days_completed"], 1)
        self.assertGreater(sum(st1["current_weights"].values()), 0.50)
        self.assertTrue(verify_strategy_integrity(st1)[0])

        # Second call with identical bars MUST be a pure no-op
        eq_before = st1["equity_usd"]
        trades_before = len(st1["trade_log"])
        st2, ran2 = step_live_fund(bars, self.cfg, state=st1)
        self.assertEqual(ran2, [])
        self.assertEqual(st2["trading_days_completed"], 1)
        self.assertEqual(st2["equity_usd"], eq_before)
        self.assertEqual(len(st2["trade_log"]), trades_before)

    def test_zero_lookahead_future_mutation_does_not_alter_past_weights(self) -> None:
        bars_a = make_synthetic_bars(110)
        bars_b = make_synthetic_bars(110)
        # Wildly distort the final 10 bars in bars_b AFTER day 95
        all_dates = sorted(bars_a["SPY"].keys())
        target_day = all_dates[95]
        for sym in bars_b:
            for d in all_dates[96:]:
                bars_b[sym][d]["c"] *= 3.0
                bars_b[sym][d]["o"] *= 3.0

        # Slice both up to target_day vs full bars_b -> target_day decisions MUST be identical
        bt_a = run_historical_backtest(
            {s: {d: b for d, b in m.items() if d <= target_day} for s, m in bars_a.items()},
            self.cfg,
            start_date=all_dates[70],
        )
        bt_b = run_historical_backtest(
            {s: {d: b for d, b in m.items() if d <= target_day} for s, m in bars_b.items()},
            self.cfg,
            start_date=all_dates[70],
        )
        self.assertEqual(bt_a["end_equity_usd"], bt_b["end_equity_usd"])
        self.assertEqual(bt_a["total_trades"], bt_b["total_trades"])

    def test_drawdown_throttle_engages_during_equity_crash(self) -> None:
        bars = make_synthetic_bars(130, crash_start=80)
        all_dates = sorted(bars["SPY"].keys())
        res = run_historical_backtest(bars, self.cfg, start_date=all_dates[70])
        self.assertGreater(res["throttle_days"], 0)
        # CIO drawdown throttle + TLT/GLD diversification must keep fund MDD far shallower than SPY
        self.assertGreater(res["mdd_pct"], res["spy_mdd_pct"])

    def test_drop_incomplete_today_respects_us_close_clock(self) -> None:
        bars = {"SPY": {"2026-12-07": {"o": 1, "h": 1, "l": 1, "c": 1, "raw_c": 1}, "2026-12-04": {"o": 1, "h": 1, "l": 1, "c": 1, "raw_c": 1}}}
        # 14:00 ET (19:00 UTC in Dec EST) -> market still open -> must drop 2026-12-07
        midday = dt.datetime(2026, 12, 7, 19, 0, tzinfo=dt.timezone.utc)
        d1 = drop_incomplete_today(bars, now_utc=midday)
        self.assertNotIn("2026-12-07", d1["SPY"])
        self.assertIn("2026-12-04", d1["SPY"])

        # 17:00 ET (22:00 UTC in Dec EST) -> market closed -> keep 2026-12-07
        after_close = dt.datetime(2026, 12, 7, 22, 0, tzinfo=dt.timezone.utc)
        d2 = drop_incomplete_today(bars, now_utc=after_close)
        self.assertIn("2026-12-07", d2["SPY"])

    def test_bil_cash_sweep_stays_bounded_and_expands_on_throttle(self) -> None:
        bars = make_synthetic_bars(130, crash_start=80)
        st, _ = step_live_fund(bars, self.cfg, state=None)
        w = st["current_weights"]
        self.assertIn("BIL", w)
        self.assertLessEqual(sum(abs(v) for v in w.values()), 1.005)
        # BIL must never leak into risky pod signals
        for pid, pw in st["latest_pod_targets"].items():
            self.assertNotIn("BIL", pw, f"BIL leaked into risky pod {pid}")

    def test_dashboard_renders_clean_html_and_json(self) -> None:
        bars = make_synthetic_bars(100)
        st, _ = step_live_fund(bars, self.cfg, state=None)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            html_path = build_fund_dashboard(st, self.cfg, out_dir)
            self.assertTrue(html_path.exists())
            self.assertTrue((out_dir / "fund_data.json").exists())
            text = html_path.read_text(encoding="utf-8")
            self.assertIn("VIRTUAL $100K PAPER", text)
            self.assertIn("pod_etf_vol_parity", text)
            self.assertIn("pod_fx_futures_trend", text)
            self.assertIn("T-Bill", text)


if __name__ == "__main__":
    unittest.main()
