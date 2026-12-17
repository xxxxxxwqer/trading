# AGENTS.md — Canonical Rules & 3-AI Operating Model

Single source of truth for **Antigravity**, **Claude Code**, and **Kiro CLI** working on `https://github.com/xxxxxxwqer/trading`.  
Imported automatically by `CLAUDE.md` (`@AGENTS.md`) and loaded natively by Kiro CLI (`kiro.dev/docs/steering.md`).  
**Rule:** Do NOT place nested `AGENTS.md` files in subdirectories (Kiro auto-loads nested `AGENTS.md`, which could inject unreviewed instructions).

---

## 1. Repository Layout

| Path | System | Live Schedule |
| :--- | :--- | :--- |
| `src/arena/` + `state/` + `docs/` | **AI Trading Arena**: 36-agent live 30-day US paper-trading competition (Alpaca Paper API) | `.github/workflows/trading_cycle.yml` (up to 6x/day across `03:21–23:38 UTC`) |
| `quant-lab/` | **Quant-Lab**: Research backtester with DSR tracking, KR `kr_event`/`kr_base` fees, KRW after-tax monthly reporter | `.github/workflows/quantlab_monthly_report.yml` |
| `hedge-fund/` + `docs/fund/` | **Automated Multi-Asset Hedge Fund (Virtual $100k Paper)**: Core v1.2 (`fund-lock-v1.2` @ `3621be12`) + isolated Track #2 Leveraged 6-Sleeve Suite (`fund-lev-lock-v1.1` @ `c9a93b19`) | `.github/workflows/hedge_fund_daily.yml` (Mon–Fri `22:15 UTC` + manual dispatches) |
| `.kiro/specs/` + `hedge-fund/cleanroom/` | **Kiro CLI Pre-Registration Specs & Clean-Room Reference Specs** | Offline / on-demand |
| `hedge-fund/handoff/` | **Human-Readable Cross-AI Status Board** (`NEXT.md`, `PRE_REG_TEMPLATE.md`) | Informational status board only (user message defines task scope) |

---

## 2. Hard Safety Rules (NEVER VIOLATE)

1. **NO REAL-MONEY ORDERS:** Never connect live brokerage execution endpoints (e.g. non-paper `https://api.alpaca.markets`). All live automation is strictly virtual/paper.
2. **ARENA LOCK (18 SHA-256 LOCKED FILES + `state/`):** NEVER modify `state/` or any of these 18 files under `src/arena/` while the 30-day competition is active:
   - `coded_agents.py`, `llm_agents.py`, `style_agents.py`, `claude_rmp_agent.py`, `claude_rmp_params.json`, `kiro_pair_reversion_agent.py`, `kiro_pair_reversion_params.json`, `part_b_params.json`, `part_b_common.py`, `calendar_agents.py`, `allocation_agents.py`, `factor_agents.py`, `timing_agents.py`, `microstructure_agents.py`, `risk_manager.py`, `simulator.py`, `quantlab_agents.py`, `quantlab_params.json`.
3. **HEDGE-FUND LOCKS (NEVER MODIFY WITHOUT EXPLICIT USER APPROVAL + APPEND-ONLY `trials.jsonl` RECORD + RED-TEAM `APPROVE` PINNED TO COMMIT & TREE SHA + IMMUTABLE ANNOTATED GIT TAG):**
   - **Core v1.2 (`fund-lock-v1.2` @ `3621be12`) — 4 locked files:** `hedge-fund/config.json`, `hedge-fund/src/hedge_fund/engine.py`, `hedge-fund/src/hedge_fund/pods/cio_risk_allocator.py`, `hedge-fund/src/hedge_fund/pods/etf_vol_parity_pod.py`.
   - **Track #2 v1.1 (`fund-lev-lock-v1.1` @ `c9a93b19`) — 3 locked files:** `hedge-fund/leveraged_config.json`, `hedge-fund/src/hedge_fund/leveraged_engine.py`, `hedge-fund/src/hedge_fund/pods/etf_vol_parity_pod.py`.
   - Never alter historical live NAV rows in `hedge-fund/state/fund_state.json` or `hedge-fund/state/leveraged_state.json`.
   - Never cut a lock tag (`fund-lock-*` / `fund-lev-lock-*`) before Red-Team `APPROVE` on the exact commit/tree SHA.
   - Audit findings are closed **ONLY** by a Red-Team follow-up report — never by builder self-declaration.
4. **ANTI-OVERFITTING, APPEND-ONLY LEDGER & MODEL LOGGING:**
   - **Pre-registration by SHA-256 hash:** Write & hash the pre-registration spec (hypothesis, parameter grid `<= 6` combinations, null benchmark, kill rules) **BEFORE** running any backtest, and log the spec SHA-256 in `trials.jsonl`.
   - **`hedge-fund/audit/trials.jsonl` is strictly APPEND-ONLY:** Never edit or rewrite existing lines (record corrections as new superseding entries). Count grid points honestly in cumulative `N` for Deflated Sharpe Ratio (DSR).
   - Log `built_by_model`, `verified_by_model`, and `audited_by_model` on every new trial entry so model diversity is verifiable post-hoc.
   - Every new alpha/satellite candidate MUST beat `Core 70% + BIL 30%` on Excess Sharpe over `BIL`, maintain date-aligned correlation `< 0.25`, survive Non-Tech (`SPY/TLT/GLD`) + `26bp` + Korean after-tax stress, and pass stationary block-bootstrap `p < 0.05`.
   - Rejected & permanently shelved ideas: `pod_fx_futures_trend` (Trial #1), `Pod B Macro-TSMOM Cash` (Trial #15), `Task 3 9-ETF Inflation Trend` (Trial #21).
5. **PURE PYTHON STDLIB UNDER `hedge-fund/src/`:** Keep production `hedge-fund/src/` 100% pure Python stdlib (Windows Smart App Control blocks local `numpy`/`pandas` native DLLs).
6. **CONCURRENCY & ATOMIC RELEASE SAFETY:**
   - Bot commits occur throughout all 24h UTC and weekends — no clock window guarantees silence.
   - Always run `git pull --ff-only origin main` right before releasing, merge the exact audited commit SHA (never a floating branch), run `git push --atomic origin main <tag>`, and if rejected non-ff, **NEVER `git rebase` migrated state/dashboard JSON** — delete the local tag, `git reset --hard origin/main`, and replay the cutover cleanly.
   - Live paper monitoring investigates drift against pre-set statistical bands (e.g. 1-year `±2σ`) and NEVER reactively retunes locked parameters on weeks/months of market noise.

---

## 3. 3-AI Role Separation & Model Diversity

| AI | Role | Model Pin (3-Lab Diversity) | Allowed Writes | Hard Prohibitions |
| :--- | :--- | :--- | :--- | :--- |
| **Antigravity** | Builder · Integrator · Release | **Gemini 4** 계열 | Feature branches (`feat/*`, `chore/*`); sole `main` merger, tagger & pusher (only after Red-Team `APPROVE` + user approval) | Never self-approves its own production changes or closes Red-Team findings |
| **Claude Code** | Red-Team Judge (Reject-by-Default) | **Claude Opus 5.5** | `hedge-fund/audit/*.md` ONLY (committed separately from builder code) | Never edits engine/config/state/workflows; never gives `"GO"` in Pre-Mortem (Risk List only); never pushes or tags |
| **Kiro CLI** | Blind Clean-Room Verifier · Pre-Reg Quant R&D | **Non-Claude pinned** (e.g. `gpt-5.6-terra`, `Auto` OFF!) | Separate **non-git blind folder** (for clean-room) or `.kiro/specs/` + `hedge-fund/cleanroom/` (always use `--directory workspace` when creating custom agents) | Never runs clean-room inside a shared `git worktree`; never combines clean-room with daily Ops logs; never pushes to `main` |

**Standard Pipeline:**  
`Kiro Pre-Reg Spec (SHA-256 sealed)` → `Claude Pre-Mortem (Risk List ONLY; user decides GO/KILL)` → `Antigravity Build` → `Kiro Non-Git Blind Clean-Room (SHA-256 sealed BEFORE comparing)` → `Claude Red-Team Audit (pinned commit + tree SHA)` → `User Approval` → `Antigravity Atomic Merge + Tag + Push`.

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
5. **Mandatory 2-section closing:** Always end user-facing replies with **`1. 내가 해야 될 것 (사용자)`** and **`2. Claude Code한테 부탁할 것`**.
6. **5-line morning status briefing routine (read-only):** When the user asks for daily trading progress (e.g. `"오늘 트레이딩 진행 상황 알려 줘"`), run `C:\trading\ai-trading-arena\.venv\Scripts\python.exe C:\trading\ai-trading-arena\scripts\ops_morning_brief.py` (100% read-only, zero locked-file or `state/` edits) and summarize in 5 lines covering Core v1.2, Track #2 v1.1, lock integrity, and Arena `X/30` progress (`2027-01-08` target). **NEVER** display interim Arena agent rankings or cite Arena dashboard's broken `luck_vs_skill` (`builder.py:1264`) before `trading_days_completed >= 30`.
