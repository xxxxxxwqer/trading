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
    _estimate_tbill_annual_d1,
    compute_ibkr_margin_interest_usd,
    load_leveraged_config,
    reconcile_leveraged_ledger,
    required_leveraged_symbols,
    run_leveraged_suite_backtest,
    step_leveraged_fund,
    sync_leveraged_state_metadata,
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
            self.assertIn("공격형 3.0x (현금ETF 3x", text)
            self.assertIn("Reg T", text)

    def test_ibkr_blended_tiered_actual_360_margin_accrual(self) -> None:
        # $150,000 borrowed at 4.0% benchmark for 3 calendar days (Friday -> Monday)
        # Tier 1: $100k * 5.5% * 3/360 = $45.8333; Tier 2: $50k * 5.0% * 3/360 = $20.8333 -> total $66.6667
        int_3d = compute_ibkr_margin_interest_usd(150_000.0, 0.04, 3)
        int_1d = compute_ibkr_margin_interest_usd(150_000.0, 0.04, 1)
        self.assertAlmostEqual(int_3d, 66.6667, places=3)
        self.assertAlmostEqual(int_3d, int_1d * 3.0, places=6)
        # Negative benchmark floored at 0% per IBKR policy
        int_neg = compute_ibkr_margin_interest_usd(100_000.0, -0.01, 360)
        self.assertAlmostEqual(int_neg, 1_500.0, places=3)

    def test_regt_initial_cap_never_exceeds_2x_on_ibkr_sleeves(self) -> None:
        bars = make_synthetic_leveraged_bars(120)
        all_dates = sorted(bars["SPY"].keys())
        res = run_leveraged_suite_backtest(bars, self.cfg, start_date=all_dates[70])
        for sid, stats in res.items():
            if "ibkr_margin" in sid:
                self.assertEqual(stats["regt_rebalance_breaches"], 0, sid)
                self.assertLessEqual(stats["max_rebalance_gross_leverage"], 2.0 + 1e-4, sid)
                self.assertGreater(stats["max_rebalance_gross_leverage"], 0.0, sid)
                self.assertLessEqual(stats["max_observed_close_gross_leverage"], 2.10, sid)
                self.assertGreaterEqual(stats["min_margin_equity_ratio"], 0.45, sid)

    def test_bad_low_tick_and_inverted_low_halt_without_false_liquidation(self) -> None:
        bars = make_synthetic_leveraged_bars(105)
        all_dates = sorted(bars["SPY"].keys())
        early = {s: {d: dict(b) for d, b in m.items() if d <= all_dates[-2]} for s, m in bars.items()}
        st, _ = step_leveraged_fund(early, self.cfg, state=None)
        sl = st["sleeves"]["ibkr_margin_aggressive_3_0x"]
        sl["current_weights"] = {"SPY": 0.50, "QQQ": 0.30, "TLT": 0.90, "GLD": 0.25}
        sl["last_rebalance_day_idx"] = st["trading_days_completed"]
        last_d = all_dates[-1]

        # 1. Corrupt TLT low tick (open * 0.01) MUST halt before any liquidation
        bad_low = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        bad_low["TLT"][last_d]["l"] = bad_low["TLT"][last_d]["o"] * 0.01
        with self.assertRaises(RuntimeError) as ctx:
            step_leveraged_fund(bad_low, self.cfg, state=st)
        self.assertIn("LOW_PRICE_ANOMALY_HALT", str(ctx.exception))
        self.assertEqual(st["sleeves"]["ibkr_margin_aggressive_3_0x"]["forced_liquidations"], 0)

        # 2. Inverted low (low > min(open, close)) MUST also halt
        inv_low = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        inv_low["SPY"][last_d]["l"] = max(inv_low["SPY"][last_d]["o"], inv_low["SPY"][last_d]["c"]) * 1.05
        with self.assertRaises(RuntimeError) as ctx2:
            step_leveraged_fund(inv_low, self.cfg, state=st)
        self.assertIn("LOW_PRICE_ANOMALY_HALT", str(ctx2.exception))

    def test_dynamic_liquidation_recovers_25pct_even_below_12_5pct_ratio(self) -> None:
        bars = make_synthetic_leveraged_bars(105)
        all_dates = sorted(bars["SPY"].keys())
        early = {s: {d: dict(b) for d, b in m.items() if d <= all_dates[-2]} for s, m in bars.items()}
        st, _ = step_leveraged_fund(early, self.cfg, state=None)

        sl = st["sleeves"]["ibkr_margin_aggressive_3_0x"]
        sl["equity_usd"] = 100_000.0
        sl["peak_equity_usd"] = 100_000.0
        sl["current_weights"] = {"SPY": 0.65, "QQQ": 0.45, "TLT": 0.45, "GLD": 0.40}
        sl["last_rebalance_day_idx"] = st["trading_days_completed"]

        # -45% intraday crash across all held ETFs (close=low): low_eq_ratio ~= 0.114 < 0.125.
        # Fixed 50% cut would fail to recover 25%; dynamic recovery cuts ~62.5% and lands at ~0.30 (>=0.25).
        last_d = all_dates[-1]
        crash_bars = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        for sym in ("SPY", "QQQ", "TLT", "GLD"):
            o1 = crash_bars[sym][last_d]["o"]
            crash_bars[sym][last_d]["l"] = o1 * 0.55
            crash_bars[sym][last_d]["c"] = o1 * 0.55

        acks = [f"LOW:{s}:{last_d}" for s in ("SPY", "QQQ", "TLT", "GLD")] + [
            f"{s}:{last_d}" for s in ("SPY", "QQQ", "TLT", "GLD")
        ]
        st2, _ = step_leveraged_fund(crash_bars, self.cfg, state=st, ack_price_anomaly=acks)
        sl2 = st2["sleeves"]["ibkr_margin_aggressive_3_0x"]
        self.assertEqual(sl2["forced_liquidations"], 1)
        self.assertFalse(sl2["insolvent"])
        self.assertLess(sl2["worst_intraday_eq_ratio"], 0.125)
        # Since close == low, post-liquidation close equity ratio = 1 / gross_leverage MUST recover >= 0.25 (~0.30)
        end_gross = sum(abs(v) for v in sl2["current_weights"].values())
        post_liq_eq_ratio = 1.0 / end_gross
        self.assertGreaterEqual(post_liq_eq_ratio, 0.29)
        self.assertLessEqual(post_liq_eq_ratio, 0.31)
        self.assertTrue(any(t["reason"] == "FORCED_LIQUIDATION_25PCT" for t in sl2["trade_log"]))

    def test_negative_equity_insolvency_zeros_leverage_and_records_deficit(self) -> None:
        for close_at_low in (False, True):
            bars = make_synthetic_leveraged_bars(106)
            all_dates = sorted(bars["SPY"].keys())
            d_crash, d_next = all_dates[-2], all_dates[-1]
            early = {s: {d: dict(b) for d, b in m.items() if d <= all_dates[-3]} for s, m in bars.items()}
            st, _ = step_leveraged_fund(early, self.cfg, state=None)

            sl = st["sleeves"]["ibkr_margin_aggressive_3_0x"]
            sl["equity_usd"] = 100_000.0
            sl["peak_equity_usd"] = 100_000.0
            sl["current_weights"] = {"SPY": 0.65, "QQQ": 0.45, "TLT": 0.45, "GLD": 0.40}
            sl["last_rebalance_day_idx"] = st["trading_days_completed"]

            # -55% intraday crash => equity ratio = -0.083 < 0 -> 100% liquidation, insolvent, $0 equity, 0.0x lev
            crash_bars = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
            for sym in ("SPY", "QQQ", "TLT", "GLD"):
                o1 = crash_bars[sym][d_crash]["o"]
                crash_bars[sym][d_crash]["l"] = o1 * 0.45
                crash_bars[sym][d_crash]["c"] = o1 * 0.45 if close_at_low else o1

            acks_crash = [f"LOW:{s}:{d_crash}" for s in ("SPY", "QQQ", "TLT", "GLD")] + (
                [f"{s}:{d_crash}" for s in ("SPY", "QQQ", "TLT", "GLD")] if close_at_low else []
            )
            st2, _ = step_leveraged_fund(
                {s: {d: b for d, b in m.items() if d <= d_crash} for s, m in crash_bars.items()},
                self.cfg,
                state=st,
                ack_price_anomaly=acks_crash,
            )
            sl2 = st2["sleeves"]["ibkr_margin_aggressive_3_0x"]
            self.assertTrue(sl2["insolvent"])
            self.assertEqual(sl2["equity_usd"], 0.0)
            self.assertGreater(sl2["margin_deficit_usd"], 7_000.0)
            self.assertEqual(sl2["current_weights"], {})
            self.assertEqual(sl2["effective_leverage"], 0.0)
            self.assertLess(sl2["worst_intraday_eq_ratio"], 0.0)
            self.assertTrue(any(t["reason"] == "FORCED_LIQUIDATION_INSOLVENT" for t in sl2["trade_log"]))

            # Subsequent trading day stays cleanly insolvent at $0.00 / 0.0x and passes ledger reconciliation
            acks_next = [f"{s}:{d_next}" for s in ("SPY", "QQQ", "TLT", "GLD")] if close_at_low else []
            st3, _ = step_leveraged_fund(crash_bars, self.cfg, state=st2, ack_price_anomaly=acks_next)
            sl3 = st3["sleeves"]["ibkr_margin_aggressive_3_0x"]
            self.assertEqual(sl3["equity_usd"], 0.0)
            self.assertEqual(sl3["effective_leverage"], 0.0)
            ok_nav, msg = reconcile_leveraged_ledger(st3)
            self.assertTrue(ok_nav, msg)

    def test_engine_weekend_3day_interest_and_100k_tier_crossing(self) -> None:
        bars = make_synthetic_leveraged_bars(110)
        all_dates = sorted(bars["SPY"].keys())
        # Locate an actual Friday -> Monday pair (3 calendar days) near the end of the synthetic dates
        mon_idx = next(
            i for i in range(len(all_dates) - 1, 70, -1)
            if (dt.date.fromisoformat(all_dates[i]) - dt.date.fromisoformat(all_dates[i - 1])).days == 3
        )
        fri_d, mon_d = all_dates[mon_idx - 1], all_dates[mon_idx]
        early = {s: {d: dict(b) for d, b in m.items() if d <= fri_d} for s, m in bars.items()}
        st, _ = step_leveraged_fund(early, self.cfg, state=None)

        # Give sleeve $200,000 equity at 1.90x => ~$180,000 borrowed (> $100k Tier-1/Tier-2 boundary!)
        sl = st["sleeves"]["ibkr_margin_aggressive_3_0x"]
        sl["equity_usd"] = 200_000.0
        sl["peak_equity_usd"] = 200_000.0
        sl["cumulative_margin_interest_usd"] = 0.0
        sl["current_weights"] = {"SPY": 0.70, "QQQ": 0.40, "TLT": 0.40, "GLD": 0.40}
        sl["last_rebalance_day_idx"] = st["trading_days_completed"]

        # Flatten Monday gap to 0 so borrowed_usd == exact $180,000
        mon_bars = {s: {d: dict(b) for d, b in m.items() if d <= mon_d} for s, m in bars.items()}
        for sym in ("SPY", "QQQ", "TLT", "GLD"):
            c_fri = mon_bars[sym][fri_d]["c"]
            mon_bars[sym][mon_d]["o"] = c_fri
            mon_bars[sym][mon_d]["c"] = c_fri
            mon_bars[sym][mon_d]["l"] = c_fri * 0.999
            mon_bars[sym][mon_d]["h"] = c_fri * 1.001

        rf_est = _estimate_tbill_annual_d1(mon_bars, all_dates[: mon_idx + 1], mon_idx, "BIL")
        expected_3d = compute_ibkr_margin_interest_usd(180_000.0, rf_est, 3)

        st2, _ = step_leveraged_fund(mon_bars, self.cfg, state=st)
        actual_int = st2["sleeves"]["ibkr_margin_aggressive_3_0x"]["cumulative_margin_interest_usd"]
        self.assertAlmostEqual(actual_int, expected_3d, places=1)
        # Confirm Tier 2 blended rate is strictly lower than pure Tier 1 (+1.50%) on the $80k excess
        pure_t1 = 180_000.0 * (rf_est + 0.015) * (3.0 / 360.0)
        self.assertLess(actual_int, pure_t1)

    def test_liquidation_slippage_never_cheaper_than_cost_bps_at_26bp(self) -> None:
        cfg_26 = dict(self.cfg)
        cfg_26["cost_bps_per_side"] = 26.0
        bars = make_synthetic_leveraged_bars(105)
        all_dates = sorted(bars["SPY"].keys())
        last_d = all_dates[-1]
        early = {s: {d: dict(b) for d, b in m.items() if d <= all_dates[-2]} for s, m in bars.items()}
        st, _ = step_leveraged_fund(early, cfg_26, state=None)
        sl = st["sleeves"]["ibkr_margin_aggressive_3_0x"]
        sl["equity_usd"] = 100_000.0
        sl["peak_equity_usd"] = 100_000.0
        sl["current_weights"] = {"SPY": 0.65, "QQQ": 0.45, "TLT": 0.45, "GLD": 0.40}
        sl["last_rebalance_day_idx"] = st["trading_days_completed"]
        sl["trade_log"] = []

        crash_bars = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        for sym in ("SPY", "QQQ", "TLT", "GLD"):
            o1 = crash_bars[sym][last_d]["o"]
            crash_bars[sym][last_d]["l"] = o1 * 0.64
            crash_bars[sym][last_d]["c"] = o1

        acks_26 = [f"LOW:{s}:{last_d}" for s in ("SPY", "QQQ", "TLT", "GLD")]
        st2, _ = step_leveraged_fund(crash_bars, cfg_26, state=st, ack_price_anomaly=acks_26)
        liq_trades = [t for t in st2["sleeves"]["ibkr_margin_aggressive_3_0x"]["trade_log"] if t["reason"] == "FORCED_LIQUIDATION_25PCT"]
        self.assertTrue(liq_trades)
        tot_not = sum(t["notional_usd"] for t in liq_trades)
        tot_cost = sum(t["cost_usd"] for t in liq_trades)
        self.assertAlmostEqual((tot_cost / tot_not) * 1e4, 26.0, places=1)

    def test_bil_ex_div_drop_filtered_in_rate_estimate(self) -> None:
        bars = make_synthetic_leveraged_bars(90)
        all_dates = sorted(bars["SPY"].keys())
        # Inject an unadjusted -0.31% monthly ex-dividend drop on day -3
        ex_idx = len(all_dates) - 3
        for d in all_dates[ex_idx:]:
            bars["BIL"][d]["c"] *= 0.9969
        est = _estimate_tbill_annual_d1(bars, all_dates, len(all_dates) - 1, "BIL")
        # True synthetic BIL drift is 0.00016/d (~4.03% ann); filtered estimator must stay close (~4.0%) instead of collapsing to ~2.5%
        self.assertGreater(est, 0.035)
        self.assertLess(est, 0.046)

    def test_dashboard_and_migrate_sync_v1_0_state_to_v1_1_metadata(self) -> None:
        bars = make_synthetic_leveraged_bars(95)
        st, _ = step_leveraged_fund(bars, self.cfg, state=None)
        # Simulate a legacy v1.0 state with stale labels/max_leverage
        st["version"] = "1.0.0-leveraged-6sleeve"
        st["sleeves"]["ibkr_margin_aggressive_3_0x"]["label"] = "공격형 3.0x (IBKR마진)"
        st["sleeves"]["ibkr_margin_aggressive_3_0x"]["max_leverage"] = 3.0

        with tempfile.TemporaryDirectory() as tmp:
            html_path = build_leveraged_dashboard(st, self.cfg, Path(tmp))
            text = html_path.read_text(encoding="utf-8")
            self.assertIn("공격형 1.95x (IBKR마진 · Reg T 상한)", text)
            self.assertIn("AGGRESSIVE 1.95x", text)
            self.assertIn("STALE REF (run lev-migrate)", text)
            self.assertNotIn("공격형 3.0x (IBKR마진)", text)

        sync_leveraged_state_metadata(st, self.cfg, refresh_hashes=False)
        self.assertEqual(st["version"], self.cfg["version"])
        self.assertEqual(st["sleeves"]["ibkr_margin_aggressive_3_0x"]["max_leverage"], 1.95)
        self.assertEqual(st["sleeves"]["ibkr_margin_aggressive_3_0x"]["target_vol"], 0.18)
        self.assertEqual(st["version_history"][-1]["to_version"], self.cfg["version"])

    def test_a8b_scoped_ack_for_xlk_never_disables_tlt_low_guard_and_records_acks(self) -> None:
        bars = make_synthetic_leveraged_bars(105)
        all_dates = sorted(bars["SPY"].keys())
        last_d = all_dates[-1]
        early = {s: {d: dict(b) for d, b in m.items() if d <= all_dates[-2]} for s, m in bars.items()}
        st, _ = step_leveraged_fund(early, self.cfg, state=None)

        # Live-like TLT-heavy Aggressive IBKR 1.95x allocation (TLT ~0.90)
        sl = st["sleeves"]["ibkr_margin_aggressive_3_0x"]
        sl["equity_usd"] = 100_000.0
        sl["peak_equity_usd"] = 100_000.0
        sl["current_weights"] = {"TLT": 0.90, "SPY": 0.45, "GLD": 0.35, "QQQ": 0.25}
        sl["last_rebalance_day_idx"] = st["trading_days_completed"]

        # 1. Blanket date-only ack MUST fail closed with INVALID_ACK_SCOPE
        with self.assertRaises(ValueError) as ctx_bad:
            step_leveraged_fund(bars, self.cfg, state=st, ack_price_anomaly=[last_d])
        self.assertIn("INVALID_ACK_SCOPE", str(ctx_bad.exception))

        # 2. A8b: XLK moves -16% (acked via XLK:DATE), while TLT has a corrupt low tick (open * 0.01) -> MUST HALT on TLT!
        a8b_bars = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        a8b_bars["XLK"][last_d]["c"] = a8b_bars["XLK"][last_d]["o"] * 0.84
        a8b_bars["XLK"][last_d]["l"] = a8b_bars["XLK"][last_d]["c"] * 0.99
        a8b_bars["TLT"][last_d]["l"] = a8b_bars["TLT"][last_d]["o"] * 0.01
        with self.assertRaises(RuntimeError) as ctx_a8b:
            step_leveraged_fund(a8b_bars, self.cfg, state=st, ack_price_anomaly=[f"XLK:{last_d}"])
        self.assertIn("LOW_PRICE_ANOMALY_HALT", str(ctx_a8b.exception))
        self.assertIn("TLT", str(ctx_a8b.exception))
        self.assertEqual(st["sleeves"]["ibkr_margin_aggressive_3_0x"]["forced_liquidations"], 0)

        # 3. Inverted low is NEVER bypassed even with LOW:TLT:DATE
        inv_bars = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        inv_bars["TLT"][last_d]["l"] = max(inv_bars["TLT"][last_d]["o"], inv_bars["TLT"][last_d]["c"]) * 1.05
        with self.assertRaises(RuntimeError) as ctx_inv:
            step_leveraged_fund(inv_bars, self.cfg, state=st, ack_price_anomaly=[f"LOW:TLT:{last_d}"])
        self.assertIn("LOW_PRICE_ANOMALY_HALT", str(ctx_inv.exception))

        # 4. Valid scoped XLK:DATE ack on genuine -16% XLK day (with clean TLT) passes, logs operator_acks, renders on dashboard
        ok_bars = {s: {d: dict(b) for d, b in m.items()} for s, m in bars.items()}
        ok_bars["XLK"][last_d]["c"] = ok_bars["XLK"][last_d]["o"] * 0.84
        ok_bars["XLK"][last_d]["l"] = ok_bars["XLK"][last_d]["c"] * 0.99
        st2, _ = step_leveraged_fund(
            ok_bars,
            self.cfg,
            state=st,
            ack_price_anomaly=[f"XLK:{last_d}"],
            ack_reason="verified_xlk_crash",
            ack_run_id="run-999",
        )
        acks = st2.get("operator_acks") or []
        self.assertEqual(len(acks), 1)
        self.assertEqual(acks[0]["symbol"], "XLK")
        self.assertEqual(acks[0]["guard"], "PRICE_ANOMALY")
        self.assertEqual(acks[0]["reason"], "verified_xlk_crash")
        self.assertEqual(acks[0]["run_id"], "run-999")
        with tempfile.TemporaryDirectory() as tmp:
            html_path = build_leveraged_dashboard(st2, self.cfg, Path(tmp))
            text = html_path.read_text(encoding="utf-8")
            self.assertIn("Operator Guard Acknowledgements (1)", text)
            self.assertIn("verified_xlk_crash", text)
            self.assertIn("run-999", text)


if __name__ == "__main__":
    unittest.main()
