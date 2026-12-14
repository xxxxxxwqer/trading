---
inclusion: always
---

# Kiro CLI Steering — Quant Project Rules

Follow [`AGENTS.md`](../../AGENTS.md) as the canonical rulebook for this repository.

## Mandatory Guardrails for Kiro CLI

1. **Respect All Locks:** NEVER edit `src/arena/` (18 locked files), `state/`, Core v1.2 locked files (`hedge-fund/config.json`, `engine.py`, `cio_risk_allocator.py`, `etf_vol_parity_pod.py`), Track #2 locked files (`leveraged_config.json`, `leveraged_engine.py`), `hedge-fund/state/`, or git tags.
2. **Allowed Write Locations:** Write ONLY inside `.kiro/specs/`, `hedge-fund/cleanroom/`, and `hedge-fund/handoff/ops_*.md` (on your own `spec/*`, `verify/*`, or `research/*` branch/worktree). Never push to `main`.
3. **Pure Python Stdlib:** All scripts run locally on Windows using `C:\trading\ai-trading-arena\.venv\Scripts\python.exe` — use pure Python stdlib only (no `numpy`/`pandas` native DLLs, which Windows Smart App Control may block).
4. **Offline Data Source:** Local Yahoo total-return cache lives at `C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache`.
5. **Pre-Register Before Running:** Never run parameter sweeps before locking the hypothesis, grid (`<= 6` points), null benchmark (`Core 70% + BIL 30%` for alpha/satellites), and acceptance gates in `.kiro/specs/<name>/requirements.md`.
6. **Epistemic Discipline:**
   - Cite verified official sources for regulations/taxes/rates; mark unverified items `[미확인]`.
   - Never flatter or confirm assumptions; always include the **weakest spot** and a **steelman counterargument**.
   - Stop after 2 failed fix attempts on the same issue (2-Strike Reset Rule).
   - Respond in concise, result-first **Korean** without personalized investment advice.
