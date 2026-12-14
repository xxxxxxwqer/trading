# Pre-Registration Spec Template (Anti-Overfitting Gate)

Complete and commit this file **BEFORE** running any backtest on the hypothesis.

- **Study ID:** `<slug>`
- **Reserved Trial #:** `<next integer from hedge-fund/audit/trials.jsonl>`
- **Author AI:** `Kiro CLI (quant-research-spec)`
- **Date (UTC):** `YYYY-MM-DD`

## 1. Economic Hypothesis (Why Should This Work Out-of-Sample?)
- Mechanism (structural carry, risk premium, tax deferral, turnover/friction reduction, etc.):
- Why it should survive BOTH low-rate (2010–2021) AND high-rate/inflation (2022–2026) regimes:

## 2. Exact ETF Universe & Data Constraints
- Tickers (100% real liquid US ETFs, inception dates verified, zero hindsight selection):
- Data source(s) & date range:
- Non-Tech robustness subset (`SPY/TLT/GLD` or ex-QQQ/XLK):

## 3. Pre-Registered Parameter Grid (MAX 6 COMBINATIONS TOTAL)
| Config # | Parameters | Economic Justification |
| :---: | :--- | :--- |
| 1 | | |
| 2 | | |

*(No post-hoc parameter tweaks allowed. Any extra configuration requires a new pre-registered trial number.)*

## 4. Mandatory Benchmarks & Acceptance Gates (ALL Must Pass)
1. **Null Benchmark:** Beats `Core 70% + BIL 30%` (for satellite/alpha) OR beats current locked baseline (`Core v1.2` / `Track #2 v1.1`) on **Excess Sharpe over `BIL`**.
2. **Cost & Tax Survival:** Improves net CAGR & Sharpe at BOTH `8bp` AND `26bp` + Korean realized `22%` CGT (moving-average cost basis, non-deductible margin interest).
3. **Non-Tech Stress:** Remains competitive vs monthly `60/40 SPY/IEF` when `QQQ/XLK` are removed (`Non-Tech + 8bp` and `Non-Tech + 26bp`).
4. **Statistical Significance:** Stationary Block-Bootstrap (`B >= 1,000`, `L = 20`) `p < 0.05` AND Deflated Sharpe Ratio `DSR >= 0.95` accounting for cumulative `N` trials.
5. **Drawdown & Tail Guard:** Does not worsen MDD by `> 1.5%p` (or `> 0%p` for defensive sleeves); passes synthetic `-35%/-45%/-55%` and `-20%` overnight gap checks.

## 5. Pre-Mortem & Kill Conditions
- Strongest reasons this idea will FAIL:
- Automatic `REJECT` triggers:
