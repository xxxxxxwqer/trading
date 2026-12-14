# Cross-AI Handoff Queue (`NEXT.md`)

Updated: `2026-12-14`  
Read [`AGENTS.md`](../../AGENTS.md) before starting any task.

---

## Live Status Snapshot

- **`main`:** `83207a57` (Core v1.2 `fund-lock-v1.2` @ `3621be12`, Track #2 `fund-lev-lock-v1.0` @ `f62b82af`, GitHub Actions live & green)
- **`feat/track2-blocker3-v1.1`:** `8b0d381f` — **Under active Claude Code Red-Team re-audit** (`RED_TEAM_AUDIT_track2_v1_1_reaudit.md` pending)
- **`chore/three-ai-setup`:** 3-AI rules (`AGENTS.md`), Kiro steering/agents (`.kiro/`), Clean-Room Spec, Handoff queue & worktree script (ready to merge once Claude finishes)

---

## Active Assignments by AI

### 1. Claude Code — Red-Team Judge (IN PROGRESS)
- **Active Task:** Re-audit `feat/track2-blocker3-v1.1` @ `8b0d381f` against 3 blockers from `RED_TEAM_AUDIT_track2_v1_1.md`; save `hedge-fund/audit/RED_TEAM_AUDIT_track2_v1_1_reaudit.md`.
- **Queued Next:** Review 3-AI operating model (`REVIEW_three_ai_operating_model.md`) + Pre-Mortem attack on Kiro's Spec #2 (Smooth-Throttle Turnover Reduction) before Antigravity builds it.

### 2. Kiro CLI — Heavy Quant Clean-Room, Net-Return Engine & Pre-Reg Specs (READY NOW)
Work in an isolated worktree (`C:\trading\ai-trading-arena-kiro`, branch `verify/kiro-cleanroom-track2`) so `C:\trading\ai-trading-arena` is never touched while Claude audits.

1. **[HARD TASK #1 — START NOW] Zero-Code-Peek Clean-Room Track #2 v1.1 + Korean Realized-CGT / FX / Block-Bootstrap Engine**
   - **Agent:** `quant-cleanroom` (`.kiro/agents/quant-cleanroom.md`)
   - **Inputs ONLY:** `hedge-fund/cleanroom/specs/TRACK2_V1_1_CLEANROOM_SPEC.md` + local Yahoo cache (`C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache`). **NEVER open `leveraged_engine.py`, `etf_vol_parity_pod.py`, or `track2_independent_verifier.py`.**
   - **Deliverables under `hedge-fund/cleanroom/`:**
     1. Pure-stdlib clean-room share+cash engine matching Track #2 v1.1 spec across all 6 sleeves (`8bp`, `26bp`, `Non-Tech 8bp`, `Non-Tech+26bp`, `2022–2026`, `60/40 SPY/IEF`, synthetic crashes `-35.05% / -45% / -55%`, bad `TLT` low tick).
     2. **True Korean After-Tax + FX Spread Simulator:** moving-average cost basis realized `22%` CGT (above `2.5M KRW/yr` annual basic deduction, quantifying tax-deferral loss from turnover!), non-deductible IBKR margin interest (`소득세법 제97조·시행령 제163조`), `15%` US dividend withholding sensitivity on `BIL`, and `0 / 5 / 15 / 50 bp` KRW/USD FX spread sensitivity.
     3. **Statistical Significance Library (pure stdlib):** Politis–Romano Stationary Block-Bootstrap (`B >= 1,000`, `L = 20`) + Bailey–López de Prado Deflated Sharpe Ratio (`DSR`, `N = 17`) + PSR.
     4. Report: `hedge-fund/cleanroom/KIRO_CLEANROOM_TRACK2_REPORT.md` + unit tests passing via `.venv\Scripts\python.exe -m unittest discover`.

2. **[HARD TASK #2 — NEXT] Pre-Registered Spec: Smooth-Throttle / Hysteresis Turnover Reduction (`Core v1.3` / `Track #2 v1.2` Candidate)**
   - **Agent:** `quant-research-spec` (`.kiro/agents/quant-research-spec.md`)
   - **Why:** Trial #7 & #17 proved turnover (`6x–12.5x`) and cliff-edge throttles (`-5/-10%`, `-15/-24%`) destroy `2.4–4.4%p/yr` at `26bp`, kill Korean CGT tax-deferral, and create boundary chaos (Mode B cliffs).
   - **Pre-Reg Constraints:** Grid `<= 6` parameter points locked in `.kiro/specs/smooth-throttle-turnover/requirements.md` BEFORE any backtest; must improve `26bp` net-of-Korean-CGT CAGR AND Sharpe vs `Core v1.2` / `Track #2 v1.1` WITHOUT worsening MDD by `> 1.5%p`, and survive Non-Tech + 26bp + block-bootstrap `p < 0.05`. Send spec to Claude Code for cheap Pre-Mortem BEFORE implementation.

3. **[HARD TASK #3 — AFTER #2] Pre-Registered Spec: True Uncorrelated Inflation/Rate-Hike Sleeve (Must Beat `Core 70% + BIL 30%`)**
   - **Agent:** `quant-research-spec`
   - **Why:** Track #2 & Core underperform in 2022–2026 (`TLT` + equity crash together).
   - **Hard Gate:** Must use liquid US ETFs (no synthetic data), grid `<= 6`, positive Excess Sharpe over `BIL`, true date-aligned correlation `< 0.25`, beat `Core 70% + BIL 30%` null benchmark (`SR 1.12`, `MDD -9.37%` on 18.5y) AND improve `2022–2026` & Non-Tech `26bp` net-of-tax Sharpe with block-bootstrap `p < 0.05`.

### 3. Antigravity — Builder & Release Integrator (WAITING ON CLAUDE VERDICT)
- **Next Action:** Once Claude Code returns `CONDITIONAL` or `APPROVE` on `8b0d381f`, execute `hedge-fund/audit/TRACK2_V1_1_MIGRATION_RUNBOOK.md` outside `22:00–22:35 UTC` (merge `feat/track2-blocker3-v1.1` + `chore/three-ai-setup`, run `lev-migrate --refresh-hashes` + `lev-render`, cut `fund-lev-lock-v1.1`, atomic push, confirm `verify --remote origin` & `lev-verify --remote origin`).
