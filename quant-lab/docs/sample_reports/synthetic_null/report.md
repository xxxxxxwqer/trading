# Research report 20261129-170837

> Research only. No orders were sent. Results are out-of-sample walk-forward, net of costs.

- data: `synthetic` 1min, 2021-01-04 to 2023-12-29, symbols ['SPY']
- costs: $0.0035/share commission + 1.0 bp slippage per unit traded
- walk-forward: train 120 sessions, test 40 sessions, rolling

**Note:** synthetic data. Results only show whether the machinery detects (or correctly rejects) effects planted in the simulator; they say nothing about real markets.

## Verdicts

| strategy | verdict | OOS Sharpe | 2x cost | DSR | PBO | random pct | t-stat | break-even bp | OOS days |
|---|---|---|---|---|---|---|---|---|---|
| intraday_momentum[SPY] | **REJECT** | -0.46 | -1.25 | 0.08 | 0.28 | 68.0% | -0.75 | 0.59 | 660 |
| noise_area[SPY] | **REJECT** | -0.17 | -0.73 | 0.36 | 0.95 | 73.1% | -0.27 | 1.02 | 660 |
| orb[SPY] | **REJECT** | 0.59 | 0.26 | 0.35 | 0.85 | 92.0% | 0.95 | 3.95 | 660 |

Thresholds: oos_sharpe_1x=0.5, oos_sharpe_2x=0.0, dsr=0.9, pbo_max=0.3, random_percentile=0.95, t_stat=3.0, min_oos_days=250

## intraday_momentum[SPY]

- reference: Gao et al. (2018) JFE 129(2); Baltussen et al. (2021) JFE 142(1)
- rationale: Late-informed traders and dealers' gamma hedging / leveraged-ETF rebalancing push the market in the direction of the day's move into the close.

Why not PROMISING:
- OOS Sharpe -0.46 <= 0.5
- Sharpe at 2x costs -1.25 <= 0
- Deflated Sharpe 0.08 <= 0.9
- beats only 68% of random-direction twins
- t-stat -0.75 <= 3.0 (Harvey-Liu-Zhu hurdle)

| metric | value |
|---|---|
| CAGR | -3.9% |
| annual vol | 8.0% |
| max drawdown | -26.2% |
| hit rate (active days) | 46.7% |
| active days | 570 / 660 |
| trades (position changes) | 1140 |
| avg daily turnover | 1.73 x equity |
| skew / kurtosis | -0.20 / 7.33 |
| Sharpe at 0x/1x/2x/3x cost | 0.32 / -0.46 / -1.25 / -2.03 |
| trials counted for DSR | 4 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 0.74 | 2.50 |
| 2021-08-16 to 2021-10-08 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 1.35 | 1.30 |
| 2021-10-11 to 2021-12-03 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 1.92 | 3.93 |
| 2021-12-06 to 2022-01-28 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 2.44 | 3.94 |
| 2022-01-31 to 2022-03-25 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 3.00 | -5.30 |
| 2022-03-28 to 2022-05-20 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 1.68 | -1.93 |
| 2022-05-23 to 2022-07-15 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 0.01 | -3.12 |
| 2022-07-18 to 2022-09-09 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | -1.72 | -2.62 |
| 2022-09-12 to 2022-11-04 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | -2.16 | -3.88 |
| 2022-11-07 to 2022-12-30 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | -0.87 | -2.95 |
| 2023-01-02 to 2023-02-24 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | -0.90 | -1.77 |
| 2023-02-27 to 2023-04-21 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0}` | 0.06 | -2.75 |
| 2023-04-24 to 2023-06-16 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | -0.81 | 2.53 |
| 2023-06-19 to 2023-08-11 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 0.33 | -2.11 |
| 2023-08-14 to 2023-10-06 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0}` | -0.50 | 0.81 |
| 2023-10-09 to 2023-12-01 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0025}` | 0.28 | -1.05 |
| 2023-12-04 to 2023-12-29 | `{'predictor_end': '15:30', 'entry': '15:30', 'min_abs': 0.0}` | -0.34 | 0.54 |

## noise_area[SPY]

- reference: Zarattini, Aziz & Barbon (2024) Swiss Finance Institute RP 24-97
- rationale: A move outside the typical intraday range for this time of day signals an order-flow imbalance that tends to persist (trend-following on intraday supply/demand shocks).

Why not PROMISING:
- OOS Sharpe -0.17 <= 0.5
- Sharpe at 2x costs -0.73 <= 0
- Deflated Sharpe 0.36 <= 0.9
- PBO 0.95 >= 0.3
- beats only 73% of random-direction twins
- t-stat -0.27 <= 3.0 (Harvey-Liu-Zhu hurdle)

| metric | value |
|---|---|
| CAGR | -2.9% |
| annual vol | 12.7% |
| max drawdown | -16.7% |
| hit rate (active days) | 35.9% |
| active days | 415 / 660 |
| trades (position changes) | 1320 |
| avg daily turnover | 2.00 x equity |
| skew / kurtosis | 1.73 / 11.40 |
| Sharpe at 0x/1x/2x/3x cost | 0.40 / -0.17 / -0.73 / -1.28 |
| trials counted for DSR | 7 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'vm': 1.5, 'vwap_stop': True}` | 1.59 | 2.47 |
| 2021-08-16 to 2021-10-08 | `{'vm': 1.5, 'vwap_stop': True}` | 2.08 | 0.23 |
| 2021-10-11 to 2021-12-03 | `{'vm': 1.5, 'vwap_stop': True}` | 1.26 | 1.37 |
| 2021-12-06 to 2022-01-28 | `{'vm': 1.5, 'vwap_stop': True}` | 1.52 | 0.77 |
| 2022-01-31 to 2022-03-25 | `{'vm': 1.0, 'vwap_stop': True}` | 1.02 | -3.85 |
| 2022-03-28 to 2022-05-20 | `{'vm': 1.0, 'vwap_stop': False}` | 1.01 | -0.23 |
| 2022-05-23 to 2022-07-15 | `{'vm': 1.0, 'vwap_stop': True}` | -0.10 | -3.55 |
| 2022-07-18 to 2022-09-09 | `{'vm': 1.0, 'vwap_stop': False}` | -1.43 | -0.33 |
| 2022-09-12 to 2022-11-04 | `{'vm': 1.0, 'vwap_stop': False}` | -0.89 | 2.94 |
| 2022-11-07 to 2022-12-30 | `{'vm': 1.0, 'vwap_stop': False}` | 0.45 | -0.99 |
| 2023-01-02 to 2023-02-24 | `{'vm': 1.0, 'vwap_stop': True}` | 0.85 | -5.52 |
| 2023-02-27 to 2023-04-21 | `{'vm': 1.5, 'vwap_stop': True}` | 0.70 | -0.38 |
| 2023-04-24 to 2023-06-16 | `{'vm': 1.0, 'vwap_stop': False}` | -0.80 | -0.91 |
| 2023-06-19 to 2023-08-11 | `{'vm': 1.0, 'vwap_stop': False}` | -0.79 | 0.83 |
| 2023-08-14 to 2023-10-06 | `{'vm': 1.0, 'vwap_stop': False}` | 0.89 | -0.61 |
| 2023-10-09 to 2023-12-01 | `{'vm': 1.0, 'vwap_stop': True}` | -0.03 | -3.80 |
| 2023-12-04 to 2023-12-29 | `{'vm': 1.0, 'vwap_stop': True}` | -0.43 | 0.82 |

## orb[SPY]

- reference: Zarattini, Barbon & Aziz (2024) Swiss Finance Institute RP 24-98
- rationale: News-driven 'stocks in play' attract informed and momentum traders; the opening range direction reveals the day's dominant order flow.

Why not PROMISING:
- Deflated Sharpe 0.35 <= 0.9
- PBO 0.85 >= 0.3
- beats only 92% of random-direction twins
- t-stat 0.95 <= 3.0 (Harvey-Liu-Zhu hurdle)

| metric | value |
|---|---|
| CAGR | 5.1% |
| annual vol | 9.2% |
| max drawdown | -12.6% |
| hit rate (active days) | 21.4% |
| active days | 280 / 660 |
| trades (position changes) | 560 |
| avg daily turnover | 0.85 x equity |
| skew / kurtosis | 4.95 / 35.74 |
| Sharpe at 0x/1x/2x/3x cost | 0.92 / 0.59 / 0.26 / -0.08 |
| trials counted for DSR | 11 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.85 | 2.47 |
| 2021-08-16 to 2021-10-08 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 2.16 | 2.40 |
| 2021-10-11 to 2021-12-03 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 2.49 | -0.18 |
| 2021-12-06 to 2022-01-28 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.63 | -0.40 |
| 2022-01-31 to 2022-03-25 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 1.45 | 0.00 |
| 2022-03-28 to 2022-05-20 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 1.45 | 0.00 |
| 2022-05-23 to 2022-07-15 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2022-07-18 to 2022-09-09 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2022-09-12 to 2022-11-04 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2022-11-07 to 2022-12-30 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2023-01-02 to 2023-02-24 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 0.22 | -3.16 |
| 2023-02-27 to 2023-04-21 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2023-04-24 to 2023-06-16 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2023-06-19 to 2023-08-11 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 0.63 | 2.34 |
| 2023-08-14 to 2023-10-06 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 2.08 | 0.70 |
| 2023-10-09 to 2023-12-01 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 1.45 | 0.00 |
| 2023-12-04 to 2023-12-29 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 1.45 | 0.00 |

## Equity

![equity](equity.png)

## Agent log

```
run 20261129-170837: config {'source': 'synthetic', 'source_kwargs': {'momentum_beta': 0.0, 'seed': 11}, 'symbols': ['SPY'], 'pair': None, 'start': '2021-01-04', 'end': '2023-12-29', 'interval': '1min', 'strategies': ['intraday_momentum', 'noise_area', 'orb'], 'train_days': 120, 'test_days': 40, 'commission_per_share': 0.0035, 'slippage_bps': 1.0, 'out_dir': 'reports/synthetic_null', 'llm_summary': False}
loaded SPY: 304,200 bars, 780 sessions (synthetic, 1min)
intraday_momentum[SPY]: OOS Sharpe -0.46 (2x cost -1.25), DSR 0.08, PBO 0.28, random pct 0.68 -> REJECT
noise_area[SPY]: OOS Sharpe -0.17 (2x cost -0.73), DSR 0.36, PBO 0.95, random pct 0.73 -> REJECT
orb[SPY]: OOS Sharpe 0.59 (2x cost 0.26), DSR 0.35, PBO 0.85, random pct 0.92 -> REJECT
```