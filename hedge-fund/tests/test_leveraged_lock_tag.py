"""Fail-closed Track #2 lock tests against real `fund-lev-lock-*` tags in throwaway repos (Track #2 suite)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from git_lock_fixture import LockRepo  # noqa: E402
from hedge_fund.audit import check_leveraged_locks  # noqa: E402
from hedge_fund.leveraged_engine import LEVERAGED_LOCKED_RELATIVE_PATHS, compute_leveraged_hashes  # noqa: E402

LEV_ENGINE = "src/hedge_fund/leveraged_engine.py"


class TestLeveragedLockTagFailClosed(unittest.TestCase):
    def setUp(self) -> None:
        self.r = LockRepo(LEVERAGED_LOCKED_RELATIVE_PATHS, "leveraged_state.json")
        self.addCleanup(self.r.cleanup)
        self.cur = compute_leveraged_hashes(self.r.root)
        self.r.write_state(self.cur)

    def check(self, **kw):
        return check_leveraged_locks(self.r.state_path, self.r.root, **kw)

    def test_missing_tag_fails_closed(self) -> None:
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("no 'fund-lev-lock-*' git tag", res.detail)

    def test_core_tag_does_not_satisfy_track2_lock(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        self.assertFalse(self.check().passed)

    def test_valid_tag_passes_and_margin_tamper_fails(self) -> None:
        self.r.tag("fund-lev-lock-v1.0", self.cur)
        res = self.check()
        self.assertTrue(res.passed, res.detail)
        self.assertIn("3/3 locked files", res.detail)

        self.r.tamper(LEV_ENGINE)  # e.g. margin_spread = 0.0, with the state re-signed
        self.r.write_state(compute_leveraged_hashes(self.r.root))
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn(LEV_ENGINE, res.detail)

    def test_remote_check_requires_published_tag(self) -> None:
        self.r.add_bare_remote("origin")
        self.r.tag("fund-lev-lock-v1.0", self.cur)
        self.assertFalse(self.check(remote="origin").passed)
        self.r.push_tag("fund-lev-lock-v1.0")
        self.assertTrue(self.check(remote="origin").passed)


if __name__ == "__main__":
    unittest.main()
