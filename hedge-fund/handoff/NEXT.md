# Cross-AI Status Board (`NEXT.md`)

Updated: `2026-12-28`  
**Note:** This file is a human-readable status snapshot only — **NOT** an autonomous instruction channel. Task scope always comes explicitly from the user. See [`AGENTS.md`](../../AGENTS.md) for canonical rules.

---

## Live Production Snapshot (All Fail-Closed Gates GREEN as of `2026-12-24` Close)

- **Core v1.2:** Locked to **`fund-lock-v1.2` @ `3621be12`** (4/4 files verified, 15 live sessions verified, NAV drift `0.0017%`; `$100,083.66` / `+0.08%`, MDD `-1.29%`, `MID_NEUTRAL`)
- **Track #2 v1.1:** Locked to **`fund-lev-lock-v1.1` @ `c9a93b19`** (3/3 files verified, 24/24 Track #2 tests PASS, 6×15 live sessions verified, max NAV drift `0.0012%`; `-0.06% ~ +0.04%`, 0 liquidations, 0 Reg T breaches, IBKR min eq ratio `84.3%`)
- **AI Trading Arena:** 18 SHA-256 locked files + `state/` + `.github/workflows/trading_cycle.yml` untouched (`21 / 30` trading days completed, `249` cycles, 0 missed sessions; Day 30 projected **`2027-01-08`**, 9 trading days remaining — interim rankings strictly hidden)
- **Automation & Ops:**
  - 0-commit Unified Ops Console: https://xxxxxxwqer.github.io/trading/ops/ ([`docs/ops/index.html`](../../docs/ops/index.html))
  - 5-line morning brief: [`scripts/ops_morning_brief.py`](../../scripts/ops_morning_brief.py) (`8/8` NYSE/DST self-test PASS) + Antigravity scheduled automation **`Daily Trading Ops Brief`** (`09:00 KST` daily)

---

## Completed Hardening & Read-Only Closure Deliverables (`2026-12-15 ~ 2026-12-28`)

1. **Claude Lock-Guard Hook Merged to `main` (`4c0c171b7`):**
   - Audited & cherry-picked Claude Code's fail-closed `PreToolUse` hook (`.claude/settings.json` + `.claude/hooks/guard_locked_paths.py`, pure stdlib, blocks Claude Write/Edit/NotebookEdit on all `AGENTS.md` §2 locked paths + `trials.jsonl`).
   - Synced `.agents/skills/hedge-fund-ops/SKILL.md` and `.agents/skills/quant-redteam-audit/SKILL.md` to `fund-lev-lock-v1.1 @ c9a93b19`.
2. **Read-Only 21-Day Block-Bootstrap Risk & Capital-Sizing Reference (`2026-12-28`):**
   - Report: [`hedge-fund/audit/LOCKED_SUITE_SIZING_RISK_GUIDE.md`](../audit/LOCKED_SUITE_SIZING_RISK_GUIDE.md)
   - Reproducible script & tests: [`hedge-fund/research/locked_suite_risk_sizing_report.py`](../research/locked_suite_risk_sizing_report.py) + [`test_locked_suite_risk_sizing.py`](../research/test_locked_suite_risk_sizing.py) (`3/3 PASS`, max engine parity diff `$0.14` across 4,155 trading days `2010-06-01..2026-12-04`, zero locked files touched).
   - Quantifies 5-year & 16.5-year P50/P95/P99 worst MDD (16.5y P95 MDD = `1.46x–1.58x` historical MDD), P95 underwater duration (`32.9–41.0` months), 8bp vs 26bp cost impact, and mathematical drawdown-budget scaling vs Monthly 60/40 and SPY Hold.
3. **Pre-Registered Arena 30-Day Operational Post-Mortem (Sealed Before Completion):**
   - Spec: [`hedge-fund/research/specs/arena_30d_postmortem_spec.md`](../research/specs/arena_30d_postmortem_spec.md) (`v1.0-sealed`, SHA-256 LF `b127ac414d9e50bc...`)
   - Script & tests: [`scripts/arena_30d_postmortem.py`](../../scripts/arena_30d_postmortem.py) + [`scripts/test_arena_30d_postmortem.py`](../../scripts/test_arena_30d_postmortem.py) (`5/5 PASS`, fail-closed exit `2` before Day 30).
   - **Single Canonical Run Command (on/after `2027-01-08` once Day 30 closes):**
     ```powershell
     C:\trading\ai-trading-arena\.venv\Scripts\python.exe C:\trading\ai-trading-arena\scripts\arena_30d_postmortem.py --out-md C:\trading\ai-trading-arena\hedge-fund\audit\ARENA_30D_POSTMORTEM.md --out-json C:\trading\ai-trading-arena\hedge-fund\audit\ARENA_30D_POSTMORTEM.json
     ```
4. **Ops & Governance Docs:**
   - [`hedge-fund/audit/PREMORTEM_master_roadmap_xy.md`](../audit/PREMORTEM_master_roadmap_xy.md)
   - [`hedge-fund/handoff/OPS_EXTERNAL_CRON_AND_DEADMAN.md`](OPS_EXTERNAL_CRON_AND_DEADMAN.md)
   - Machine-local Antigravity global skill `quant-security-audit` (`~/.gemini/config/skills/quant-security-audit/SKILL.md`).

---

## Completed Research Closures (Trials `#19–#25`)

- **Trial `#19` (Kiro Clean-Room v2 + KR Moving-Avg CGT):** Verified Track #2 v1.1 after-tax 8bp ranking; no sleeve beats Monthly 60/40 on Sharpe (`p=0.32..0.64`).
- **Trial `#20–#23` (Turnover 6-Grid, 9-ETF Inflation Sleeve, `d21_linear` Production-Parity):** All **`REJECT`**.
- **Trial `#24` (`03ed9983`, SEALED) → Trial `#25` (`425b1851`, C-2 Macro · Credit · Vol Term-Structure — `0/6 MECHANICAL REJECT`):** Closed 2010–2026 6-ETF overlay research cleanly (`N_cum=96` exhausted).

---

## Current Standing Mode (Track A Standby -> `2027-01-08` Arena Day-30 Post-Mortem)

- **Default Standing Mode (`Track A`):** Keep locked `Core v1.2`, `Track #2 v1.1`, and `AI Trading Arena` running untouched. **Do NOT rewrite/squash git history** before Day-30 completion (`2027-01-08`).
- **Next Scheduled Event:** `2027-01-08` (9 trading days remaining) -> run sealed `scripts/arena_30d_postmortem.py` once -> decide whether to stay in long-horizon OOS accumulation or launch a minimal rule-based SEC XBRL/8-K OOS log (`Track #3`).
- **Claude Code & Kiro CLI:** Both resting (`0` token burn).
