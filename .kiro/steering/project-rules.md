---
inclusion: always
---

# Kiro CLI Steering — Quant Project Rules

Follow [`AGENTS.md`](../../AGENTS.md) as the canonical rulebook for this repository.

## Mandatory Guardrails for Kiro CLI

1. **Pin a Non-Claude Model (`Auto` OFF):** Use `/model` (or `model` field in workspace agents created with `--directory workspace`) to pin a non-Claude model (e.g. `gpt-5.6-terra`) for genuine 3-lab diversity, and record the exact model name in every report header.
2. **True Blind Clean-Room Isolation:** Clean-room verification MUST run in a separate **non-git folder** (e.g. `C:\trading\kiro-cleanroom-track2` exported without `.git`), sealing result JSON with SHA-256 BEFORE comparing against `trials.jsonl`. Never run clean-room inside a `git worktree` (which shares `.git/objects`), and never mix clean-room work with daily Ops log inspection.
3. **Respect All Locks:** NEVER edit `src/arena/` (18 locked files), `state/`, Core v1.2 locked files (`fund-lock-v1.2`), Track #2 v1.1 locked files (`fund-lev-lock-v1.1`), `hedge-fund/state/`, or git tags. Never push to `main`.
4. **Pure Python Stdlib:** All scripts run locally on Windows using `C:\trading\ai-trading-arena\.venv\Scripts\python.exe` — pure Python stdlib only (no `numpy`/`pandas` native DLLs).
5. **Pre-Register by SHA-256 Before Running:** Lock the hypothesis, parameter grid (`<= 6`), null benchmark (`Core 70% + BIL 30%` for alpha/satellites), and automatic kill criteria in a spec file and print its SHA-256 hash BEFORE executing any backtest.
6. **Epistemic Discipline:** Cite verified sources (`[미확인]` for unverified assumptions), always report weakest spot + counterargument, stop after 2 failed fix attempts (2-Strike), respond in concise Korean without personalized investment advice.
