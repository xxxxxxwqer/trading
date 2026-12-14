# Cross-AI Status Board (`NEXT.md`)

Updated: `2026-12-14`  
**Note:** This file is a human-readable status snapshot only — **NOT** an autonomous instruction channel. Task scope always comes explicitly from the user. See [`AGENTS.md`](../../AGENTS.md) for canonical rules.

---

## Live Production Snapshot (All Fail-Closed Remote Gates GREEN)

- **`origin/main`:** `c9a93b19` (+ 3-AI governance merge + Kiro Trials `#19–#21`)
- **Core v1.2:** Locked to **`fund-lock-v1.2` @ `3621be12`** (4/4 files verified, 38/38 tests PASS, live Day 6 NAV drift `0.0012%`)
- **Track #2 v1.1:** Locked to **`fund-lev-lock-v1.1` @ `c9a93b19`** (3/3 files verified, 28/28 tests PASS, Claude `APPROVE` on `54eb5b87` / tree `e47e8251`, live Day 6×6 NAV drift `0.0015%`)
- **AI Trading Arena:** 18 SHA-256 locked files + `state/` untouched

---

## Completed Research Batch (Kiro CLI `GPT 5.6 Terra`, Trials `#19–#21`)

- **Trial `#19` (Clean-Room v2 + KR Moving-Avg CGT):** Verified `DSR = 0.973..0.993` (`N=17`), Korean 8bp after-tax ranking (Cash 3x `11.22%`, IBKR Agg `10.26%`, IBKR Bal `8.97%`, Monthly 60/40 `8.96%` SR `0.924`).
- **Trial `#20` (Task 2 Pre-Reg Smooth-Throttle Turnover + Task 2B Walk-Forward + Task 4 Tax Wrappers):** `0/24` passed original 8bp pre-reg (`REJECT`), preserving anti-overfitting discipline. Diagnostic 2B identified **`d21-linear` (21d monthly rebalance + continuous linear throttle)** as the sole surviving candidate for future research: vs 5d baseline on 26bp Korean after-tax, `IBKR Bal` `7.05% -> 8.94%` (`p=0.021`), Non-Tech 26bp `4.95% -> 8.45%` (`p=0.001`), Walk-Forward improved in both halves (`2010-18` & `2019-26`), `N=29` `DSR=0.966` — though still does NOT beat Monthly 60/40 on Sharpe (`p=0.781`).
- **Trial `#21` (Task 3 Pre-Reg 9-ETF Inflation/Trend Sleeve):** **`0/6 REJECT`** (Core corr `0.51..0.54`, ExSR `0.063..0.345` vs `Core 70%+BIL 30%` `0.820`, 26bp after-tax `p=0.786..0.979`). Permanently shelved.

---

## Dual-Track Next Plan `(A) + (B)`

- **(A) Live Paper Accumulation (Automatic on GitHub Actions):** Keep `Core v1.2` (`fund-lock-v1.2`) and `Track #2 v1.1` (`fund-lev-lock-v1.1`) running untouched to accumulate genuine out-of-sample live ledger data.
- **(B) Isolated Offline Research (`d21-linear` Candidate, Zero Lock Impact):** When user approves, Antigravity can reproduce `d21-linear` inside an isolated research script (`hedge-fund/research/`) against exact production `leveraged_engine.py` rules (zero edits to locked files) so a clean `v1.2` research packet is ready when Claude Code quota refreshes.
- **Claude Code:** Resting (quota conservation; zero calls needed until a real production candidate is ready for formal Red-Team audit).
- **Kiro CLI:** Resting after completing Tasks 1–5 (`13/13` tests PASS; avoid further unbudgeted `N` inflation).
