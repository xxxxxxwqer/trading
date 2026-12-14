# Pre-Registration Spec v2: C-2 Macro · Credit · Volatility Term-Structure Regime Study (Trial #24)

> **STATUS: REVISED POST-PREMORTEM — READY TO SEAL (ZERO BACKTEST CODE WRITTEN, ZERO C-2 RETURNS PEEKED)**  
> Incorporates **all 6 Critical fixes + all 8 Recommended fixes** from Claude Code's Pre-Mortem (`hedge-fund/audit/PREMORTEM_trial24_c2.md`).  
> Per `AGENTS.md` Rule 4, BEFORE writing or running any backtest code:  
> (1) freeze raw external/ETF data snapshot & compute `data_snapshot_sha256`,  
> (2) compute `prereg_spec_sha256`,  
> (3) append a `PRE_REGISTERED_SEALED` (`passed: null`) record to `hedge-fund/audit/trials.jsonl`, and  
> (4) commit & push the spec + data-snapshot manifest + sealed `trials.jsonl` entry to `origin/main` **before** any backtest script exists.

- **Study ID:** `c2_macro_credit_vol_regime`
- **Reserved Trial #:** `24` (sealed entry + result entry in `hedge-fund/audit/trials.jsonl`)
- **Author AI:** `Gemini 4 Neon (Antigravity)`
- **Pre-Mortem Reviewer:** `Claude Opus 5.5 (Claude Code — hedge-fund/audit/PREMORTEM_trial24_c2.md)`
- **Independent Blind Verifier (Only if >=1/6 PASS):** `GPT 5.6 Terra (Kiro CLI, non-git blind folder)`
- **Final Red-Team Auditor (Only if >=1/6 PASS):** `Claude Opus 5.5 (Claude Code, Reject-by-Default)`
- **Date (UTC):** `2026-12-14`
- **Production Lock Impact:** **ZERO.** Arena (18 locked files + `state/`), Core v1.2 (`fund-lock-v1.2` @ `3621be12`), and Track #2 v1.1 (`fund-lev-lock-v1.1` @ `c9a93b19`) remain completely untouched.

---

## 1. Economic Hypothesis & Explicit Hindsight Disclosure

### Honest Hindsight Caveat (Pre-Mortem Risk #1)
- The `A2`/`B2` duration-shield mechanism is motivated by the 2022 inflationary rate-hike shock (`TLT -31.2%`, `IEF -15.2%`, `TIP -12.3%`, `SHY -3.9%`, `BIL +1.4%`). Therefore, **H2 (`2018–2026`) is NOT a true out-of-sample test for `A2`/`B2`** — only future live paper tracking can provide genuine OOS validation.

### Two Structural Mechanisms Tested
- **Axis A (Market-Structure Overlay on `Core v1.2` — Candidates `A1–A3` + Non-Candidate Controls `Ctrl1–Ctrl2`):**
  1. **Vol Term-Structure Backwardation (`CBOE VIX / VIX3M > 1.00`):** Near-term implied volatility exceeding 3-month implied volatility signals acute institutional crash-hedging stress across any interest-rate regime.
  2. **Corporate Credit Deterioration (`HYG / IEF < SMA_63`):** High-yield underperformance vs intermediate Treasuries flags credit/funding stress. *(Note: cross-asset relative trend signal, counted alongside Trial #21 in cumulative `N`.)*
  3. **Duration Carry / Fed Hiking Shield (`FRED DFF` 6-month rise `>= +0.50%p` OR inverted curve `FRED T10Y2Y < 0.00%`):** When policy rates are actively rising or short bills yield more than 10Y Treasuries (negative term carry), holding long-duration `TLT` carries uncompensated rate risk.
- **Axis B (Zero-Equity Fixed-Income / Credit / Inflation Sleeve -> Unified 70/30 Blend — Candidates `B1–B3`):**
  - Hold **ZERO equity ETFs** and **ZERO inverse/short-vol ETFs**. Test whether a monthly (`21d`) defensive sleeve (`HYG`, `LQD`, `IEF`, `SHY`, `TIP`, `BIL`) achieves date-aligned correlation `< 0.25` to `Core v1.2` and beats `70% Core v1.2 + 30% BIL` on after-tax Excess Sharpe over `BIL`.

---

## 2. Exact Universe, 3-Vendor Data Sources, Dividends & Staleness Rules

### 2.1 Tradeable ETF Universe (Yahoo Chart API: Raw OHLC + `events=div,split` + Adjusted Close)
- **Core v1.2 Base:** `SPY`, `QQQ`, `XLK`, `TLT`, `GLD`, `BIL`
- **Mandatory Non-Tech Subset:** `SPY`, `TLT`, `GLD`, `BIL` (`QQQ`/`XLK` removed)
- **C-2 Fixed-Income Instruments:** `HYG` (`2007-04-11`~), `LQD` (`2002-07-30`~), `IEF` (`2002-07-30`~), `SHY` (`2002-07-30`~), `TIP` (`2003-12-05`~), `BIL` (`2007-05-30`~)
- **Explicitly Excluded:** All inverse ETFs (`SH`, `TBF`) and short-volatility ETFs (`SVXY`, `XIV`).
- **Symmetric Dividend & Split Data (Verified HTTP 200 in Step 0b):** Fetch `events=div,split` plus raw unadjusted OHLC for **EVERY** tradeable ETF (`SPY`, `QQQ`, `XLK`, `TLT`, `GLD`, `HYG`, `LQD`, `IEF`, `SHY`, `TIP`, `BIL`), constructing split-only-adjusted raw prices and exact cash dividend amounts per split-adjusted share. *(Eliminates Trial #22's `BIL` vs bond-ETF tax asymmetry!)*

### 2.2 Exogenous Structural Signal Sources & Causality Lags
| Signal | Primary Official Vendor | Cross-Check / Pipeline Parity Vendor | Mandatory Causality Lag |
| :--- | :--- | :--- | :---: |
| `VIX`, `VIX3M` | **CBOE Official CSV** (`cdn-api.cboe.com` / `cdn.cboe.com`: `VIX_History.csv`, `VIX3M_History.csv` `2009-09-18`~) | FRED `VIXCLS` (same CBOE origin — pipeline parity check), Yahoo `^VIX` / `^VIX3M` | **`T-1` close** |
| `T10Y2Y` (10Y-2Y spread) | **FRED CSV** (`fred.stlouisfed.org`, `1976-06-01`~; note source switch to Treasury `2019-06-21`, empty on bond holidays) | Yahoo `^TNX - ^IRX` (diagnostic check) | **`T-2` NYSE trading days** |
| `DFF` (Fed Funds Effective) | **FRED CSV** (`fred.stlouisfed.org`, `1954-07-01`~, 7-day calendar series — mapped strictly to NYSE dates) | Yahoo `^IRX` (diagnostic check) | **`T-2` NYSE trading days** |
| `HYG / IEF` Credit Ratio | **Yahoo Finance** (`HYG` / `IEF` adjusted total-return close, `2007-04-11`~) | FRED `BAMLH0A0HYM2` (2023-12~ overlap check only; 3y free cap) | **`T-1` close** |

- **Strict Calendar Alignment & Staleness Cap:**
  - All series align strictly to NYSE trading dates of `SPY`.
  - For 7-day FRED `DFF`, on NYSE trading day `t`, use the latest FRED observation on or before `date(t-2)` (strictly `<= date(t-2)`). Same for `T10Y2Y` (handling bond-market holidays like Veterans Day `2024-11-11`).
  - **Max Forward-Fill Staleness Cap:** At most **`5` consecutive NYSE trading days** of forward-fill allowed for any missing external signal value; `> 5` consecutive missing trading days triggers hard **`DATA_STALE_HALT`** (never silently reuse stale data).
  - **Frozen Snapshot:** Before running any backtest, download and freeze all CSV/JSON inputs to a read-only snapshot directory and record exact per-file + bundle **SHA-256** in `trials.jsonl` (`PRE_REGISTERED_SEALED`). *(Also protects against FRED intermittent `WinError 10054` resets observed in Step 0b.)*

### 2.3 Fixed Evaluation Windows
1. **Primary Window (Official CBOE `VIX3M` Inception `2009-09-18` + 126d Warmup):** `2010-03-22 .. 2026-12-04` (~16.7 years).
2. **Walk-Forward Split (Continuous Full-Period Causal Ledger Sliced by Date — No Tax-Lot Reset):**
   - **H1:** `2010-03-22 .. 2018-07-31`
   - **H2:** `2018-08-01 .. 2026-12-04`
3. **Mandatory Crisis Windows (Exact Dates):**
   - `2015-08 Flash`: `2015-08-17 .. 2015-08-31`
   - `2018-02 Volmageddon`: `2018-01-26 .. 2018-02-09`
   - `2018 Q4`: `2018-10-01 .. 2018-12-24`
   - `2020 COVID`: `2020-02-19 .. 2020-03-23`
   - `2022 Bear`: `2022-01-03 .. 2022-12-30`
   - `2025 Tariff Shock`: `2025-02-19 .. 2025-04-08`
4. **Secondary Exploratory GFC Diagnostic (Non-Primary, Excluded from Pass/Fail Gates):** `2007-11-30 .. 2026-12-04` (includes `2008-09-01 .. 2009-03-09` GFC; evaluated via Yahoo `^VIX3M` `[미확인 provenance]` and separately via `VIX > 25` fallback `[GFC-DIAGNOSTIC-ONLY]`).

---

## 3. Exact Pre-Registered Engine Mechanics & 6-Config Grid (+ 2 Non-Candidate Controls)

### 3.1 Shared Fixed Signal Definitions (Zero Extra Constants)
- `vol_ratio(t-1)` = 3-trading-day SMA of `CBOE_VIX / CBOE_VIX3M` ending at `t-1`.
  - `vol_stress(t-1)` = `1` if `vol_ratio(t-1) > 1.00`, else `0`.
- `credit_ratio(t-1)` = `HYG_adj_close(t-1) / IEF_adj_close(t-1)`.
  - `credit_stress(t-1)` = `1` if `credit_ratio(t-1) < SMA_63(credit_ratio)(t-1)`, else `0`.
- `hiking(t-2)` = `1` if `DFF(t-2) - DFF(t-128) >= 0.50` (%p, 6-month = 126 trading days prior to `t-2`; cleanly captures >= two 25bp hikes including 2018's `+0.24/+0.20` EFFR increments that missed a 63d `0.50` threshold per Claude Pre-Mortem!), else `0`.
- `curve_inv(t-2)` = `1` if `T10Y2Y(t-2) < 0.00` (%p), else `0`.
- `rate_stress(t-2)` = `1` if `hiking(t-2) == 1 OR curve_inv(t-2) == 1`, else `0`.

### 3.2 Exact `Core v1.2` Execution Rules (Closing All Pre-Mortem §3a–f Ambiguities)
- **(a) Research `universe`:** Include `SHY` and `TIP` in research `cfg["universe"]` (`["SPY", "QQQ", "XLK", "TLT", "GLD", "SHY", "TIP"]`) so `engine.py:303` passes held `SHY`/`TIP` weights into the CIO 3% no-trade band AND enforces price-anomaly / missing-bar halts on `SHY`/`TIP`. Both pods hardcode their own asset lists (`etf_vol_parity_pod.py:64`, `risk_parity_3_pod.py`), so pod signals are bit-identical.
- **(b) `TLT` Redirection Placement (POST-CIO):** Apply `A2`/`A3` `TLT` redirection **AFTER** CIO computes final `capped` weights (after 35% single-asset cap & gross cap, BEFORE applying the 3% no-trade band against `cur_risky_open`). When `rate_stress(t-2) == 1`, split `capped["TLT"]` into `capped["SHY"] += 0.5 * w_tlt`, `capped["TIP"] += 0.5 * w_tlt`, `capped["TLT"] = 0.0`. Total bond exposure cannot exceed `TLT`'s original 35%-capped allocation.
- **(c) Rebalance Trigger Rule (NO Off-Schedule Signal-Flip Trigger):** Macro/vol/credit/rate signal flips do **NOT** trigger off-schedule rebalances. Rebalances occur **ONLY** under exact `engine.py:280-288` rules:
  1. `cadence_due` (`5d` for `A1`/`A2`/`Ctrl2`; `21d` for `A3`/`Ctrl1`), OR
  2. `regime_flip` (`SPY HIGH_STRESS` entry or exit), OR
  3. `risk_escalation` (bidirectional `open_risk_state != prev_risk_state`, including recovery from HARD/WARN).
  Any rebalance resets `last_rebalance_day_idx = day_idx` identically to `engine.py:326`.
- **(d) `A1`/`A3` Scaling Rule (Zero Contradiction):** Inside CIO (`cio_risk_allocator.py:88`), replace `dd_scale` with:
  - `macro_scale = 1.00` (0 of `vol_stress`, `credit_stress`), `0.75` (exactly 1), `0.50` (both).
  - `effective_scale = min(dd_scale, macro_scale)` applied uniformly to **ALL non-`BIL` pod contributions** (`SPY`, `QQQ`, `XLK`, `TLT`, `GLD`), sweeping all uninvested cash to `BIL` via exact `engine.py:311-322` (`0.99 - risky_gross`, 3% `BIL` band).
- **(e) Mandatory Row-Level Parity Checks (8bp AND 26bp):**
  - Harness baseline (`Core v1.2`) MUST match locked `hedge_fund.engine` to **`$0.00` max daily equity diff** across every day (`4,200+` rows) at both `8bp` and `26bp`.
  - **`A1`, `A2`, `A3` (at 5d) with all exogenous signals forced to `0`** MUST also match locked `Core v1.2` to **`$0.00` max daily equity diff** at both `8bp` and `26bp`.
- **(f) Axis B Unified Account Blend Rule:**
  - `70% Core v1.2 + 30% Sleeve` (and Null `70% Core v1.2 + 30% BIL`) are simulated in a **SINGLE unified brokerage account**:
    - Each day `t`, the independent `Core v1.2` sub-engine produces its exact `Core v1.2` target weights `w_core(t)` (with `Core v1.2`'s own sub-NAV DD brake intact) and the `Sleeve` sub-engine produces `w_sleeve(t)` (rebalanced every `21d` with 3% band).
    - The unified account target weight vector is `w_blend(t) = 0.70 * w_core(t) + 0.30 * w_sleeve(t)` (netting overlapping `BIL`/`TLT` holdings before trading!).
    - Rebalance triggers on either Core's rebalance days or Sleeve's 21d schedule, applying real `8bp`/`26bp` transaction costs, **unified split-adjusted FIFO / moving-average lots**, symmetric `15%` cash dividend withholding across all ETFs, and a **single `2,500,000 KRW` annual basic deduction**.

### 3.3 Exact 6 Candidate Configs + 2 Non-Candidate Diagnostic Controls

| # | ID | Role | Exact Specification | Comparison Baselines |
| :---: | :--- | :---: | :--- | :--- |
| **1** | `A1_vol_credit_overlay_5d` | Candidate | `Core v1.2` (5d) + `effective_scale = min(dd_scale, macro_scale)` | `Core v1.2 (5d)` |
| **2** | `A2_duration_carry_shield_5d` | Candidate | `Core v1.2` (5d) + POST-CIO `rate_stress` (`TLT -> 50% SHY + 50% TIP`) | `Core v1.2 (5d)` *(+ diagnostic comparison vs `Ctrl2`)* |
| **3** | `A3_combined_macro_overlay_21d` | Candidate | `A1` + `A2` on `21d` cadence (exact `engine.py:280-288` `risk_esc` + `regime_flip` kept active) | **MUST beat BOTH `Core v1.2 (5d)` AND `Ctrl1_Core_21d_esc` on G1–G3** |
| **4** | `B1_credit_carry_vol_gate_21d` | Candidate | Monthly (`21d`, 3% band) sleeve: `vol_stress==0 & credit_stress==0` -> `50% HYG + 50% LQD`; else if `rate_stress==0` -> `100% IEF`; else `100% BIL`. Blended `70/30`. | `70% Core v1.2 + 30% BIL` (unified account Null) |
| **5** | `B2_rates_inflation_carry_21d` | Candidate | Monthly (`21d`, 3% band) sleeve: `hiking==1` -> `50% TIP + 50% BIL`; else if `curve_inv==0` -> `100% IEF`; else `100% BIL` *(zero extra constants!)*. Blended `70/30`. | `70% Core v1.2 + 30% BIL` (unified account Null) |
| **6** | `B3_multi_fi_risk_parity_21d` | Candidate | Monthly (`21d`, 3% band) inverse-63d-vol parity across `{HYG, LQD, IEF, TIP}`: zero `HYG/LQD` when `vol_stress==1 or credit_stress==1`; zero `IEF` when `rate_stress==1`; park zeroed budget in `BIL`. Blended `70/30`. | `70% Core v1.2 + 30% BIL` (unified account Null) |
| *C1* | `Ctrl1_Core_21d_esc` | **Control (Non-Candidate)** | Exact `Core v1.2` on `21d` cadence (`risk_esc` + `regime_flip` active, **ZERO overlay**). Isolates pure cadence effect from `A3`. Excluded from PASS; counted in `N`. | Diagnostic control for `A3` |
| *C2* | `Ctrl2_A2_TLT_to_BIL_5d` | **Control (Non-Candidate)** | `A2` redirecting `TLT` 100% to `BIL` (instead of `50% SHY / 50% TIP`) when `rate_stress == 1`. Isolates duration-carry vs plain cash parking. Excluded from PASS; counted in `N`. | Diagnostic control for `A2` |

---

## 4. Exact Korean After-Tax Accounting, Auditable `N_cum = 96`, and Mechanical Gates (`G1–G7`)

### 4.1 Causal Symmetric After-Tax Ledger (Fixing All Pre-Mortem §4 Issues)
- **Split-Only-Adjusted Share Accounting:** Track exact share quantities per ETF at split-only-adjusted raw open/close prices (`events=split` applied, `events=div` NOT folded into price!).
- **Symmetric Dividend Tax (All ETFs Treated Identically):** On every ex-dividend date `d` of any held ETF (`SPY`, `QQQ`, `XLK`, `TLT`, `GLD`, `HYG`, `LQD`, `IEF`, `SHY`, `TIP`, `BIL`), credit `shares_held(d-1) * div_per_share(d) * (1 - 0.15)` to cash (causal `15%` US dividend withholding applied immediately on ex-div date). *Explicit `[미확인]` disclosures: domestic KR secondary tax above 20M KRW financial income, 15.4% domestic vs 15% US rate nuance, and US QII/interest-related dividend exemption for non-resident aliens.*
- **Causal Year-End Realized CGT Deduction:** Track realized capital gains on sales strictly using split-only-adjusted raw prices + transaction fees under **Primary: Statutory FIFO (`소득세법 시행령 제162조⑤`)** AND **Secondary check: Moving-Average**. Deduct `max(0, (realized_gain_yr_usd * KRW_PER_USD - 2_500_000) * 0.22 / KRW_PER_USD)` **strictly on the last NYSE trading day of that calendar year** (`KRW_PER_USD = 1,300` primary; `1,100`/`1,450` sensitivity; zero loss carryforward; local income tax 10% addition to 20% national rate and non-carryforward explicitly marked `[미확인]` in current session).
- **Zero Future Leakage Guarantee:** Because dividends are taxed on `d` and annual CGT is deducted strictly on `t_year_end`, daily after-tax equity on any date `<= 2020-03-16` depends **ZERO** on post-`2020-03-16` prices or trades!

### 4.2 Auditable Cumulative Multiple-Testing Count (`N_prior = 88`, `N_cum = 96`)
| Trials (`trials.jsonl`) | Description | Strategy Configs Counted |
| :---: | :--- | :---: |
| `#1` | QC 9-CME FX Futures TSMOM | 1 |
| `#2` | QC Core 60/40 cross-verify | 1 |
| `#3–#5` | Core v1.1 cash sweep variants (`BIL 3%`, `SHY`, `BIL 5%`) | 3 |
| `#7` | Core 8bp vs 26bp × throttle × BIL matrix | 6 |
| `#8` | Core v1.2 hardened release (`#6,#9,#10` audit/gov/bias = 0) | 1 |
| `#11` | Track #2 6-sleeve leverage study | 6 |
| `#12` | Track #3 standalone pods & blend | 5 |
| `#13` | Satellite gate + ensemble configs (incl. #2 & #6 logged in `#15`) | 6 |
| `#16–#17` | Track #2 v1.1 candidate (6 sleeves + tv 0.16 tweak + post-audit rerun) | 8 |
| `#20` | Kiro Task 2 turnover grid (6 combos × 4 tracks = **24 actual runs**) | 24 |
| `#21` | Kiro Task 3 9-ETF inflation/trend 6-grid | 6 |
| `#22` | Production-parity `d21-linear` (2 variants × 6 sleeves = 12 configs) | 12 |
| `#23` | Claude Trial #22 audit sweep (`L5..L30`, `S21_any/none` = 9 configs) | 9 |
| **Subtotal `N_prior`** | **Prior Trials `#1–#23` (Audited)** | **88** |
| **`#24` (This Study)** | **6 Candidates (`A1–A3`, `B1–B3`) + 2 Controls (`Ctrl1–Ctrl2`)** | **8** |
| **Total `N_cum`** | **Used in Trial #24 After-Tax `DSR(N_cum = 96)`** | **96** |

### 4.3 Mechanical Pass/Fail Gates (`G1–G7` — Computed Automatically by Code Only)
*For each candidate `c in {A1, A2, A3, B1, B2, B3}`, code computes `passed[c] = all(G1..G7)`. `trial_passed = any(passed[c])`. Controls `Ctrl1`/`Ctrl2` are NEVER eligible for `passed`.*

1. **G1 — Dual Cost & Symmetric After-Tax Survival (`8bp` AND `26bp`):**
   - Candidate beats its baseline (`Core v1.2 (5d)` for `A1–A3`; `70% Core + 30% BIL` for `B1–B3`) — AND `A3` ALSO beats `Ctrl1_Core_21d_esc` — on **Excess Sharpe over after-tax `BIL`** AND **net CAGR** at BOTH `8bp` AND `26bp`, pre-tax AND after-tax (both FIFO and moving-average).
2. **G2 — Paired Null-Centered Bootstrap (Holm) & After-Tax `DSR(N_cum = 96)`:**
   - **Paired Stationary Block Bootstrap:** `B = 2,000`, `L = 20` primary, fixed **`seed = 20261214`**, identical circular block indices for candidate & baseline, **null-centered** by subtracting observed Excess Sharpe diff `delta_obs` from each bootstrap replicate (`p = mean(diff_b - delta_obs >= delta_obs)`? Clarified explicitly: `delta_obs = ExSR(cand) - ExSR(base)`; bootstrap replicates `delta_b`; null-centered `p_raw = mean((delta_b - delta_obs) >= delta_obs)` i.e. `mean(delta_b >= 2 * delta_obs)` — equivalently one-sided test of `H0: delta = 0` under centered distribution, AND check `delta_obs > 0`!).
   - Require **Holm-Bonferroni adjusted `p_holm < 0.05`** across the 6 candidates on **26bp after-tax FIFO Excess Sharpe delta** (for `A3`, must pass `p_holm < 0.05` vs `Core 5d` AND `p_raw < 0.05` vs `Ctrl1_Core_21d_esc`!).
   - Block-length stability: require `p_raw < 0.10` at BOTH `L = 10` AND `L = 40` (`L = 20` is primary gate).
   - **After-Tax `DSR(N_cum = 96) >= 0.95`:** Exact daily-unit Bailey–López de Prado formula (`d21_linear_v1_2_candidate.py:490-507`, sample skewness + raw kurtosis, `SR_0 = E[max Z_{96}] / sqrt(T - 1)`) computed on the candidate's **after-tax 26bp FIFO daily Excess Returns over after-tax `BIL`** (`r_cand_at26 - r_bil_at`).
3. **G3 — Walk-Forward Consistency (Continuous Causal Ledger Sliced at `2018-07-31`):**
   - Positive after-tax 26bp FIFO Excess Sharpe delta over baseline (`and vs Ctrl1 for A3`) in **BOTH** `H1` (`2010-03-22..2018-07-31`) AND `H2` (`2018-08-01..2026-12-04`).
   - *Zero-Trigger Rule (Pre-Mortem Rec #4):* If an exogenous rate signal fires `0` times in `H1` (producing `delta_H1 == 0.0` identically), `G3` checks `delta_H1 >= 0.0` AND `delta_H2 > 0.0`, and **MUST attach `[H1_ZERO_TRIGGERS: H2_ONLY_EVIDENCE]`** (explicitly disqualifying any dual-regime claim!).
4. **G4 — Non-Tech Robustness & Consistent `60/40` Benchmark Check:**
   - Beats baseline on `8bp` AND `26bp` after-tax FIFO **Excess Sharpe over after-tax `BIL`** when `QQQ/XLK` are removed (`SPY/TLT/GLD/BIL` only).
   - vs Monthly `60/40 SPY/IEF` (same symmetric dividend + FIFO after-tax 26bp ledger; for Axis B, compares the **`70% Core + 30% Sleeve` unified blend**): either achieves after-tax FIFO **Excess Sharpe `>= 60/40`** OR achieves after-tax FIFO MDD at least **`5.0%p` shallower** than `60/40` while keeping after-tax FIFO **Excess Sharpe within `0.10`** of `60/40`.
5. **G5 — Axis B True Diversification (Axis B Only; `N/A -> PASS` for Axis A):**
   - Standalone sleeve **date-aligned** correlation with `Core v1.2` computed on **pre-tax `8bp` daily returns** strictly `< 0.25` (full Primary window) AND `< 0.40` in BOTH `2020 COVID (2020-02-19..2020-03-23)` AND `2022 Bear (2022-01-03..2022-12-30)`.
   - Standalone sleeve after-tax FIFO Excess Sharpe over after-tax `BIL` strictly `> 0.0` at BOTH `8bp` and `26bp`.
6. **G6 — Drawdown, Causal Brake Latency & Zero Look-Ahead (Fixed Per Pre-Mortem #2):**
   - Full-sample MDD (BOTH **pre-tax AND after-tax FIFO**, at BOTH `8bp` and `26bp`) no worse than baseline by `> 0.5%p`.
   - **Causal Brake Entry Latency (Axis A):** Every time `open_dd` enters `DD <= -10%` (`HARD_THROTTLE` transition from non-HARD), `HARD` scale rebalance executes within **`<= 1` trading day** (same-day open `risk_escalation` -> `0` trading days lag!). *(Axis B: Core 70% sub-account inherits exact Core v1.2 brake; N/A for zero-leverage FI sleeve.)*
   - **Zero Look-Ahead Mutation Test (Pre-Tax AND After-Tax!):** Mutate all ETF raw/adj OHLC + dividends + CBOE `VIX/VIX3M` + FRED `DFF/T10Y2Y` strictly after `2020-03-16` (`×2.5` prices, `×0.3` lows, inverted signals). ALL pre-cutoff daily rows (`<= 2020-03-16`) — **BOTH pre-tax AND causal after-tax FIFO** — MUST be **bit-identical** across all 6 candidates + 2 controls!
7. **G7 — Data-Pipeline Parity & `+1d` Lag Robustness (Fixed Per Pre-Mortem Rec #3):**
   - Replacing CBOE CDN `VIX`/`VIX3M` with Yahoo `^VIX`/`^VIX3M` (and cross-checking CBOE `VIX` vs FRED `VIXCLS`, noting shared CBOE origin -> delivery-pipeline parity check) shifts **26bp after-tax FIFO CAGR** by `< 0.15%p`.
   - Shifting **ALL** signals by **+1 extra trading day** (`CBOE/Yahoo T-1 -> T-2`, `FRED T-2 -> T-3`) preserves a positive 26bp after-tax FIFO Excess Sharpe delta over baseline.

---

## 5. Pre-Mortem Risks & Automatic Kill Rules
- **Residual Risks Acknowledged Upfront (from `PREMORTEM_trial24_c2.md`):**
  1. `A2` is motivated by 2022 (`H2` is not OOS); `TIP` itself fell `-12.3%` in 2022 (`Ctrl2` tests whether `BIL` beats `SHY/TIP`).
  2. `Core v1.2` already has `SPY HIGH_STRESS` `0.45x` equity scaling + DD throttles, so `A1` vol/credit overlay may add little incremental value.
  3. Bond sleeves (`B1–B3`) may correlate `> 0.40` with Core's `TLT` during 2022-style rate shocks.
  4. `0/6` PASS is the most likely outcome given `N_cum = 96` (`DSR >= 0.95`) + Holm (`0.05/6`) + symmetric dividend taxes.
  5. FRED intermittent `WinError 10054` connection resets (observed in Step 0b) & GitHub Actions runner access to CBOE/FRED are real operational risks (`[미확인]` on runner IP) if anything ever sought production promotion.
- **Automatic `REJECT` Triggers:** `0/6` pass all `G1–G7` -> immediate `REJECT` (`passed: false`); any `$0.01` baseline/zero-signal parity mismatch or pre-cutoff look-ahead diff -> immediate halt/`REJECT`; zero post-hoc threshold/window edits allowed.

---

## 6. Exact Seal Protocol (`AGENTS.md` Rule 4 Compliant)
1. [x] Draft v1 reviewed by Claude Code Pre-Mortem (`hedge-fund/audit/PREMORTEM_trial24_c2.md`, 0 code written).
2. [x] Draft v2 incorporates all 6 Critical + 8 Recommended fixes (still 0 backtest code written, 0 C-2 returns computed).
3. [ ] **User Approval to Seal & Run:**
   - Commit `hedge-fund/audit/PREMORTEM_trial24_c2.md` untouched in its own commit.
   - Fetch & freeze raw data snapshot (CBOE + FRED + Yahoo raw/adj/dividends/splits) -> save SHA-256 manifest (`hedge-fund/research/specs/c2_trial24_data_manifest.json`, zero backtest returns computed).
   - Compute `prereg_spec_sha256` & `data_snapshot_sha256`, append **`Trial #24` `PRE_REGISTERED_SEALED` (`passed: null`)** to `hedge-fund/audit/trials.jsonl`.
   - Commit & push spec + manifest + sealed `trials.jsonl` entry **BEFORE** creating any backtest script!
4. [ ] Write isolated `hedge-fund/research/c2_macro_credit_vol_trial24.py` + `test_c2_trial24.py`, run once, append `Trial #24` results (`Trial #25` append-only result record linking `sealed_trial: 24` — OR record Trial `#24` sealed & Trial `#24` results? Per `AGENTS.md` strictly append-only: Trial `#24` = `PRE_REGISTERED_SEALED`, Trial `#25` = `c2_trial24_execution_results` referencing `sealed_trial: 24`, so prior line `#24` is NEVER edited!).
5. [ ] Only if `>= 1/6` candidates pass ALL `G1–G7`: run Kiro CLI blind clean-room verification + Claude Code full Red-Team audit. If `0/6` pass: log `REJECT` cleanly and stop (0 extra tokens spent on Kiro/Claude).
