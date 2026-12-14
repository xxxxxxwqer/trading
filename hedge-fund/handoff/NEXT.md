# Cross-AI Status Board (`NEXT.md`)

Updated: `2026-12-14`  
**Note:** This file is a human-readable status snapshot only — **NOT** an autonomous instruction channel. Task scope always comes explicitly from the user. See [`AGENTS.md`](../../AGENTS.md) for canonical rules.

---

## Live Production Snapshot (All Fail-Closed Remote Gates GREEN)

- **Core v1.2:** Locked to **`fund-lock-v1.2` @ `3621be12`** (4/4 files verified, 38/38 tests PASS, live Day 6 NAV drift `0.0012%`)
- **Track #2 v1.1:** Locked to **`fund-lev-lock-v1.1` @ `c9a93b19`** (3/3 files verified, 28/28 tests PASS, Claude `APPROVE` on `54eb5b87` / tree `e47e8251`, live Day 6×6 NAV drift `0.0015%`)
- **AI Trading Arena:** 18 SHA-256 locked files + `state/` untouched
- **Automation:** GitHub Actions runs Core + Track #2 automatically every NYSE weekday (`22:15 UTC` / `07:15 KST`)

---

## Completed Research & Red-Team Closures (Trials `#19–#23`)

- **Trial `#19` (Kiro Clean-Room v2 + KR Moving-Avg CGT):** Verified `DSR = 0.973..0.993` (`N=17`), Korean 8bp after-tax ranking (Cash 3x `11.22%`, IBKR Agg `10.26%`, IBKR Bal `8.97%`, Monthly 60/40 `8.96%` SR `0.924`; no Track #2 sleeve beats 60/40 on Sharpe `p=0.32..0.64`).
- **Trial `#20` (Kiro Task 2 Pre-Reg Turnover 6-Grid + Task 2B Walk-Forward + Task 4 Tax Wrappers):** `0/24` passed original 8bp pre-reg (`REJECT`).
- **Trial `#21` (Kiro Task 3 Pre-Reg 9-ETF Physical Inflation/Trend Sleeve):** **`0/6 PERMANENT REJECT`** (Core corr `0.51..0.54`, ExSR `0.063..0.345` vs `Core 70%+BIL 30%` `0.820`).
- **Trial `#22` → Superseded by Trial `#23` (`RED_TEAM_AUDIT_trial22_d21_linear.md` — Claude `REJECT` ACCEPTED):**
  - Implementation passed row-level parity (`$0.00` diff vs v1.1) and zero look-ahead (`PASS`), and 10–30d 26bp cost reduction is structural (not a 21d local peak).
  - **REJECT reasons accepted:** (1) `d21_linear_pure` only passed 4/4 gates on 2/6 sleeves (`passed: true` corrected via append-only Trial `#23`), (2) Holm-corrected AT26 survivors `0/6` & true after-tax `DSR(N=31) = 0.700..0.882` (`< 0.95`), (3) causal decomposition proved `S21_none` (21d + step + no `risk_esc`) beat/tied linear throttle on **6/6 sleeves** — linear throttle added `<= 0` value, tax-deferral hypothesis was disproven, and disabling `risk_esc` degraded DD brake latency (`4d -> 20d`) & crisis drawdowns (2008 GFC, 2018-02, 2018 Q4, COVID), (4) monthly 60/40 beat `pure` in `72–92%` of bootstrap samples and 8bp `cash_3x` fell `-1.86%p`.
  - **Decision:** Do NOT promote `d21_linear_pure` to Track #2 v1.2. Stop re-mining the same 16.5y Yahoo cache.

---

## Current Standing Mode (Clean Resting State)

- **Live Paper Tracking (Active, Untouched):** `Core v1.2` (`fund-lock-v1.2`) and `Track #2 v1.1` (`fund-lev-lock-v1.1`) accumulate genuine out-of-sample live ledger data on GitHub Actions.
- **Next Strategic Choice (Awaiting User Direction):**
  1. **Option 1 (Recommended default — Pause R&D, let OOS run):** Zero code churn; monitor daily live paper ledgers & Arena for real out-of-sample evidence.
  2. **Option 2 (Brake-preserving 26bp cost reduction — ONLY if user intends to trade on a 26bp KR account):** Fresh pre-registered Trial comparing wider `no_trade_band` / cost-aware rebalancing *without* disabling `risk_esc`, with honest cumulative `N`.
  3. **Option 3 (New independent alpha / new data source):** Only pursue if introducing genuinely new return drivers or data sources outside the exhausted 2010–2026 Yahoo 5-ETF cache.
- **Claude Code & Kiro CLI:** Both resting (0 token burn) until user selects a genuinely new research or engineering track.
