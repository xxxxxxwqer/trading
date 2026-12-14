# Track #2 v1.1 Clean-Room Mathematical Specification & Korean Net-Return Extension

**Clean-Room Rule:** Implement directly from this mathematical specification and the raw local Yahoo cache (`C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache`). **Do NOT open or inspect** `hedge-fund/src/hedge_fund/leveraged_engine.py`, `etf_vol_parity_pod.py`, or `hedge-fund/research/track2_independent_verifier.py`.

---

## 1. Data & Date Alignment

- **Raw Cache Format:** `<cache_dir>/<SYMBOL>.json` contains list of `{d: "YYYY-MM-DD", o, h, l, c}` (dividend/split total-return adjusted prices; ignore rows with `c <= 0`).
- **Required 15 Symbols:**
  - 1x Core Universe: `SPY`, `QQQ`, `TLT`, `GLD`, `XLK`
  - Cash Sweep: `BIL`
  - 2x Map (`etf_2x_map`): `SPY->SSO`, `QQQ->QLD`, `XLK->ROM`, `TLT->UBT`, `GLD->UGL`
  - 3x Map (`etf_3x_map`): `SPY->UPRO`, `QQQ->TQQQ`, `XLK->TECL`, `TLT->TMF`, `GLD->UGL` *(GLD has no 3x ETF -> falls back to 2x `UGL`)*
- **Common Trading Dates:** Sorted intersection of dates across all 15 required symbols.
- **Backtest Window:** Start index = `max(65, first index with date >= "2010-06-01")` through last common date (`2026-12-04`, `4,155` trading days).
- **Initial Capital:** `$100,000.00` per sleeve independently (`mode = VIRTUAL_PAPER_ONLY`).
- **Strict D-1 Causality:** On trading day `d = dates[t]`, ALL signals (vol, SMA, regime, T-bill rate) use ONLY completed closes strictly before `d` (`dates[0 .. t-1]`, up to `lookback = 252` closes). Orders fill at `Open[d]`.

---

## 2. Shared Core 60/40 Signal (Strictly D-1)

Let `closes[s]` be the last up to `252` completed closes `< d` for symbol `s`.

### 2.1 Volatility & Regime Helpers
- **Log Realized Volatility (`rv(closes, W)`):**
  - Requires `len(closes) >= W + 1`. Take last `W + 1` closes, compute `W` log returns `r_i = ln(c_i / c_{i-1})`.
  - Sample std with `ddof = 1`, annualized by `sqrt(252)`.
- **EWMA Volatility (`ewma_vol(closes, com=60, min_periods=20, ann=261)`):**
  - Requires `len(closes) >= 21`. Simple returns `r_i = c_i / c_{i-1} - 1`.
  - `alpha = 1 / (1 + 60)`, `decay = 1 - alpha`. Iterate `num = decay * num + r^2`, `den = decay * den + 1`.
  - `sigma = sqrt(261 * num / den)` if `num / den > 1e-12` else `None`.
- **AA6 SPY Regime (`classify_spy_regime(closes["SPY"])`):**
  - `rv20 = rv(SPY, 20)`, `rv60 = rv(SPY, 60)` (if `rv20` is None -> `"MID_NEUTRAL"`).
  - `sma50 = mean(last 50 SPY closes)`, `below50 = (SPY[-1] < sma50)`, `ratio = rv20 / rv60`.
  - If `rv20 >= 0.28` OR `ratio >= 1.50` OR (`below50` AND `rv20 >= 0.22`) -> `"HIGH_STRESS"`.
  - Else if `(not below50)` AND `rv20 < 0.20` AND (`ratio is None` OR `ratio < 1.30`) -> `"CALM_UP"`.
  - Else -> `"MID_NEUTRAL"`.

### 2.2 Two Core Pods & 60/40 Blend
- **Pod 1 (`ETFVolParityPod`, weight `0.60`):**
  - Tickers: `SPY, QQQ, TLT, GLD, XLK`; Equity subset: `SPY, QQQ, XLK`.
  - For each ticker with `sig = ewma_vol(closes[s]) > 0.02`:
    `mult = 0.45` if (`regime == "HIGH_STRESS"` and `s in {SPY, QQQ, XLK}`) else `1.0`; `inv[s] = mult / sig`.
  - Normalize: `w_etf[s] = round(min(0.35, (inv[s] / sum(inv)) * 0.98), 5)`.
- **Pod 2 (`RiskParity3Pod`, weight `0.40`):**
  - Tickers: `SPY, TLT, GLD`. Require all 3 to have `rv20 > 0.02`.
  - `base[s] = (1 / rv20[s]) / sum(1 / rv20)`.
  - `est_vol = sum(base[s] * rv20[s])`, `scale = min(1.0, 0.10 / max(est_vol, 0.02))`.
  - `w_rp3[s] = round(base[s] * scale, 5)`.
- **Combined Core Raw Weights:**
  - `w_raw[s] = 0.60 * w_etf[s] + 0.40 * w_rp3[s]`.
  - Cap each asset at `0.35` (`v > 1e-4`); if `core_gross = sum(w_core) > 1.0`, renormalize to `1.0`.
- **Shared Portfolio Volatility (`port_vol`):**
  - Compute simple daily portfolio return `r_p(j) = sum(w_core[s] * (c_j/c_{j-1} - 1))` over last `20` and `60` days strictly `< d` (`ddof=1`, `sqrt(252)`).
  - `port_vol = max(v for v in (vol20, vol60) if v > 0.015)` else `0.08`.
- **D-1 Benchmark Rate Estimate (`rf_ann`):**
  - Last `w = min(21, t - 1)` simple daily returns of `BIL` strictly `< d`.
  - Filter out unadjusted monthly ex-dividend drops (`r > -0.001`).
  - If at least `max(5, w // 2)` clean days remain: `rf_ann = clamp(mean(clean) * 252, 0.0, 0.10)`; else compounded return clamped to `[0.0, 0.10]`.

---

## 3. Six Sleeves & Rebalance Logic

| Sleeve ID | Track | `target_vol` | `max_leverage` | `dd_warn` / scale | `dd_hard` / scale | `no_trade_band` | `allow_3x` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `cash_etf_conservative_1_5x` | `cash_etf` | 0.10 | 1.50 | -0.08 / 0.60 | -0.14 / 0.30 | 0.04 | false |
| `ibkr_margin_conservative_1_5x` | `ibkr_margin` | 0.10 | 1.50 | -0.08 / 0.60 | -0.14 / 0.30 | 0.04 | false |
| `cash_etf_balanced_2_0x` | `cash_etf` | 0.13 | 2.00 | -0.11 / 0.55 | -0.18 / 0.25 | 0.05 | false |
| `ibkr_margin_balanced_2_0x` | `ibkr_margin` | 0.13 | 1.90 | -0.11 / 0.55 | -0.18 / 0.25 | 0.05 | false |
| `cash_etf_aggressive_3_0x` | `cash_etf` | 0.18 | 3.00 | -0.15 / 0.50 | -0.24 / 0.25 | 0.06 | true |
| `ibkr_margin_aggressive_3_0x` | `ibkr_margin` | 0.18 | 1.95 | -0.15 / 0.50 | -0.24 / 0.25 | 0.06 | false |

- **Rebalance Trigger (evaluated at `Open[d]` using `open_dd = eq_open / max(peak_eq, eq_open) - 1`):**
  - Inception (`day_idx == 0`), OR `day_idx - last_rebalance_day_idx >= 5`, OR `HIGH_STRESS` regime entered/exited, OR `risk_state` (`NORMAL` / `WARN_THROTTLE` / `HARD_THROTTLE`) changed.
- **Target Scaling:**
  - For `ibkr_margin`: `max_lev = min(max_leverage, 2.0)` (Reg T `12 CFR 220.12`).
  - `vol_mult = min(max_lev / max(core_gross, 0.25), max(0.35, target_vol / port_vol))`.
  - `stress_cap = 1.0` if `regime == "HIGH_STRESS"` else `max_lev`.
  - `eff_gross = min(stress_cap, max_lev, core_gross * vol_mult * dd_scale)`.
  - `eff_targets[s] = w_core[s] * (eff_gross / core_gross)`.
- **Track Mapping:**
  - `ibkr_margin`: hold 1x ETFs directly (`desired_w = eff_targets`).
  - `cash_etf`: minimum-decay cash blending (`sum <= 0.995`, zero borrowing):
    - If `g <= 1.0`: 1x ETFs directly.
    - If `1.0 < g <= 2.0` or `not allow_3x`: blend `(2 - g)` in 1x ETF + `(g - 1)` in 2x ETF.
    - If `g > 2.0` and `allow_3x`: blend `(3 - g)` in 2x ETF + `(g - 2)` in 3x ETF (except `GLD` -> 100% `UGL`), cap total cash weight at `0.995`.
- **No-Trade Band & BIL Cash Sweep:**
  - For each risky symbol: trade to `tgt` if full exit, fresh entry (`tgt >= max(0.015, 0.5 * band)`), `|tgt - cur| > band`, or inception; else keep `cur`.
  - Cap risky sum at `0.995` (`cash_etf`) or `max_lev` (`ibkr_margin`).
  - Idle cash sweep into `BIL`: `target_idle = max(0, 0.99 - risky_sum)`; trade if `|target_idle - cur_bil| > 0.03`, fresh entry `>= 0.02`, or `target_idle < 0.02`; hold `BIL` only if `>= 0.02`.
- **Brokerage Fee:** `8.0 bp/side` (also stress at `26.0 bp/side`) charged on traded notional `|delta_w| * eq_open` whenever `|delta_w| > 1e-4`.

---

## 4. IBKR Margin Interest, Intraday Forced Liquidation & Insolvency

- **Official IBKR Pro USD Blended Tiered Accrual (`actual/360` calendar days):**
  - `cal_days = max(1, (date(d) - date(d_prev)).days)`.
  - `bm = max(0.0, rf_ann)`.
  - For opening borrowed principal `B = max(0, borrowed_usd)`:
    `interest = (min(B, 100_000) * (bm + 0.015) + max(0, B - 100_000) * (bm + 0.010)) * (cal_days / 360.0)`.
- **FINRA Rule 4210 Intraday-Low Maintenance (`25%`) & Dynamic `30%`-Recovery Liquidation:**
  - Using `eff_low = min(l, o, c)` for each held symbol on `ibkr_margin` when `B > 0`:
    `mv_low = sum(shares[s] * eff_low[s])`, `eq_low = mv_low - B`, `r_low = eq_low / mv_low`.
  - Effective distress slippage: `slip = max(0.0025, cost_rate)`.
  - If `r_low < 0.25`:
    - If `r_low <= slip` or `eq_low - mv_low * slip <= 0`: liquidate **100%** (`f = 1.0`).
    - Else solve closed-form recovery to `0.30`: `f = min(1.0, (0.30 - r_low) / (0.30 - slip))`.
    - Liquidate fraction `f` of every holding at `eff_low`, pay `slip` once on liquidated notional, reduce debt with net proceeds.
- **Insolvency (Negative Closing Equity):**
  - If `eq_close <= 0`: mark `insolvent = True`, record `margin_deficit_usd = -eq_close`, set `equity_usd = 0.0`, `positions = {}`, `effective_leverage = 0.0`; all subsequent days stay flat `$0.00`.

---

## 5. Required Verification Deliverables (Kiro Clean-Room Task #1)

1. **Part A — Clean-Room Parity Check (`8bp`, `2010-06-01..2026-12-04`):**
   - Implement completely independent share-count + USD cash-balance engine from this spec only.
   - Report CAGR, Sharpe, MDD, Turnover, Margin Interest, Worst Intraday Equity Ratio, Forced Liquidations across all 6 sleeves + `26bp` + Non-Tech (`SPY/TLT/GLD`) `8bp` & `26bp` + `2022–2026` + monthly `60/40 SPY/IEF`.
   - Test synthetic crashes (`-35.05%`, `-45%`, `-55%` close=open & close=low) and bad `TLT` low tick (`open * 0.01`).
2. **Part B — Korean Real-World Net Return Extension (NEW — High-Value Quant Build):**
   - Implement true **Korean retail after-tax & FX drag accounting** on top of the share ledger:
     - **Realized Capital Gains Tax (`22%` above `2.5M KRW/yr` annual basic deduction, moving-average cost basis)** vs annual mark-to-market approximation — quantify how much **turnover destroys tax-deferral compounding**!
     - **Non-deductible margin interest** (`소득세법 제97조·시행령 제163조` — verify net drag on IBKR sleeves vs Cash ETF sleeves).
     - **KRW/USD FX conversion spread sensitivity** (`0 / 5 / 15 / 50 bp` round-trip) + **15% US dividend withholding** sensitivity on `BIL` yield. *(Mark any unverified broker FX spread assumptions as `[미확인]`.)*
   - Output true net post-tax CAGR & Sharpe ranking across all 6 sleeves + Core 1x + monthly `60/40 SPY/IEF`!
3. **Part C — Statistical Rigor (Pure Python Stdlib):**
   - Implement **Politis–Romano Stationary Block-Bootstrap** (`B >= 1,000`, mean block length `L = 20`) and **Deflated Sharpe Ratio (DSR, N = 17)** to test whether any Track #2 sleeve's Sharpe significantly beats Core 1x or `60/40 SPY/IEF` (`p < 0.05`).
