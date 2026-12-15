# Cross-AI Status Board (`NEXT.md`)

Updated: `2026-12-15`  
**Note:** This file is a human-readable status snapshot only — **NOT** an autonomous instruction channel. Task scope always comes explicitly from the user. See [`AGENTS.md`](../../AGENTS.md) for canonical rules.

---

## Live Production Snapshot (All Fail-Closed Remote Gates GREEN)

- **Core v1.2:** Locked to **`fund-lock-v1.2` @ `3621be12`** (4/4 files verified, 38/38 tests PASS, live NAV drift `0.0012%`)
- **Track #2 v1.1:** Locked to **`fund-lev-lock-v1.1` @ `c9a93b19`** (3/3 files verified, 28/28 tests PASS, Claude `APPROVE` on `54eb5b87`, live 6×6 NAV drift `0.0015%`)
- **AI Trading Arena:** 18 SHA-256 locked files + `state/` + `.github/workflows/trading_cycle.yml` untouched (live paper competition running automatically; Day 30 projected **`2027-01-08`**)
- **Automation:** GitHub Actions runs Core + Track #2 every NYSE weekday (`22:15 UTC` / `07:15 KST`; optional external `workflow_dispatch` cron recommended in `OPS_EXTERNAL_CRON_AND_DEADMAN.md` to eliminate 8–13h free-runner cron delay)

---

## Project Closure Deliverables (`2026-12-15` — Zero Locked Files Touched)

1. **Claude Pre-Mortem Recorded (`37c93414`):**
   - [`hedge-fund/audit/PREMORTEM_master_roadmap_xy.md`](../audit/PREMORTEM_master_roadmap_xy.md) committed untouched.
2. **Closure 1 — 0-Commit Unified Ops Console & External Cron / Dead-Man Guide:**
   - [`docs/ops/index.html`](../../docs/ops/index.html) (live at https://xxxxxxwqer.github.io/trading/ops/) — zero extra commits / zero Pages churn; fetches only the 3 small `state/*.json` files directly from `raw.githubusercontent.com`; evaluates true freshness via `last_processed_date` vs 2026–2027 NYSE holiday calendar (never `last_updated_utc`); includes manual-only GitHub Actions history button, Arena `luck_vs_skill` disclaimer, and built-in 8-case NYSE self-test.
   - [`hedge-fund/handoff/OPS_EXTERNAL_CRON_AND_DEADMAN.md`](OPS_EXTERNAL_CRON_AND_DEADMAN.md) — exact external `workflow_dispatch` trigger for `hedge_fund_daily.yml`, GitHub-external Dead-Man freshness monitoring, Fine-Grained PAT security checklist, and Day-30 freeze rules.
3. **Closure 2 — Pre-Registered Arena 30-Day Operational Post-Mortem (Sealed Before Completion):**
   - Spec: [`hedge-fund/research/specs/arena_30d_postmortem_spec.md`](../research/specs/arena_30d_postmortem_spec.md) (`v1.0-sealed`, SHA-256 LF `b127ac414d9e50bc...`)
   - Read-only script: [`scripts/arena_30d_postmortem.py`](../../scripts/arena_30d_postmortem.py) (SHA-256 LF `4b022a8c24620543...`) + unit tests [`scripts/test_arena_30d_postmortem.py`](../../scripts/test_arena_30d_postmortem.py) (`5/5 PASS`)
   - Enforces `COMPETITION_IN_PROGRESS_GUARD` (exit `2`) before Day 30; reconstructs full Day 1–30 `state/llm_cycle_logs.json` from git history via `git cat-file --batch`; isolates `ctrl_spy` / `ctrl_random` / `megacap5_hold` from active cohorts; computes zero-skill null benchmarks & 80%-power MDE; prohibits citing Arena dashboard's broken `luck_vs_skill`.
   - **Single Canonical Run Command (on/after `2027-01-08` once Day 30 closes):**
     ```powershell
     C:\trading\ai-trading-arena\.venv\Scripts\python.exe C:\trading\ai-trading-arena\scripts\arena_30d_postmortem.py --out-md C:\trading\ai-trading-arena\hedge-fund\audit\ARENA_30D_POSTMORTEM.md --out-json C:\trading\ai-trading-arena\hedge-fund\audit\ARENA_30D_POSTMORTEM.json
     ```

---

## Completed Research Closures (Trials `#19–#25`)

- **Trial `#19` (Kiro Clean-Room v2 + KR Moving-Avg CGT):** Verified Track #2 v1.1 after-tax 8bp ranking; no sleeve beats Monthly 60/40 on Sharpe (`p=0.32..0.64`).
- **Trial `#20–#23` (Turnover 6-Grid, 9-ETF Inflation Sleeve, `d21_linear` Production-Parity):** All **`REJECT`**.
- **Trial `#24` (`03ed9983`, SEALED before coding) → Trial `#25` (`425b1851`, C-2 Macro · Credit · Vol Term-Structure — `0/6 MECHANICAL REJECT`):**
  - Full `AGENTS.md` Rule 4 protocol (Claude Pre-Mortem -> 3-vendor frozen snapshot -> pre-registered seal -> single run). Bond sleeves `B1–B3` `0/7` each; strongest macro overlay `A3` `4/7` failed `G1`/`G2`/`G4` (`p_holm=0.678`, `DSR96=0.343`; Monthly 60/40 26bp FIFO AT `8.39% / ExSR 0.749` beat all).

---

## Current Standing Mode (Clean Project Closure — Track A Standby)

- **Default Standing Mode (`Track A`):** Keep locked `Core v1.2` (`fund-lock-v1.2`), `Track #2 v1.1` (`fund-lev-lock-v1.1`), and `AI Trading Arena` running untouched to accumulate genuine live OOS data. **Do NOT rewrite/squash git history** before Day-30 Arena completion (`2027-01-08`).
- **Next Scheduled Event:** `2027-01-08` (projected Arena Day 30 close) -> execute sealed `scripts/arena_30d_postmortem.py` once -> decide next phase based on accumulated live evidence.
- **Claude Code & Kiro CLI:** Both resting (`0` token burn).
