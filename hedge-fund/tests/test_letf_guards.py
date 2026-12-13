"""Track #2 leveraged-ETF tracking-residual guard (unadjusted 4:3 / 3:2 splits slip under the locked 45% guard)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_leveraged_fund as tlf  # noqa: E402  (module import: avoids re-running its TestCase here)
from hedge_fund.engine import common_trading_dates  # noqa: E402
from hedge_fund.letf_guards import letf_pairs, pending_leveraged_dates, validate_letf_tracking  # noqa: E402
from hedge_fund.leveraged_engine import load_leveraged_config, required_leveraged_symbols  # noqa: E402


def _rescale_from(bars, sym, dates, i, factor):
    """Multiply every bar of `sym` from dates[i] on by `factor` (an unadjusted split when factor < 1)."""
    for d in dates[i:]:
        for k in ("o", "h", "l", "c"):
            bars[sym][d][k] *= factor


def _force_return(bars, sym, dates, i, target):
    """Make dates[i]'s close-to-close return of `sym` exactly `target`, keeping later returns unchanged."""
    r_now = bars[sym][dates[i]]["c"] / bars[sym][dates[i - 1]]["c"] - 1.0
    _rescale_from(bars, sym, dates, i, (1.0 + target) / (1.0 + r_now))


class TestLetfResidualGuard(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_leveraged_config(ROOT / "leveraged_config.json")
        self.syms = required_leveraged_symbols(self.cfg)
        self.bars = tlf.make_synthetic_leveraged_bars(130)
        self.dates = common_trading_dates(self.bars, self.syms)

    def test_pairs_cover_all_2x_3x_products_once(self) -> None:
        pairs = letf_pairs(self.cfg)
        self.assertEqual(len(pairs), 9)
        self.assertEqual(len({p[0] for p in pairs}), 9)
        self.assertIn(("UGL", "GLD", 2.0), pairs)  # GLD 3x slot reuses the 2x UGL
        self.assertIn(("UPRO", "SPY", 3.0), pairs)

    def test_clean_daily_reset_history_never_halts(self) -> None:
        n = validate_letf_tracking(self.bars, self.dates, self.dates, self.cfg)
        self.assertEqual(n, 9 * (len(self.dates) - 1))

    def test_unadjusted_4_3_split_on_3x_halts(self) -> None:
        i = 100
        _rescale_from(self.bars, "UPRO", self.dates, i, 3.0 / 4.0)  # -25%: under the locked 45% 3x guard
        with self.assertRaisesRegex(RuntimeError, r"LETF_TRACKING_HALT: UPRO"):
            validate_letf_tracking(self.bars, [self.dates[i]], self.dates, self.cfg)

    def test_unadjusted_3_2_split_on_tmf_halts(self) -> None:
        i = 80
        _rescale_from(self.bars, "TMF", self.dates, i, 2.0 / 3.0)
        with self.assertRaisesRegex(RuntimeError, r"LETF_TRACKING_HALT: TMF"):
            validate_letf_tracking(self.bars, self.dates[i - 1 : i + 1], self.dates, self.cfg)

    def test_genuine_crash_day_consistent_with_leverage_passes(self) -> None:
        i = 90  # a -12% SPY day (2020-03-16 style): 2x -24.5%, 3x -37% stay within real daily-reset error
        _force_return(self.bars, "SPY", self.dates, i, -0.12)
        _force_return(self.bars, "SSO", self.dates, i, -0.245)
        _force_return(self.bars, "UPRO", self.dates, i, -0.37)
        validate_letf_tracking(self.bars, [self.dates[i]], self.dates, self.cfg)

    def test_operator_ack_skips_only_that_date(self) -> None:
        i = 100
        _rescale_from(self.bars, "UPRO", self.dates, i, 3.0 / 4.0)
        d = self.dates[i]
        self.assertEqual(validate_letf_tracking(self.bars, [d], self.dates, self.cfg, acknowledged=[d]), 0)
        with self.assertRaises(RuntimeError):
            validate_letf_tracking(self.bars, [d], self.dates, self.cfg, acknowledged=[self.dates[i - 1]])

    def test_missing_bar_halts(self) -> None:
        d = self.dates[50]
        del self.bars["TECL"][d]
        dates = self.dates  # guard indexes the engine's aligned dates; a hole there must not pass silently
        with self.assertRaisesRegex(RuntimeError, r"missing bar"):
            validate_letf_tracking(self.bars, [d], dates, self.cfg)

    def test_pending_dates_match_engine_rules(self) -> None:
        all_dates, todo = pending_leveraged_dates(self.bars, self.syms, None)
        self.assertEqual(todo, all_dates[-1:])  # first run processes only the last day
        _, todo = pending_leveraged_dates(self.bars, self.syms, {"last_processed_date": all_dates[-4]})
        self.assertEqual(todo, all_dates[-3:])
        _, todo = pending_leveraged_dates(self.bars, self.syms, {"last_processed_date": all_dates[-1]})
        self.assertEqual(todo, [])


if __name__ == "__main__":
    unittest.main()
