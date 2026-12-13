"""Throwaway git repositories for the fail-closed lock-tag tests (local only, no network).

Not a test module itself (no `test_` prefix); imported by test_lock_tag_failclosed.py and
test_leveraged_lock_tag.py.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Iterable, Optional

_GIT_CFG = (
    "-c", "user.name=lock-test",
    "-c", "user.email=lock-test@example.invalid",
    "-c", "commit.gpgsign=false",
    "-c", "tag.gpgsign=false",
    "-c", "core.autocrlf=false",
)


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *_GIT_CFG, *args], cwd=str(cwd), capture_output=True, check=check)


def force_rmtree(path: Path) -> None:
    """rmtree that also removes git's read-only object files on Windows."""
    if not path.exists():
        return
    for base, dirs, files in os.walk(path):
        for name in dirs + files:
            try:
                os.chmod(os.path.join(base, name), stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
            except OSError:
                pass
    shutil.rmtree(path, ignore_errors=True)


class LockRepo:
    """<tmp>/repo is a git repo; <tmp>/repo/hedge-fund holds dummy copies of the locked files."""

    def __init__(self, rel_paths: Iterable[str], state_name: str) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="hf_lock_test_"))
        self.repo = self.tmp / "repo"
        self.root = self.repo / "hedge-fund"
        self.state_path = self.root / "state" / state_name
        self.rel_paths = tuple(rel_paths)
        for rel in self.rel_paths:
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(f"# locked dummy: {rel}\n".encode("utf-8"))
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "init locked files")

    def cleanup(self) -> None:
        force_rmtree(self.tmp)

    def write_state(self, hashes: Optional[Dict[str, str]]) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        st = {"strategy_hashes": hashes} if hashes is not None else {}
        self.state_path.write_text(json.dumps(st), encoding="utf-8")

    def tamper(self, rel: str) -> None:
        p = self.root / rel
        p.write_bytes(p.read_bytes() + b"cost_rate = 0.0\n")

    def tag(self, name: str, manifest: Optional[Dict[str, str]] = None, body: Optional[str] = None) -> None:
        """Annotated tag whose message carries a UTF-8 em dash (the cp949 regression) + JSON manifest."""
        msg = body if body is not None else f"Lock {name} — immutable manifest\n\n{json.dumps(manifest, indent=2)}\n"
        msg_file = self.tmp / f"msg_{name}.txt"
        msg_file.write_bytes(msg.encode("utf-8"))
        git(self.repo, "tag", "-a", name, "-F", str(msg_file))

    def lightweight_tag(self, name: str) -> None:
        git(self.repo, "tag", name)

    def delete_tag(self, name: str) -> None:
        git(self.repo, "tag", "-d", name)

    def add_bare_remote(self, remote: str = "origin") -> Path:
        bare = self.tmp / f"{remote}.git"
        git(self.tmp, "init", "-q", "--bare", str(bare))
        git(self.repo, "remote", "add", remote, str(bare))
        return bare

    def push_tag(self, name: str, remote: str = "origin") -> None:
        git(self.repo, "push", "-q", remote, f"refs/tags/{name}")
