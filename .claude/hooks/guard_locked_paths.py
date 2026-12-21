"""PreToolUse guard: deny Claude Code Edit/Write/NotebookEdit on locked paths.

Pure Python stdlib. Reads the hook JSON from stdin and prints a PreToolUse
"deny" decision when the target file is locked by AGENTS.md section 2:

- Arena 18 SHA-256 locked files + top-level ``state/``
- Core v1.2 (``fund-lock-v1.2``) and Track #2 v1.1 (``fund-lev-lock-v1.1``) locked files
- ``hedge-fund/state/`` (live NAV ledgers) and ``hedge-fund/audit/trials.jsonl`` (append-only)

Limits: only covers Claude Code's file tools. Shell commands (Bash/PowerShell),
Antigravity and Kiro are NOT covered; SHA-256 lock tags + ``audit --check-only``
remain the real guarantee.
"""

import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LOCKED_FILES = {
    # Arena: 18 SHA-256 locked files (state/competition_state.json -> strategy_hashes)
    "src/arena/agents/coded_agents.py",
    "src/arena/agents/llm_agents.py",
    "src/arena/agents/style_agents.py",
    "src/arena/agents/claude_rmp_agent.py",
    "src/arena/agents/claude_rmp_params.json",
    "src/arena/agents/kiro_pair_reversion_agent.py",
    "src/arena/agents/kiro_pair_reversion_params.json",
    "src/arena/agents/part_b_params.json",
    "src/arena/agents/part_b_common.py",
    "src/arena/agents/calendar_agents.py",
    "src/arena/agents/allocation_agents.py",
    "src/arena/agents/factor_agents.py",
    "src/arena/agents/timing_agents.py",
    "src/arena/agents/microstructure_agents.py",
    "src/arena/agents/quantlab_agents.py",
    "src/arena/agents/quantlab_params.json",
    "src/arena/engine/risk_manager.py",
    "src/arena/engine/simulator.py",
    # Core v1.2 (fund-lock-v1.2 @ 3621be12)
    "hedge-fund/config.json",
    "hedge-fund/src/hedge_fund/engine.py",
    "hedge-fund/src/hedge_fund/pods/cio_risk_allocator.py",
    "hedge-fund/src/hedge_fund/pods/etf_vol_parity_pod.py",
    # Track #2 v1.1 (fund-lev-lock-v1.1 @ c9a93b19)
    "hedge-fund/leveraged_config.json",
    "hedge-fund/src/hedge_fund/leveraged_engine.py",
    # Append-only trial ledger
    "hedge-fund/audit/trials.jsonl",
}

LOCKED_DIRS = (
    "state/",
    "hedge-fund/state/",
)

WORKTREE_PREFIX = ".claude/worktrees/"


def _norm(path):
    return os.path.normcase(path).replace("\\", "/")


def _repo_relative(path, cwd):
    if not os.path.isabs(path):
        path = os.path.join(cwd or REPO_ROOT, path)
    rel = os.path.relpath(os.path.abspath(path), REPO_ROOT)
    rel = _norm(rel)
    if rel == ".." or rel.startswith("../"):
        return None
    # Same rules inside a git worktree under .claude/worktrees/<name>/
    if rel.startswith(WORKTREE_PREFIX):
        parts = rel[len(WORKTREE_PREFIX):].split("/", 1)
        rel = parts[1] if len(parts) == 2 else ""
    return rel


def _deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=False))
    sys.exit(0)


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except Exception as exc:  # fail closed: unreadable input -> deny
        _deny("guard_locked_paths: could not parse hook input (%s); denied fail-closed." % exc)
        return

    tool_input = data.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not target:
        return
    rel = _repo_relative(target, data.get("cwd"))
    if rel is None:
        return

    locked_files = {_norm(p) for p in LOCKED_FILES}
    hit = rel in locked_files or any(rel.startswith(_norm(d)) for d in LOCKED_DIRS)
    if hit:
        _deny(
            "LOCKED PATH (AGENTS.md section 2): '%s' is locked. Claude Code must not edit "
            "Arena locked files, state/, Core v1.2 / Track #2 v1.1 locked files, hedge-fund/state/, "
            "or trials.jsonl. Report the needed change to the user instead (builder = Antigravity)." % rel
        )


if __name__ == "__main__":
    main()
