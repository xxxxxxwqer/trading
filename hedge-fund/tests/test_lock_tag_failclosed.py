"""Fail-closed Core lock tests against REAL git tags in throwaway repos (audit blocker #1 regression).

Before: `read_latest_git_lock_tag` decoded git output with the locale code page (cp949 on Korean Windows),
crashed on the em dash in the tag message, swallowed the error and the lock check PASSED with
"no fund-lock-* git tag yet". Deleting or never fetching the tag also PASSED.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from git_lock_fixture import LockRepo, force_rmtree  # noqa: E402
from hedge_fund.audit import (  # noqa: E402
    TRACK2_TEST_FILES,
    _run_git,
    check_locks,
    read_lock_tag,
    run_unit_test_suites,
)
from hedge_fund.engine import LOCKED_RELATIVE_PATHS, compute_strategy_hashes  # noqa: E402

ENGINE = "src/hedge_fund/engine.py"


class TestCoreLockTagFailClosed(unittest.TestCase):
    def setUp(self) -> None:
        self.r = LockRepo(LOCKED_RELATIVE_PATHS, "fund_state.json")
        self.addCleanup(self.r.cleanup)
        self.cur = compute_strategy_hashes(self.r.root)
        self.r.write_state(self.cur)

    def check(self, **kw):
        return check_locks(self.r.state_path, self.r.root, **kw)

    def test_missing_tag_fails_closed(self) -> None:
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("FAIL-CLOSED", res.detail)
        self.assertIn("no 'fund-lock-*' git tag", res.detail)

    def test_valid_annotated_tag_with_utf8_message_passes(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        res = self.check()
        self.assertTrue(res.passed, res.detail)
        self.assertIn("annotated git tag 'fund-lock-v1.2'", res.detail)

    def test_git_output_is_decoded_as_utf8_regardless_of_locale(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        rc, body, _ = _run_git(self.r.repo, ["for-each-ref", "--format=%(contents)", "refs/tags/fund-lock-v1.2"])
        self.assertEqual(rc, 0)
        self.assertIn("—", body)

    def test_simultaneous_code_and_state_tamper_is_caught_by_real_tag(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        self.r.tamper(ENGINE)
        self.r.write_state(compute_strategy_hashes(self.r.root))  # attacker also re-signs the state
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("differ from immutable git tag 'fund-lock-v1.2'", res.detail)
        self.assertIn(ENGINE, res.detail)

    def test_tag_deleted_after_tamper_fails_closed(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        self.r.tamper(ENGINE)
        self.r.write_state(compute_strategy_hashes(self.r.root))
        self.r.delete_tag("fund-lock-v1.2")
        self.assertFalse(self.check().passed)

    def test_newest_version_tag_is_authoritative(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        self.r.tag("fund-lock-v1.10", {k: "0" * 16 for k in self.cur})  # v1.10 > v1.2 in version order
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("fund-lock-v1.10", res.detail)

    def test_lightweight_tag_fails(self) -> None:
        self.r.lightweight_tag("fund-lock-v1.2")
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("not an annotated tag", res.detail)

    def test_tag_without_manifest_fails(self) -> None:
        self.r.tag("fund-lock-v1.2", body="Lock without any hash manifest\n")
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("no JSON hash manifest", res.detail)

    def test_tag_with_broken_manifest_fails(self) -> None:
        self.r.tag("fund-lock-v1.2", body="Lock\n{ not: valid json }\n")
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("not valid JSON", res.detail)

    def test_state_without_hashes_fails(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        self.r.write_state(None)
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("no strategy_hashes", res.detail)

    def test_state_mismatch_fails_even_with_valid_tag(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        self.r.write_state({k: "f" * 16 for k in self.cur})
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("State lock mismatch", res.detail)

    def test_missing_locked_file_fails(self) -> None:
        self.r.tag("fund-lock-v1.2", self.cur)
        (self.r.root / "src/hedge_fund/pods/etf_vol_parity_pod.py").unlink()
        res = self.check()
        self.assertFalse(res.passed, res.detail)
        self.assertIn("missing from disk", res.detail)

    def test_remote_check_rejects_unpublished_and_forged_tags(self) -> None:
        self.r.add_bare_remote("origin")
        self.r.tag("fund-lock-v1.2", self.cur)

        res = self.check(remote="origin")
        self.assertFalse(res.passed, res.detail)
        self.assertIn("does not exist on remote 'origin'", res.detail)

        self.r.push_tag("fund-lock-v1.2")
        res = self.check(remote="origin")
        self.assertTrue(res.passed, res.detail)
        self.assertIn("identical on remote 'origin'", res.detail)

        # Forge: re-create the same tag name locally after tampering (manifest re-signed to new hashes)
        self.r.tamper(ENGINE)
        forged = compute_strategy_hashes(self.r.root)
        self.r.write_state(forged)
        self.r.delete_tag("fund-lock-v1.2")
        self.r.tag("fund-lock-v1.2", forged)
        self.assertTrue(self.check().passed)  # a purely local check cannot see a local forgery ...
        res = self.check(remote="origin")  # ... the remote comparison can
        self.assertFalse(res.passed, res.detail)
        self.assertIn("differs from remote 'origin'", res.detail)

    def test_injected_hashes_bypass_git_for_unit_use(self) -> None:
        res = self.check(expected_tag_hashes=self.cur)
        self.assertTrue(res.passed, res.detail)


class TestLockTagOutsideGit(unittest.TestCase):
    def test_not_a_git_checkout_fails_closed(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="hf_nogit_"))
        self.addCleanup(force_rmtree, tmp)
        tag = read_lock_tag(tmp, "fund-lock-")
        self.assertFalse(tag.ok)
        self.assertIsNotNone(tag.error)


class TestGateSuiteSplit(unittest.TestCase):
    def test_track2_test_files_exist_so_none_is_silently_dropped(self) -> None:
        for name in TRACK2_TEST_FILES:
            self.assertTrue((ROOT / "tests" / name).exists(), name)

    def test_zero_discovered_tests_fail_closed(self) -> None:
        res = run_unit_test_suites(ROOT, include=("test_does_not_exist.py",), label="X")
        self.assertFalse(res.passed)
        self.assertIn("0 tests", res.detail)


if __name__ == "__main__":
    unittest.main()
