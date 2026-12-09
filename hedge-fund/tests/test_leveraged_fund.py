"""Unit tests for Track #2 Leveraged 6-Sleeve Suite (zero look-ahead, catchup halt, anomaly guards, dashboard)."""

from __future__ import annotations

import datetime as dt
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hedge_fund.data import BarsBySymbol
from hedge_fund.leveraged_dashboard import build_leveraged_dashboard
from hedge_fund.leveraged_engine import (
    load_leveraged_config,
    reconcile_leveraged_ledger,
    required_leveraged_symbols,
    run_leveraged_suite_backtest,
    step_leveraged_fund,
    verify_leveraged_integrity,
)


def make_synthetic_leveraged_bars(n_days: int = 130) -> BarsBySymbol:
    base_d = dt.date(2025, 1, 2)
    dates = []
    cur = base_d
    while len(dates) < n_days:
        if cur.weekday() < 5:
            dates.append(cur.strftime("%Y-%m-%d"))
        cur += dt.timedelta(days=1)

    base_1x = {
        "SPY": (500.0, 0.0005, 0.008, 0.0),
        "QQQ": (450.0, 0.0007, 0.011, 0.8),
        "XLK": (210.0, 0.0006, 0.010, 1.4),
        "TLT": (92.0, 0.0001, 0.007, 2.7),
        "GLD": (240.0, 0.0003, 0.006, 4.1),
        "BIL": (91.5, 0.00016, 0.0001, 0.0),
    }
    bars: BarsBySymbol = {s: {} for s in base_1x}
    daily_r: dict[str, list[float]] = {s: [] for s in base_1x}

    for sym, (p0, drift, amp, phase) in base_1x.items():
        px = p0
        for i, d in enumerate(dates):
            r = drift + amp * math.sin(i * 0.27 + phase)
            daily_r[sym].append(r)
            o = px * (1.0 + r * 0.35)
            c = px * (1.0 + r)
            bars[sym][d] = {"o": o, "h": max(o, c) * 1.002, "l": min(o, c) * 0.998, "c": c, "raw_c": c}
            px = c

    # Synthesize 2x and 3x leveraged ETFs from exact daily returns
    lev_specs = [
        ("SSO", "SPY", 2.0),
        ("QLD", "QQQ", 2.0),
        ("ROM", "XLK", 2.0),
        ("UBT", "TLT", 2.0),
        ("UGL", "GLD", 2.0),
        ("UPRO", "SPY", 3.0),
        ("TQQQ", "QQQ", 3.0),
        ("TECL", "XLK", 3.0),
        ("TMF", "TLT", 3.0),
    ]
    for lev_sym, under, k in lev_specs:
        bars[lev_sym] = {}
        px = 50.0
        for i, d in enumerate(dates):
            r = k * daily_r[under][i] - 0.00005
            o = px * (1.0 + r * 0.35)
            c = px * (1.0 + r)
            bars[lev_sym][d] = {"o": o, "h": max(o, c) * 1.003, "l": min(o, c) * 0.997, "c": c, "raw_c": c}
            px = c
    return bars


class TestLeveragedTrack2Engine(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_leveraged_config(ROOT / "leveraged_config.json")

    def test_inception_idempotency_and_cash_cap(self) -> None:
        bars = make_synthetic_leveraged_bars(100)
        st1, ran1 = step_leveraged_fund(bars, self.cfg, state=None)
        self.assertEqual(len(ran1), 1)
        self.assertEqual(st1["trading_days_completed"], 1)
        self.assertEqual(len(st1["sleeves"]), 6)
        self.assertTrue(verify_leveraged_integrity(st1)[0])
        ok_nav, msg = reconcile_leveraged_ledger(st1)
        self.assertTrue(ok_nav, msg)

        # Cash ETF sleeves must NEVER exceed 100% cash invested
        for sid, sl in st1["sleeves"].items():
            if sl["track"] == "cash_etf":
                self.assertLessEqual(sum(abs(v) for v in sl["current_weights"].values()), 1.02, sid)
                self.assertEqual(sl["cumulative_margin_interest_usd"], 0.0, sid)

        # Second step on identical bars MUST be a no-op
        st2, ran2 = step_leveraged_fund(bars, self.cfg, state=st1)
        self.assertEqual(ran2, [])
        self.assertEqual(st2["trading_days_completed"], 1)

    def test_zero_lookahead_future_mutation_all_6_sleeves(self) -> None:
        bars_a = make_synthetic_leveraged_bars(110)
        bars_b = make_synthetic_leveraged_bars(110)
        all_dates = sorted(bars_a["SPY"].keys())
        cutoff = all_dates[95]
        for sym in bars_b:
            for d in all_dates[96:]:
                bars_b[sym][d]["o"] *= 2.8
                bars_b[sym][d]["c"] *= 2.8

        res_a = run_leveraged_suite_backtest(
            {s: {d: b for d, b in m.items() if d <= cutoff} for s, m in bars_a.items()},
            self.cfg,
            start_date=all_dates[70],
        )
        res_b = run_leveraged_suite_backtest(
            {s: {d: b for d, b in m.items() if d <= cutoff} for s, m in bars_b.items()},
            self.cfg,
            start_date=all_dates[70],
        )
        for sid in res_a:
            self.assertEqual(res_a[sid]["end_equity_usd"], res_b[sid]["end_equity_usd"], sid)

    def test_gap_over_30_days_halts_and_replays_all_6_sleeves(self) -> None:
        bars = make_synthetic_leveraged_bars(130)
        all_dates = sorted(bars["SPY"].keys())
        early = {s: {d: b for d, b in m.items() if d <= all_dates[80]} for s, m in bars.items()}
        st, _ = step_leveraged_fund(early, self.cfg, state=None)

        with self.assertRaises(RuntimeError) as ctx:
            step_leveraged_fund(bars, self.cfg, state=st, max_catchup_days=30, allow_catchup=False)
        self.assertIn("CATCHUP_HALT", str(ctx.exception))

        st_full, ran = step_leveraged_fund(bars, self.cfg, state=st, max_catchup_days=30, allow_catchup=True)
        self.assertEqual(len(ran), 49)
        self.assertEqual(st_full["trading_days_completed"], 50)
        ok_nav, msg = reconcile_leveraged_ledger(st_full)
        self.assertTrue(ok_nav, msg)

    def test_price_anomaly_guards_1x_2x_3x_bil(self) -> None:
        base = make_synthetic_leveraged_bars(95)
        last_d = sorted(base["SPY"].keys())[-1]

        for sym, mult in (("SPY", 1.20), ("SSO", 1.35), ("TQQQ", 1.55), ("BIL", 1.08)):
            bad = {s: {d: dict(b) for d, b in m.items()} for s, m in base.items()}
            bad[sym][last_d]["c"] *= mult
            with self.assertRaises(RuntimeError, msg=f"Expected halt for {sym}") as ctx:
                step_leveraged_fund(bad, self.cfg, state=None)
            self.assertIn("PRICE_ANOMALY_HALT", str(ctx.exception))

        # Legitimate large 3x ETF move (+25%, below 45% limit) must NOT false-halt
        ok_big = {s: {d: dict(b) for d, b in m.items()} for s, m in base.items()}
        ok_big["TQQQ"][last_d]["c"] *= 1.25
        st_ok, _ = step_leveraged_fund(ok_big, self.cfg, state=None)
        self.assertEqual(st_ok["trading_days_completed"], 1)

    def test_ledger_reconciliation_catches_sleeve_tamper(self) -> None:
        bars = make_synthetic_leveraged_bars(95)
        st, _ = step_leveraged_fund(bars, self.cfg, state=None)
        st["sleeves"]["cash_etf_conservative_1_5x"]["equity_usd"] = 140_000.0
        ok, msg = reconcile_leveraged_ledger(st)
        self.assertFalse(ok)
        self.assertIn("diverges", msg)

    def test_dashboard_renders_all_6_sleeves(self) -> None:
        bars = make_synthetic_leveraged_bars(95)
        st, _ = step_leveraged_fund(bars, self.cfg, state=None)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            html_path = build_leveraged_dashboard(st, self.cfg, out_dir)
            self.assertTrue(html_path.exists())
            self.assertTrue((out_dir / "leveraged_data.json").exists())
            text = html_path.read_text(encoding="utf-8")
            self.assertIn("Track #2 Leveraged 6-Sleeve Suite", text)
            self.assertIn("보수 증폭 1.5x (현금ETF)", text)
            self.assertIn("공격형 3.0x (현금ETF 3x)", text)


if __name__ == "__main__":
    unittest.main()
