# Cross-AI Status Board (`NEXT.md`)

Updated: `2026-12-15`  
**Note:** This file is a human-readable status snapshot only — **NOT** an autonomous instruction channel. Task scope always comes explicitly from the user. See [`AGENTS.md`](../../AGENTS.md) for canonical rules.

---

## Live Production Snapshot (All Fail-Closed Remote Gates GREEN)

- **Core v1.2:** Locked to **`fund-lock-v1.2` @ `3621be12`** (4/4 files verified, 38/38 tests PASS, live Day 6 NAV drift `0.0012%`)
- **Track #2 v1.1:** Locked to **`fund-lev-lock-v1.1` @ `c9a93b19`** (3/3 files verified, 28/28 tests PASS, Claude `APPROVE` on `54eb5b87`, live Day 6×6 NAV drift `0.0015%`)
- **AI Trading Arena:** 18 SHA-256 locked files + `state/` untouched (live paper competition running automatically)
- **Automation:** GitHub Actions runs Core + Track #2 every NYSE weekday (`22:15 UTC` / `07:15 KST`)

---

## Completed Research Closures (Trials `#19–#25`)

- **Trial `#19` (Kiro Clean-Room v2 + KR Moving-Avg CGT):** Verified Track #2 v1.1 after-tax 8bp ranking; no sleeve beats Monthly 60/40 on Sharpe (`p=0.32..0.64`).
- **Trial `#20–#23` (Turnover 6-Grid, 9-ETF Inflation Sleeve, `d21_linear` Production-Parity):** All **`REJECT`**.
- **Trial `#24` (SEALED before coding @ `03ed9983`) → Trial `#25` (C-2 Macro · Credit · Vol Term-Structure Study — `0/6 MECHANICAL REJECT`):**
  - Followed full `AGENTS.md` Rule 4 protocol: Claude Pre-Mortem (`PREMORTEM_trial24_c2.md`) -> 6 Critical + 8 Recommended fixes -> frozen 3-vendor snapshot (Yahoo raw+`events=div,split`, CBOE `VIX/VIX3M`, FRED `DFF/T10Y2Y/VIXCLS`, bundle `496243ec...`) -> committed & pushed `Trial #24 SEALED` BEFORE writing backtest code.
  - Verified `$0.00` row-level parity vs locked `Core v1.2` (including live-signal baseline) and bit-identical pre-`2020-03-16` look-ahead on both pre-tax and symmetric causal FIFO after-tax ledgers (`6/6` unit tests PASS).
  - **Key scientific verdict (`0/6 PASS`):**
    - Zero-equity bond sleeves (`B1–B3`): **`0/7`** each under symmetric 15% dividend withholding; lost to `70% Core + 30% BIL` Null and correlated `0.48–0.65` with Core during 2022 rate shocks.
    - Macro overlays (`A1–A3`): `A3` (combined overlay + 21d + active DD brake) was strongest (`4/7` gates, `26bp AT 4.31% / ExSR 0.515` vs Core `3.65% / 0.399` and `Ctrl1 21d` `3.23% / 0.346`, HARD brake latency `0d`), but mechanically failed `G1` (8bp CAGR `6.05% < 6.17%`), `G2` (`p_holm=0.678`, `DSR(96)=0.343`), and `G4` (Non-Tech 26bp `0.407 < 0.450` & trailed Monthly 60/40 `8.39% / ExSR 0.749`).
  - Per Seal Protocol §6.5, skipped further Kiro/Claude follow-up tokens on `0/6 REJECT`.

---

## Current Standing Mode (Clean Resting State)

- **Recommended Default (`Track A`):** Keep locked `Core v1.2` (`fund-lock-v1.2`), `Track #2 v1.1` (`fund-lev-lock-v1.1`), and `AI Trading Arena` running untouched to accumulate genuine out-of-sample live paper data. Stop further ETF overlay backtesting on the exhausted 2010–2026 sample.
- **Optional Future Practical Track (`C-3`):** Only if user wants a daily practical AI Research / SEC 8-K + RSS + live forward-scored OOS dashboard (separate from locked production engines).
- **Claude Code & Kiro CLI:** Both resting (`0` token burn).
