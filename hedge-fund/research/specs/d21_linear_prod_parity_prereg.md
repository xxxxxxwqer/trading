# Pre-Registration Spec: Production-Parity `d21-linear` Research (`Track #2 v1.2` Candidate)

- **Study ID:** `d21_linear_prod_parity`
- **Reserved Trial #:** `22` (in `hedge-fund/audit/trials.jsonl`, cumulative `N = 29 + 2 = 31` for DSR)
- **Built By Model:** `Gemini 4 Neon (Antigravity)`
- **Date (UTC):** `2026-12-14`
- **Isolation Guarantee:** Zero edits to any locked Arena, Core v1.2 (`fund-lock-v1.2`), Track #2 v1.1 (`fund-lev-lock-v1.1`), or `state/` files.

## 1. Economic Hypothesis
In Track #2 v1.1 (`5d` rebalance + discrete step drawdown throttle `dd_warn`/`dd_hard`), crossing discrete DD cliffs triggers off-schedule rebalances (`risk_esc`) and high turnover (`5.9x–12.5x/yr`), which severely degrades `26bp` returns and destroys Korean realized-CGT tax-deferral compounding while also creating discrete-threshold path chaos (`±0.3–0.5%p`).

Replacing `5d` cadence with monthly **`21d`** cadence and replacing the cliff-edge drawdown throttle with a **continuous linear drawdown interpolation** (`dd_scale = 1.0` at `dd_warn`, linearly interpolated down to `dd_hard_scale` at `dd_hard`) should:
1. Cut annual turnover by `>= 30%`.
2. Significantly improve `26bp` gross, `26bp` Korean moving-average after-tax, and `Non-Tech (SPY/TLT/GLD) + 26bp` CAGR and Sharpe vs `v1.1` baseline across both halves of the sample (`2010–2018` and `2019–2026`).
3. Preserve worst intraday maintenance equity ratio (`> 0.40`, `0` forced liquidations) and avoid worsening MDD by `> 1.5%p`.

## 2. Exact Pre-Registered Variants (MAX 2 — ZERO Extra Parameter Sweeping)
All other production v1.1 rules remain **100% identical** (`leveraged_config.json` sleeves, `target_vol`, `max_leverage`, `no_trade_band`, `BIL` 21d ex-div proxy, IBKR Pro blended actual/360 tiers, Reg T `<= 2.0x`, FINRA 25% -> 30% dynamic liquidation, AA6 `HIGH_STRESS` regime flip trigger).

| Variant ID | Rebalance Cadence | Drawdown Throttle | Off-Schedule Risk Rebalance |
| :--- | :---: | :--- | :--- |
| `d21_linear_pure` | `21` trading days | Continuous linear `[dd_warn -> 1.0, dd_hard -> dd_hard_scale]` | Regime flip (`HIGH_STRESS`) only |
| `d21_linear_hard_esc` | `21` trading days | Same continuous linear interpolation | Regime flip OR entering `open_dd <= dd_hard` |

## 3. Data & Exact Accounting
- **Cache:** Local Yahoo total-return cache (`2010-06-01 .. 2026-12-04`, `4,155` trading days; single price vendor Yahoo Finance).
- **Korean After-Tax Model:** Exact share-lot moving-average cost basis realized `22%` CGT above `2.5M KRW/yr` (`1,300 KRW/USD` `[미확인]` constant deduction conversion), IBKR margin interest non-deductible (`소득세법 제97조·시행령 제163조`), `15%` US withholding proxy on positive `BIL` adjusted deltas (`[미확인]`), proportional `net/gross` annual tax compounding.

## 4. Mandatory Acceptance Gates (ALL Must Pass for Promotion Consideration)
1. **Turnover & 26bp After-Tax Improvement:** Beats `v1.1` baseline on `26bp` Korean after-tax CAGR & Sharpe with stationary block-bootstrap (`B=1,000, L=20, seed=56017`) `p < 0.05`.
2. **Walk-Forward Stability:** Beats `v1.1` baseline on `26bp` Korean after-tax CAGR AND Sharpe in **BOTH** `2010-06-01..2018-12-31` and `2019-01-01..2026-12-04`.
3. **Non-Tech + 26bp Survival:** Beats `v1.1` baseline on `SPY/TLT/GLD + 26bp` with `p < 0.05`.
4. **Tail & Margin Safety:** MDD degradation `<= 1.5%p` vs `v1.1`; `0` forced liquidations; `worst_intraday_eq_ratio >= 0.40`; `max_rebalance_gross <= 2.0x`.
5. **Statistical Honesty:** Report `vs monthly 60/40 SPY/IEF` `p-value` and cumulative `N = 31` daily-unit `DSR` openly without hiding failures.
