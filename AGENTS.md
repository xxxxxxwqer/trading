# AGENTS.md — Canonical Rules & 3-AI Operating Model

Single source of truth for **Antigravity**, **Claude Code**, and **Kiro CLI** working on `https://github.com/xxxxxxwqer/trading`.  
`CLAUDE.md` and `.kiro/steering/project-rules.md` point here so lock rules never drift across tools.

---

## 1. Repository Layout

| Path | System | Live Schedule |
| :--- | :--- | :--- |
| `src/arena/` + `state/` + `docs/` | **AI Trading Arena**: 36-agent live 30-day US paper-trading competition (Alpaca Paper API) | `.github/workflows/trading_cycle.yml` |
| `quant-lab/` | **Quant-Lab**: Research backtester with DSR tracking, KR `kr_event`/`kr_base` fees, KRW after-tax monthly reporter | `.github/workflows/quantlab_monthly_report.yml` |
| `hedge-fund/` + `docs/fund/` | **Automated Multi-Asset Hedge Fund (Virtual $100k Paper)**: Core v1.2 (`fund-lock-v1.2`) + isolated Track #2 Leveraged 6-Sleeve Suite (`fund-lev-lock-v1.0`, `v1.1` candidate on `feat/track2-blocker3-v1.1`) | `.github/workflows/hedge_fund_daily.yml` (Mon–Fri `22:15 UTC` / `07:15 KST`) |
| `.kiro/specs/` + `hedge-fund/cleanroom/` | **Kiro CLI Pre-Registration Specs & Clean-Room Verification** (isolated from production `hedge-fund/src/`) | Offline / on-demand |
| `hedge-fund/handoff/` | **Cross-AI Handoff Queue** (`NEXT.md`, `PRE_REG_TEMPLATE.md`, `ops_YYYY-MM-DD.md`) | Updated after every stage |

---

## 2. Hard Safety Rules (NEVER VIOLATE)

1. **NO REAL-MONEY ORDERS:** Never connect live brokerage endpoints (e.g. non-paper `https://api.alpaca.markets`). All live automation is strictly virtual/paper.
2. **ARENA LOCK (18 SHA-256 LOCKED FILES + `state/`):** NEVER modify `state/` or any of these 18 files under `src/arena/` while the 30-day competition is active:
   - `coded_agents.py`, `llm_agents.py`, `style_agents.py`, `claude_rmp_agent.py`, `claude_rmp_params.json`, `kiro_pair_reversion_agent.py`, `kiro_pair_reversion_params.json`, `part_b_params.json`, `part_b_common.py`, `calendar_agents.py`, `allocation_agents.py`, `factor_agents.py`, `timing_agents.py`, `microstructure_agents.py`, `risk_manager.py`, `simulator.py`, `quantlab_agents.py`, `quantlab_params.json`.
3. **HEDGE-FUND LOCKS (NEVER MODIFY WITHOUT EXPLICIT USER APPROVAL + `trials.jsonl` RECORD + RED-TEAM APPROVAL + IMMUTABLE ANNOTATED GIT TAG):**
   - **Core v1.2 (`fund-lock-v1.2` @ `3621be12`) — 4 locked files:** `hedge-fund/config.json`, `hedge-fund/src/hedge_fund/engine.py`, `hedge-fund/src/hedge_fund/pods/cio_risk_allocator.py`, `hedge-fund/src/hedge_fund/pods/etf_vol_parity_pod.py`.
   - **Track #2 (`fund-lev-lock-v1.0` @ `f62b82af`; `v1.1` pending re-audit) — 3 locked files:** `hedge-fund/leveraged_config.json`, `hedge-fund/src/hedge_fund/leveraged_engine.py`, `hedge-fund/src/hedge_fund/pods/etf_vol_parity_pod.py`.
   - Never alter historical live NAV rows in `hedge-fund/state/fund_state.json` or `hedge-fund/state/leveraged_state.json`.
   - Never cut a lock tag (`fund-lock-*` / `fund-lev-lock-*`) before independent Red-Team approval.
4. **NO SILENT OVERFITTING / P-HACKING:**
   - Pre-register hypotheses, parameter grids (`<= 6` combinations), null benchmarks, and acceptance thresholds BEFORE running backtests.
   - Log EVERY research trial (PASS and FAIL alike) in `hedge-fund/audit/trials.jsonl`.
   - Every new alpha/satellite candidate MUST beat the `Core 70% + BIL 30%` null benchmark on Excess Sharpe over `BIL` and survive Non-Tech (`SPY/TLT/GLD`) + `26bp` stress.
   - `pod_fx_futures_trend` (Trial #1) and `Pod B Macro-TSMOM Cash` (Trial #15) are **REJECTED** (`budget: 0.0`).
5. **PURE PYTHON STDLIB UNDER `hedge-fund/src/`:** Keep production `hedge-fund/src/` 100% pure Python stdlib (zero `numpy`/`pandas` native DLLs — Windows Smart App Control blocks them locally).
6. **CI NO-PUSH WINDOW & WORKTREE ISOLATION:**
   - Never push to `main` during `22:00–22:35 UTC` (daily GitHub Actions bot commit window).
   - Run separate AIs in separate `git worktree` directories so concurrent tasks never move `HEAD` under an active audit.

---

## 3. 3-AI Role Separation & Write Permissions

| AI | Role | Allowed Writes | Hard Prohibitions |
| :--- | :--- | :--- | :--- |
| **Antigravity** *(prefer Gemini model for diversity)* | Builder · Integrator · Release | Feature branches (`feat/*`, `chore/*`); sole `main` merger, tagger & pusher (after user + Red-Team approval) | Never self-approves its own production changes |
| **Claude Code** | Red-Team Judge (Reject-by-Default) | `hedge-fund/audit/*.md` audit & review reports ONLY | Never modifies engine/config/state/workflows; never pushes or tags |
| **Kiro CLI** | Pre-Registration Spec Architect · Clean-Room Independent Verifier · Heavy Quant Research & Ops Triage | `.kiro/specs/`, `hedge-fund/cleanroom/`, `hedge-fund/handoff/ops_*.md` (on `spec/*`, `verify/*`, `research/*` branches) | Never opens `leveraged_engine.py` or `engine.py` during clean-room tasks; never pushes to `main`; never executes `--ack-*` overrides without human approval |

**Standard Pipeline:**  
`Kiro Pre-Reg Spec` → `Claude Pre-Mortem (cheap kill)` → `Antigravity Build` → `Kiro Clean-Room Re-Impl & Stat/Tax Stress` → `Claude Red-Team Audit` → `User Approval` → `Antigravity Atomic Merge + Tag + Push` → `Kiro Daily Ops Triage`.

---

## 4. Essential Local Commands (Windows)

- **Python venv:** `C:\trading\ai-trading-arena\.venv\Scripts\python.exe`
- **Offline Yahoo total-return cache (1993–2026):** `C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache`
- **Unit tests (ALWAYS use `discover -s tests` — `.venv/Lib/site-packages/arena.pth` shadows bare `tests/...` module paths):**
  ```powershell
  cd hedge-fund
  ..\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
  ```
- **Fail-closed audit & verification gates (Core and Track #2 are isolated):**
  ```powershell
  $env:PYTHONPATH="hedge-fund/src"
  .venv\Scripts\python.exe -m hedge_fund audit --check-only --remote origin
  .venv\Scripts\python.exe -m hedge_fund verify --remote origin
  .venv\Scripts\python.exe -m hedge_fund lev-audit --remote origin
  .venv\Scripts\python.exe -m hedge_fund lev-verify --remote origin
  ```
- **Console encoding on Korean Windows:** Set `PYTHONIOENCODING=utf-8` when redirecting non-ASCII output.

---

## 5. Epistemic & Communication Rules (All 3 AIs)

1. **Sources required:** Cite verified official sources for rates, regulations, and tax rules; mark anything unverified as `[미확인]`. Never fabricate numbers or claim verification of an unrun check.
2. **Zero sycophancy:** Proactively report the **weakest spot** and a **steelman counterargument** in every substantive analysis or proposal.
3. **2-Strike Reset Rule:** If fixing the same failure twice does not resolve it, stop looping and instruct the user to restart cleanly with lessons learned.
4. **Language & boundary:** Respond to the user in **Korean**, concise and result-first, strictly as engineering/quantitative research — never personalized investment advice.
