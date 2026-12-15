# Pre-Registered Spec: AI Trading Arena 30-Day Operational Post-Mortem (Sealed Before Completion)

- **Spec Version:** `v1.0-sealed`
- **Sealed Date:** `2026-12-15` (Competition Day 13 / 30 — **BEFORE** Day 30 completion)
- **Target Execution Date:** Once `state/competition_state.json` reaches `trading_days_completed >= 30` (projected **`2027-01-08`**, assuming NYSE holidays `2026-12-25` and `2027-01-01` and zero missing sessions)
- **Canonical Pre-Mortem Reference:** [`hedge-fund/audit/PREMORTEM_master_roadmap_xy.md`](../../audit/PREMORTEM_master_roadmap_xy.md) (§4, §6, §7)
- **Execution Script:** [`scripts/arena_30d_postmortem.py`](../../../scripts/arena_30d_postmortem.py) (pure Python stdlib, 100% read-only on `state/` and git history)
- **Investment Advice Disclaimer:** This specification governs a virtual paper-trading operational audit only. It does **not** constitute investment advice or a claim of live trading alpha.

---

## 1. Execution Lock & Anti-Contamination Rules

1. **No Interim Post-Mortem (Anti-Peeking):**
   - The analysis script **MUST refuse to run** (exit code `2`, `COMPETITION_IN_PROGRESS_GUARD`) while `trading_days_completed < total_trading_days` (i.e. `< 30`).
   - Running an interpretive Day-13 ranking and then re-testing hypotheses on Day-30 data contaminates out-of-sample interpretation. Therefore, **zero Day-13 agent performance numbers** are inspected or emitted during sealing.
2. **Single Canonical Run After Day 30:**
   - Execute **once** after the Day-30 close commit lands on `origin/main`, outputting to `hedge-fund/audit/ARENA_30D_POSTMORTEM.md` and `hedge-fund/audit/ARENA_30D_POSTMORTEM.json`.
3. **Zero Touch on Arena Experiment & Git History:**
   - **Never modify** any of Arena's 18 SHA-256 locked files, `state/`, or `.github/workflows/trading_cycle.yml` before completion.
   - **Never squash, rebase-drop, or rewrite git history** on `main` before Day-30 extraction: `state/llm_cycle_logs.json` retains only the latest `120` records, so earlier LLM decisions and API fallback errors exist **exclusively in git history**.
4. **Prohibition on Citing Broken `luck_vs_skill` (`builder.py:1264`):**
   - Arena's existing dashboard computes `statistically_significant_95 = abs(t_stat_vs_random) >= 1.96`, which flags **0-trade agents** (e.g., `claude_rmp`, `llm_cautious`) as "95% statistically significant" merely because `ctrl_random` loses capital to transaction costs.
   - This post-mortem **explicitly forbids** quoting `statistically_significant_95` as evidence of skill.

---

## 2. Single Primary Question & Mandatory Scope Framing

- **Primary Question (1 Only):**
  > *"30거래일 완주 기간 동안 36개 에이전트(통제군·규칙 기반·공시 스타일·LLM)의 실제 실행 건전성 — 거래 발생 여부, 수수료·스프레드·슬리피지 및 회전율 드래그, 리스크 관리자 거부 건수, 단일 종목 손익 편중, LLM API 오류·강제 HOLD 비율 — 은 어떠했는가?"*
- **Mandatory Non-Proof Banner on All Performance Tables:**
  - Every return, drawdown, and ranking table MUST display:
    > **`서술 통계 — 통계적 승패·알파 판정 아님 (30거래일 표본 한계)`**
- **Explicitly Excluded Questions (Dropped per Pre-Mortem §6):**
  - *"Did rule compliance improve returns?"* — **Not testable** because the risk manager centrally enforces rules and non-random rejections are sparse (`ctrl_random` accounts for the overwhelming majority of rejections).
  - *"Which AI / strategy proved statistically superior alpha?"* — **Underpowered** at $T = 30$ trading days (see §5 zero-skill null and MDE formulas).

---

## 3. Exact Cohort Taxonomy (36 Agents — Strict Separation)

Controls MUST NEVER be pooled with active rule-based strategies. All 36 agents are partitioned strictly by `state/agents/<id>.json` `category` with explicit sub-isolation of `ctrl_spy` and `ctrl_random`:

| Cohort Label | JSON `category` | Count | Agent IDs |
|---|---|---:|---|
| **Control — Market / Random** | `Control / Benchmark` (isolated controls) | 2 | `ctrl_spy`, `ctrl_random` |
| **Benchmark — Static Hold** | `Control / Benchmark` (static basket) | 1 | `megacap5_hold` |
| **Rule-Based Quant** | `Coded Strategy` | 27 | `breadth_timing`, `claude_rmp`, `coded_mean_rev`, `coded_orb`, `coded_sector`, `coded_trend`, `dual_momentum_macro`, `eod_loser_overnight`, `gap_down_fill`, `high52_anchor`, `intraday_momentum`, `kiro_pair_reversion`, `low_vol_anomaly`, `min_variance_etf`, `overnight_drift`, `panic_dip_index`, `quantlab_regime_hybrid`, `quantlab_vol_parity`, `regime_beta_switch`, `risk_appetite_ratio`, `risk_parity_3`, `squeeze_breakout`, `turn_of_month`, `value_momentum`, `volume_accumulation`, `vwap_reversion`, `xs_short_reversal` |
| **Filing-Style Learned** | `Filing-Style Learned` | 2 | `style_berkshire`, `style_congress` |
| **LLM Trader (Gemini Flash)** | `LLM Trader (Gemini Flash)` | 4 | `llm_catalyst`, `llm_cautious`, `llm_macro`, `llm_technical` |

- **Combined Active Strategy Pool (`M_all = 33`):** `Coded Strategy` (27) + `Filing-Style Learned` (2) + `LLM Trader` (4) — strictly excludes all 3 `Control / Benchmark` agents (`ctrl_spy`, `ctrl_random`, `megacap5_hold`).
- **Combined Rule-Based Pool (`M_rule = 29`):** `Coded Strategy` (27) + `Filing-Style Learned` (2) — reported cleanly alongside `Coded Strategy` (27) alone and `LLM Trader` (4) alone.

---

## 4. Operational Metrics Specification (Exact Definitions)

All calculations are deterministic over `state/competition_state.json`, `state/agents/*.json`, and reconstructed `state/llm_cycle_logs.json`:

1. **Date-Aligned End-of-Day Daily Return Series:**
   - Because `equity_curve` stores intraday monitor ticks (~35 snapshots/day), daily equity is collapsed strictly by `trading_date_et` taking the **last** snapshot (max `timestamp`) for each date in `competition_state.active_trading_dates` (sorted ascending).
   - Daily return for Day 1 is `E[d_1] / initial_cash - 1`; for Day $t \ge 2$ is `E[d_t] / E[d_{t-1}] - 1`. If an agent lacks a snapshot on an active date, prior EOD equity is carried forward (`0.0` return) and `missing_trading_dates` is logged explicitly.
   - **Never align two agents by raw list index** — always align on `trading_date_et`.
2. **Execution Activity & Zero-Trade Audit:**
   - `buy_fills`: count of `trades` with `side == "BUY"`.
   - `closed_trades`: count of `trades` with `side == "SELL"`.
   - `open_positions`: `len(positions)` at Day-30 close.
   - `zero_trade_flag`: `len(trades) == 0`. Every zero-trade agent is listed explicitly by ID and cohort.
3. **Transaction Friction & Turnover Drag:**
   - `spread_usd = sum(spread_cost_dollars)`, `slippage_usd = sum(slippage_cost_dollars)`, `commission_usd = sum(commission_dollars)`.
   - `total_friction_usd = spread_usd + slippage_usd + commission_usd`, `friction_drag_pct = 100 * total_friction_usd / initial_cash`.
   - `gross_notional_turnover_x = sum(notional_dollars) / initial_cash` (total traded dollars divided by initial `$10,000`; round-trip equivalent is `gross_notional_turnover_x / 2`).
4. **Exit Reason & Single-Ticker Concentration:**
   - Counts of `exit_reason` across `SELL` trades (`STOP_LOSS`, `TAKE_PROFIT`, `AGENT_SIGNAL`, `EOD_FLAT`, `EXIT_TIME`, `EXIT_NEWS_VETO`, other).
   - Net PnL per ticker = `sum(realized_pnl for SELL trades of ticker) + open_position.unrealized_pnl(ticker)`.
   - `top1_ticker` = ticker maximizing `|net_pnl(ticker)|`; `top1_abs_pnl_share_pct = 100 * |net_pnl(top1)| / sum(|net_pnl(t)|)` across all traded/held tickers (safe even when total net PnL is near zero or negative).
5. **Risk-Manager Rejections:**
   - Report total rejections across all 36 agents, rejections by `ctrl_random` alone, and rejections **excluding `ctrl_random`** broken down by agent and `reason`.
6. **Full Git-History LLM Log Reconstruction & Forced-HOLD Dual Diagnostics:**
   - Reconstruct complete unique LLM cycle decisions across `git log --format=%H -- state/llm_cycle_logs.json` plus current `state/llm_cycle_logs.json`, deduplicating on `(timestamp_utc, agent_id)`.
   - Classify `is_fallback == True` events into HTTP `429` (quota/rate limit), HTTP `503` (unavailable/overload), `timeout`, or `other_fallback` by case-insensitive inspection of `reasoning`.
   - Report **both** views for every LLM agent and the LLM cohort:
     - **(A) All-Days / All-Decisions (Forced-HOLD Included):** actual cumulative return, all decisions, BUY/SELL/HOLD mix.
     - **(B) Clean-Days / Valid-API-Only (Forced-HOLD Excluded — Operational Diagnostic Only):** action mix over `is_fallback == False` decisions; compounded return over trading dates with zero `is_fallback` events for that agent (`clean_days_return_pct`, `clean_days_count / T`) vs compounded return realized on fallback dates (`fallback_days_return_pct`, `fallback_days_count`).
     - **Explicit Caveat:** Clean-day return is an operational exposure diagnostic, **NOT** a counterfactual return (pre-existing positions still fluctuate on fallback days, and missed entries cannot be fabricated).

---

## 5. Zero-Skill Null Benchmark & Statistical Power Context

To prevent misinterpreting the raw 30-day #1 agent as proven skill, the script computes three pre-registered reference quantities over active non-control strategies (`M_active`, agents in `M_all` with `len(trades) >= 1`, plus `M_all = 33`):

1. **Observed Cross-Sectional Parameters:**
   - Median daily return std $\sigma_d$ (sample std across $T$ aligned EOD daily returns) and mean off-diagonal pairwise Pearson correlation $\bar{\rho}$ across active strategies with non-zero variance.
2. **Null (A) — Analytical Equicorrelated Gaussian Maximum:**
   - With $\sigma_T = \sigma_d \sqrt{T}$ and $\rho_{\text{eff}} = \max(0, \bar{\rho})$:
     $$\mathbb{E}[\max_{1 \le i \le M} X_i] = \sigma_T \sqrt{1 - \rho_{\text{eff}}} \cdot \mathbb{E}[\max_{1 \le i \le M} Z_i]$$
     where $\mathbb{E}[\max Z_i]$ is evaluated deterministically via composite Simpson quadrature of $x \cdot M \Phi(x)^{M-1} \phi(x)$ on $[-8, 8]$ (`N = 800`), plus `P95[max]` via fixed-seed (`20270108`, `5,000` draws) equicorrelated Gaussian simulation.
3. **Null (B) — Zero-Centered Paired-Date Rademacher Bootstrap (Exact Heterogeneous Vol & Correlation):**
   - Center each active strategy's daily return series to mean zero: $\tilde{r}_{t,i} = r_{t,i} - \bar{r}_i$.
   - Draw `5,000` fixed-seed (`20270108`) resamples of $T$ paired trading dates with replacement (applying the same sampled dates and Rademacher sign $s_t \in \{-1, +1\}$ across all agents simultaneously to preserve exact cross-sectional correlation, heterogeneous volatilities, and fat tails), compound each agent over $T$ days, and record `E[max]`, `P95[max]`, and empirical `p_max = (1 + count(null_max >= obs_max)) / (B + 1)`.
4. **Minimum Detectable Effect (80% Power, Two-Sided $\alpha = 0.05$):**
   - `Single Agent vs SPY` (unadjusted $z_{\alpha/2}=1.96$, and Bonferroni-adjusted for $M_{\text{all}}=33$, $z_{\alpha/(2M)} \approx 3.17$): $\text{MDE} = (z_{\alpha/2} + 0.8416) \cdot \sigma_{\text{diff}, d} \sqrt{T}$ using median daily active-return std vs `ctrl_spy`.
   - `LLM Cohort Mean vs Rule-Based Cohort Mean`: $\text{MDE} = (1.96 + 0.8416) \cdot \sigma_{\text{spread}, d} \sqrt{T}$ using observed daily spread std between equal-weighted LLM mean and equal-weighted Rule-Based mean.

---

## 6. Post-Execution Verification Checklist (For `2027-01-08`)

1. Confirm `git status` is clean on `origin/main` and `state/competition_state.json` has `trading_days_completed >= 30` and `strategy_integrity_verified == true`.
2. Run:
   ```powershell
   C:\trading\ai-trading-arena\.venv\Scripts\python.exe C:\trading\ai-trading-arena\scripts\arena_30d_postmortem.py --out-md C:\trading\ai-trading-arena\hedge-fund\audit\ARENA_30D_POSTMORTEM.md --out-json C:\trading\ai-trading-arena\hedge-fund\audit\ARENA_30D_POSTMORTEM.json
   ```
3. Verify the generated report stamps the exact pre-registered SHA-256 hashes of this spec and `scripts/arena_30d_postmortem.py`, matches `36` agents, reconstructs LLM logs back to Day 1 (`2026-11-24`), and commits **only** the audit report files (zero edits to `state/` or locked files).
