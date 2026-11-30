# Research report 20261129-170638

> Research only. No orders were sent. Results are out-of-sample walk-forward, net of costs.

- data: `synthetic` 1min, 2021-01-04 to 2023-12-29, symbols ['SPY'], pair ['PAIR_B', 'PAIR_A']
- costs: $0.0035/share commission + 1.0 bp slippage per unit traded
- walk-forward: train 120 sessions, test 40 sessions, rolling

**Note:** synthetic data. Results only show whether the machinery detects (or correctly rejects) effects planted in the simulator; they say nothing about real markets.

## Verdicts

| strategy | verdict | OOS Sharpe | 2x cost | DSR | PBO | random pct | t-stat | break-even bp | OOS days |
|---|---|---|---|---|---|---|---|---|---|
| intraday_momentum[SPY] | **PROMISING** | 6.73 | 5.99 | 1.00 | 0.00 | 100.0% | 10.89 | 13.69 | 660 |
| intraday_momentum_hmm[SPY] | **PROMISING** | 3.38 | 2.98 | 1.00 | 0.00 | 100.0% | 5.47 | 12.53 | 660 |
| noise_area[SPY] | **REJECT** | 0.97 | 0.49 | 0.79 | 0.16 | 99.0% | 1.57 | 4.21 | 660 |
| orb[SPY] | **REJECT** | 0.93 | 0.53 | 0.03 | 0.02 | 98.6% | 1.50 | 4.66 | 660 |
| pairs_kalman[PAIR_B,PAIR_A] | **REJECT** | -19.74 | -43.46 | 0.00 | 0.00 | 100.0% | -31.94 | 0.67 | 660 |

Thresholds: oos_sharpe_1x=0.5, oos_sharpe_2x=0.0, dsr=0.9, pbo_max=0.3, random_percentile=0.95, t_stat=3.0, min_oos_days=250

## intraday_momentum[SPY]

- reference: Gao et al. (2018) JFE 129(2); Baltussen et al. (2021) JFE 142(1)
- rationale: Late-informed traders and dealers' gamma hedging / leveraged-ETF rebalancing push the market in the direction of the day's move into the close.

| metric | value |
|---|---|
| CAGR | 61.3% |
| annual vol | 7.2% |
| max drawdown | -3.4% |
| hit rate (active days) | 70.1% |
| active days | 512 / 660 |
| trades (position changes) | 1024 |
| avg daily turnover | 1.55 x equity |
| skew / kurtosis | 0.91 / 7.13 |
| Sharpe at 0x/1x/2x/3x cost | 7.45 / 6.73 / 5.99 / 5.24 |
| trials counted for DSR | 4 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 6.40 | 6.60 |
| 2021-08-16 to 2021-10-08 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0}` | 6.31 | 5.93 |
| 2021-10-11 to 2021-12-03 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0}` | 5.82 | 9.96 |
| 2021-12-06 to 2022-01-28 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0}` | 7.32 | 9.04 |
| 2022-01-31 to 2022-03-25 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 7.21 | 6.17 |
| 2022-03-28 to 2022-05-20 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 8.32 | 7.41 |
| 2022-05-23 to 2022-07-15 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 7.67 | 2.61 |
| 2022-07-18 to 2022-09-09 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 5.02 | 7.60 |
| 2022-09-12 to 2022-11-04 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 5.82 | 5.27 |
| 2022-11-07 to 2022-12-30 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 5.17 | 5.34 |
| 2023-01-02 to 2023-02-24 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0}` | 6.55 | 6.14 |
| 2023-02-27 to 2023-04-21 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 6.85 | 10.70 |
| 2023-04-24 to 2023-06-16 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 8.63 | 8.65 |
| 2023-06-19 to 2023-08-11 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 9.40 | 5.50 |
| 2023-08-14 to 2023-10-06 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 8.01 | 9.91 |
| 2023-10-09 to 2023-12-01 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0025}` | 7.74 | 5.52 |
| 2023-12-04 to 2023-12-29 | `{'predictor_end': '10:00', 'entry': '15:30', 'min_abs': 0.0}` | 7.05 | 12.90 |

## intraday_momentum_hmm[SPY]

- reference: Gao et al. (2018) JFE 129(2); Baltussen et al. (2021) JFE 142(1)
- rationale: Late-informed traders and dealers' gamma hedging / leveraged-ETF rebalancing push the market in the direction of the day's move into the close.

| metric | value |
|---|---|
| CAGR | 19.9% |
| annual vol | 5.4% |
| max drawdown | -3.2% |
| hit rate (active days) | 70.7% |
| active days | 215 / 660 |
| trades (position changes) | 430 |
| avg daily turnover | 0.65 x equity |
| skew / kurtosis | 1.46 / 17.09 |
| Sharpe at 0x/1x/2x/3x cost | 3.77 / 3.38 / 2.98 / 2.56 |
| trials counted for DSR | 6 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 1.01 | 4.05 |
| 2021-08-16 to 2021-10-08 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 0.99 | 4.44 |
| 2021-10-11 to 2021-12-03 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 3.15 | 4.11 |
| 2021-12-06 to 2022-01-28 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 3.85 | 0.00 |
| 2022-01-31 to 2022-03-25 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 2.88 | 0.00 |
| 2022-03-28 to 2022-05-20 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 7.00 | 7.19 |
| 2022-05-23 to 2022-07-15 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 2.65 | -1.59 |
| 2022-07-18 to 2022-09-09 | `{'predictor_end': '15:30', 'entry': '15:30', 'p_min': 0.5}` | 2.05 | 2.90 |
| 2022-09-12 to 2022-11-04 | `{'predictor_end': '15:30', 'entry': '15:30', 'p_min': 0.5}` | 1.94 | 1.12 |
| 2022-11-07 to 2022-12-30 | `{'predictor_end': '15:30', 'entry': '15:30', 'p_min': 0.5}` | 1.78 | 1.56 |
| 2023-01-02 to 2023-02-24 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 2.47 | 2.86 |
| 2023-02-27 to 2023-04-21 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 4.01 | 10.69 |
| 2023-04-24 to 2023-06-16 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 4.38 | 5.69 |
| 2023-06-19 to 2023-08-11 | `{'predictor_end': '15:30', 'entry': '15:30', 'p_min': 0.5}` | 3.26 | 0.00 |
| 2023-08-14 to 2023-10-06 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 2.18 | 0.00 |
| 2023-10-09 to 2023-12-01 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 6.80 | 6.99 |
| 2023-12-04 to 2023-12-29 | `{'predictor_end': '10:00', 'entry': '15:30', 'p_min': 0.5}` | 4.27 | 0.00 |

## noise_area[SPY]

- reference: Zarattini, Aziz & Barbon (2024) Swiss Finance Institute RP 24-97
- rationale: A move outside the typical intraday range for this time of day signals an order-flow imbalance that tends to persist (trend-following on intraday supply/demand shocks).

Why not PROMISING:
- Deflated Sharpe 0.79 <= 0.9
- t-stat 1.57 <= 3.0 (Harvey-Liu-Zhu hurdle)

| metric | value |
|---|---|
| CAGR | 11.5% |
| annual vol | 12.0% |
| max drawdown | -10.6% |
| hit rate (active days) | 38.4% |
| active days | 370 / 660 |
| trades (position changes) | 1072 |
| avg daily turnover | 1.62 x equity |
| skew / kurtosis | 2.34 / 15.72 |
| Sharpe at 0x/1x/2x/3x cost | 1.45 / 0.97 / 0.49 / 0.01 |
| trials counted for DSR | 9 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'vm': 1.5, 'vwap_stop': True}` | 1.53 | 0.67 |
| 2021-08-16 to 2021-10-08 | `{'vm': 1.5, 'vwap_stop': True}` | 0.24 | 1.30 |
| 2021-10-11 to 2021-12-03 | `{'vm': 1.0, 'vwap_stop': False}` | 1.57 | -3.60 |
| 2021-12-06 to 2022-01-28 | `{'vm': 1.0, 'vwap_stop': False}` | 1.69 | -2.27 |
| 2022-01-31 to 2022-03-25 | `{'vm': 1.0, 'vwap_stop': False}` | 1.08 | 0.21 |
| 2022-03-28 to 2022-05-20 | `{'vm': 1.5, 'vwap_stop': True}` | 0.87 | 0.26 |
| 2022-05-23 to 2022-07-15 | `{'vm': 1.5, 'vwap_stop': True}` | 0.67 | -1.53 |
| 2022-07-18 to 2022-09-09 | `{'vm': 1.5, 'vwap_stop': True}` | 0.29 | 2.36 |
| 2022-09-12 to 2022-11-04 | `{'vm': 1.5, 'vwap_stop': True}` | 0.78 | 3.05 |
| 2022-11-07 to 2022-12-30 | `{'vm': 1.5, 'vwap_stop': True}` | 1.50 | 3.53 |
| 2023-01-02 to 2023-02-24 | `{'vm': 1.5, 'vwap_stop': True}` | 2.84 | 0.85 |
| 2023-02-27 to 2023-04-21 | `{'vm': 1.5, 'vwap_stop': True}` | 2.20 | 2.71 |
| 2023-04-24 to 2023-06-16 | `{'vm': 1.5, 'vwap_stop': True}` | 2.18 | 2.19 |
| 2023-06-19 to 2023-08-11 | `{'vm': 1.0, 'vwap_stop': True}` | 1.67 | 5.06 |
| 2023-08-14 to 2023-10-06 | `{'vm': 1.0, 'vwap_stop': True}` | 3.79 | -3.69 |
| 2023-10-09 to 2023-12-01 | `{'vm': 1.5, 'vwap_stop': True}` | 1.68 | 1.18 |
| 2023-12-04 to 2023-12-29 | `{'vm': 1.5, 'vwap_stop': True}` | 1.41 | -0.36 |

## orb[SPY]

- reference: Zarattini, Barbon & Aziz (2024) Swiss Finance Institute RP 24-98
- rationale: News-driven 'stocks in play' attract informed and momentum traders; the opening range direction reveals the day's dominant order flow.

Why not PROMISING:
- Deflated Sharpe 0.03 <= 0.9
- t-stat 1.50 <= 3.0 (Harvey-Liu-Zhu hurdle)

| metric | value |
|---|---|
| CAGR | 11.1% |
| annual vol | 12.1% |
| max drawdown | -11.4% |
| hit rate (active days) | 18.6% |
| active days | 441 / 660 |
| trades (position changes) | 882 |
| avg daily turnover | 1.34 x equity |
| skew / kurtosis | 5.07 / 36.00 |
| Sharpe at 0x/1x/2x/3x cost | 1.32 / 0.93 / 0.53 / 0.14 |
| trials counted for DSR | 13 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.86 | 0.55 |
| 2021-08-16 to 2021-10-08 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 2.01 | 0.00 |
| 2021-10-11 to 2021-12-03 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 2.01 | -2.51 |
| 2021-12-06 to 2022-01-28 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.73 | -1.92 |
| 2022-01-31 to 2022-03-25 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.41 | 1.21 |
| 2022-03-28 to 2022-05-20 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.23 | -0.30 |
| 2022-05-23 to 2022-07-15 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2022-07-18 to 2022-09-09 | `{'or_minutes': 15, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 0.00 | 0.00 |
| 2022-09-12 to 2022-11-04 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.13 | 2.39 |
| 2022-11-07 to 2022-12-30 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.87 | 2.26 |
| 2023-01-02 to 2023-02-24 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 3.27 | 2.34 |
| 2023-02-27 to 2023-04-21 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 2.29 | 3.52 |
| 2023-04-24 to 2023-06-16 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 2.72 | 2.00 |
| 2023-06-19 to 2023-08-11 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 2.60 | -1.04 |
| 2023-08-14 to 2023-10-06 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 0.0}` | 1.99 | -8.58 |
| 2023-10-09 to 2023-12-01 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 1.45 | 0.00 |
| 2023-12-04 to 2023-12-29 | `{'or_minutes': 5, 'stop_atr': 0.1, 'rvol_min': 2.0}` | 1.45 | 0.00 |

## pairs_kalman[PAIR_B,PAIR_A]

- reference: Gatev, Goetzmann & Rouwenhorst (2006) RFS; Avellaneda & Lee (2010) QF
- rationale: Two economically linked assets (same index/sector exposure) share a common price component; the residual mean-reverts as arbitrageurs close the gap.

Why not PROMISING:
- OOS Sharpe -19.74 <= 0.5
- Sharpe at 2x costs -43.46 <= 0
- Deflated Sharpe 0.00 <= 0.9
- t-stat -31.94 <= 3.0 (Harvey-Liu-Zhu hurdle)

| metric | value |
|---|---|
| CAGR | -46.9% |
| annual vol | 3.2% |
| max drawdown | -80.9% |
| hit rate (active days) | 10.6% |
| active days | 660 / 660 |
| trades (position changes) | 76062 |
| avg daily turnover | 23.24 x equity |
| skew / kurtosis | -0.35 / 3.65 |
| Sharpe at 0x/1x/2x/3x cost | 11.84 / -19.74 / -43.46 / -55.17 |
| trials counted for DSR | 17 |

Walk-forward folds:

| test window | chosen params | IS Sharpe | OOS Sharpe |
|---|---|---|---|
| 2021-06-21 to 2021-08-13 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -18.09 | -20.07 |
| 2021-08-16 to 2021-10-08 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -18.37 | -17.82 |
| 2021-10-11 to 2021-12-03 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -17.87 | -19.00 |
| 2021-12-06 to 2022-01-28 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -19.05 | -19.54 |
| 2022-01-31 to 2022-03-25 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -18.87 | -11.32 |
| 2022-03-28 to 2022-05-20 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -16.10 | -21.84 |
| 2022-05-23 to 2022-07-15 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -16.67 | -16.74 |
| 2022-07-18 to 2022-09-09 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -15.54 | -19.55 |
| 2022-09-12 to 2022-11-04 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -18.57 | -20.77 |
| 2022-11-07 to 2022-12-30 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -18.72 | -22.17 |
| 2023-01-02 to 2023-02-24 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -20.81 | -19.88 |
| 2023-02-27 to 2023-04-21 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -20.97 | -23.78 |
| 2023-04-24 to 2023-06-16 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -21.98 | -27.39 |
| 2023-06-19 to 2023-08-11 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -23.50 | -22.58 |
| 2023-08-14 to 2023-10-06 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -24.60 | -18.10 |
| 2023-10-09 to 2023-12-01 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -22.03 | -21.57 |
| 2023-12-04 to 2023-12-29 | `{'entry': 2.0, 'exit': 0.5, 'delta': 1e-08}` | -20.61 | -24.80 |

## Equity

![equity](equity.png)

## Agent log

```
run 20261129-170638: config {'source': 'synthetic', 'source_kwargs': {'momentum_beta': 0.4, 'seed': 7}, 'symbols': ['SPY'], 'pair': ['PAIR_B', 'PAIR_A'], 'start': '2021-01-04', 'end': '2023-12-29', 'interval': '1min', 'strategies': ['intraday_momentum', 'intraday_momentum_hmm', 'noise_area', 'orb', 'pairs_kalman'], 'train_days': 120, 'test_days': 40, 'commission_per_share': 0.0035, 'slippage_bps': 1.0, 'out_dir': 'reports/synthetic_demo', 'llm_summary': False}
loaded SPY: 304,200 bars, 780 sessions (synthetic, 1min)
loaded PAIR_B: 304,200 bars, 780 sessions (synthetic, 1min)
loaded PAIR_A: 304,200 bars, 780 sessions (synthetic, 1min)
intraday_momentum[SPY]: OOS Sharpe 6.73 (2x cost 5.99), DSR 1.00, PBO 0.00, random pct 1.00 -> PROMISING
intraday_momentum_hmm[SPY]: OOS Sharpe 3.38 (2x cost 2.98), DSR 1.00, PBO 0.00, random pct 1.00 -> PROMISING
noise_area[SPY]: OOS Sharpe 0.97 (2x cost 0.49), DSR 0.79, PBO 0.16, random pct 0.99 -> REJECT
orb[SPY]: OOS Sharpe 0.93 (2x cost 0.53), DSR 0.03, PBO 0.02, random pct 0.99 -> REJECT
pairs_kalman[PAIR_B,PAIR_A]: OOS Sharpe -19.74 (2x cost -43.46), DSR 0.00, PBO 0.00, random pct 1.00 -> REJECT
```