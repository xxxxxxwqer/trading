# AI Trading Arena 일일 리포트 — Day 8 / 30 (2026-12-07)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐**: 2026년 12월 7일 정규장(Regular Session)은 전형적인 **RISK-OFF / DEFENSIVE** 장세로 마감되었습니다. 벤치마크 SPY는 전일 대비 `-1.16%` 하락한 719.71(`-0.95%` 일간 등락률 반영), QQQ는 `-1.81%` 하락한 642.74를 기록하며 기술주 중심의 강한 조정을 겪었습니다.
- **에이전트 성과 요약**: 총 36개 에이전트 중 벤치마크(SPY Buy-and-Hold) 수익률을 상회한 에이전트는 단 2개(`xs_short_reversal`, `value_momentum`)에 불과하며, 전체 에이전트 평균 일간 수익률은 `-0.53%`, 누적 기준 랜덤 대조군 대비 우위 에이전트는 30개로 집계되었습니다. 파산(BLOWN_UP) 및 서킷 브레이커 발동(DAILY_HALTED) 에이전트는 발생하지 않았습니다.
- **특이 사항**: 14번 `claude_rmp` 에이전트는 리스크-오프 필터(Regime Filter) 발동으로 전 사이클 `SKIP_REGIME_OFF` 코드를 기록하며 현금 관망 상태를 유지했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 및 지수 동향
- **주요 지수**: SPY는 719.71(`-1.16%` 1D, `-1.70%` 5D), QQQ는 642.74(`-1.81%` 1D, `-2.32%` 5D)로 하락 마감했습니다. 채권 시장의 TLT는 `+0.11%` 소폭 상승한 80.59를 기록하며 안전자산 선호 및 금리 하향 안정세를 반영했고, 금(GLD)은 `-0.31%` 조정을 받았습니다.
- **오프닝 레인지 바운더리(ORB)**: SPY는 ORB Low(722.19)를 `-0.34%` 이탈하며 약세 흐름을 보였고, QQQ는 ORB 범위 내(642.25 ~ 647.58)에서 공방을 벌였습니다.

### 2.2 내부 지표 및 모멘텀 구조
- **시장 내부 지표**: 50일 이내 이평선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **37.7%**로 위축되었으며, 단기/중기 변동성 비율(`rv10_rv60_ratio`)은 **1.64**로 변동성 확대 국면을 가리킵니다.
- **상/하위 상대강도(RS vs SPY)**:
  - 상위 5위: `PANW` (+6.59), `META` (+4.78), `DIS` (+4.11), `PLTR` (+3.72), `TMO` (+3.31)
  - 하위 5위: `INTC` (-4.16), `QCOM` (-4.87), `TSLA` (-8.75), `ORCL` (-8.75), `NVDA` (-9.39)
- **과매수/과매도 분포**: RSI 14 기준 과매수 종목은 `META` (81.8), `DIS` (77.1)이며, 과매도 종목은 `TSLA` (20.8), `INTC` (23.6), `GE` (24.5), `JPM` (25.5), `SMH` (25.6), `XLK` (26.0), `QQQ` (26.8), `MRK` (27.1), `SPY` (27.6), `AMD` (28.0), `DIA` (28.6), `ORCL` (29.2), `NVDA` (29.8) 등 대거 포진했습니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 ID | 에이전트 명칭 | 전략군 | 총 자산 ($) | 일일 PnL (%) | 누적 수익률 (%) | VS SPY (pp) | MDD (%) | 승률 (%) | 총 체결 | 상태 |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,373.10 | -0.74 | +3.73 | +1.27 | -2.81 | 65.0 | 45 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,310.96 | -0.23 | +3.11 | +0.65 | -1.06 | N/A | 5 | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY/대조군 (3) | 10,245.81 | -0.95 | +2.46 | 0.00 | -2.89 | N/A | 1 | ACTIVE |
| 4 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,108.28 | +0.06 | +1.08 | -1.38 | -0.69 | N/A | 5 | ACTIVE |
| 5 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,076.80 | -0.10 | +0.77 | -1.69 | -1.41 | 33.3 | 11 | ACTIVE |
| 6 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,042.05 | -0.07 | +0.42 | -2.04 | -0.41 | N/A | 3 | ACTIVE |
| 7 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 0.00 | +0.35 | -2.11 | -0.50 | 100.0 | 4 | ACTIVE |
| 8 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini) | Gemini LLM (4) | 10,034.14 | -1.16 | +0.34 | -2.12 | -3.31 | 44.4 | 21 | ACTIVE |
| 9 | `style_congress` | 12. Congress Style (House PTR) | 공시 스타일 (2) | 10,021.19 | -1.97 | +0.21 | -2.25 | -3.48 | 25.0 | 13 | ACTIVE |
| 10 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,020.64 | -0.30 | +0.21 | -2.25 | -0.64 | N/A | 5 | ACTIVE |
| 11 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,018.05 | -0.04 | +0.18 | -2.28 | -1.36 | 50.0 | 5 | ACTIVE |
| 12 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,003.22 | -0.31 | +0.03 | -2.43 | -1.07 | 55.6 | 18 | ACTIVE |
| 13 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime | 코딩 기반 (27) | 10,001.68 | -0.09 | +0.02 | -2.44 | -0.98 | N/A | 4 | ACTIVE |
| 14 | `llm_cautious` | 8. Cautious Risk-First (Gemini) | Gemini LLM (4) | 10,000.00 | 0.00 | 0.00 | -2.46 | 0.00 | N/A | 0 | ACTIVE |
| 15 | `claude_rmp` | 14. Claude Residual-Momentum | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | -2.46 | 0.00 | N/A | 0 | ACTIVE |
| 16 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | -2.46 | 0.00 | N/A | 0 | ACTIVE |
| 17 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | -2.46 | 0.00 | N/A | 0 | ACTIVE |
| 18 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 0.00 | -0.04 | -2.50 | -0.06 | 0.0 | 2 | ACTIVE |
| 19 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,983.78 | -0.46 | -0.16 | -2.62 | -2.13 | 50.0 | 8 | ACTIVE |
| 20 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 0.00 | -0.17 | -2.63 | -0.17 | 0.0 | 12 | ACTIVE |
| 21 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold | SPY/대조군 (3) | 9,974.75 | -0.76 | -0.25 | -2.71 | -5.76 | 0.0 | 7 | ACTIVE |
| 22 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,973.27 | 0.00 | -0.27 | -2.73 | -0.78 | 27.3 | 22 | ACTIVE |
| 23 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,972.75 | -0.31 | -0.27 | -2.73 | -0.76 | N/A | 3 | ACTIVE |
| 24 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,968.27 | -0.48 | -0.32 | -2.78 | -2.06 | 32.0 | 51 | ACTIVE |
| 25 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,964.44 | -0.15 | -0.36 | -2.82 | -2.26 | N/A | 5 | ACTIVE |
| 26 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,955.07 | -0.64 | -0.45 | -2.91 | -0.92 | 56.2 | 32 | ACTIVE |
| 27 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,950.47 | +0.03 | -0.50 | -2.96 | -0.98 | 58.3 | 26 | ACTIVE |
| 28 | `llm_technical` | 5. Technical Analyst (Gemini) | Gemini LLM (4) | 9,915.51 | -0.51 | -0.84 | -3.30 | -1.82 | 0.0 | 2 | ACTIVE |
| 29 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,906.63 | -0.20 | -0.93 | -3.39 | -3.26 | 25.0 | 20 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 (2) | 9,836.02 | -0.59 | -1.64 | -4.10 | -3.53 | 0.0 | 11 | ACTIVE |
| 31 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY/대조군 (3) | 9,721.02 | -0.05 | -2.79 | -5.25 | -3.77 | 38.5 | 57 | ACTIVE |
| 32 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,699.21 | -1.29 | -3.01 | -5.47 | -4.83 | 40.0 | 65 | ACTIVE |
| 33 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,694.22 | -0.41 | -3.06 | -5.52 | -3.42 | 25.0 | 34 | ACTIVE |
| 34 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,685.32 | -2.38 | -3.15 | -5.61 | -3.44 | 30.0 | 23 | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,664.40 | -1.27 | -3.36 | -5.82 | -3.70 | 0.0 | 12 | ACTIVE |
| 36 | `llm_catalyst` | 7. Macro & Sector Strategist (Gemini) | Gemini LLM (4) | 9,541.78 | -2.67 | -4.58 | -7.04 | -6.90 | 0.0 | 13 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 최우수 에이전트 | 최하위 에이전트 | 총 체결 수 | 평균 거래 비용(마찰) |
|:---|---:|---:|---:|---:|:---|:---|---:|---:|
| **코딩 기반** | 27 | -0.35 | -0.23 | -0.04 | 26. Cross-Sectional (+3.73%) | 27. 70D High Anchoring (-3.36%) | 420 | $21.70 |
| **Gemini Flash LLM** | 4 | -1.08 | -1.27 | -0.42 | 6. News & Catalyst (+0.34%) | 7. Macro & Sector (-4.58%) | 36 | $10.25 |
| **공시 스타일 학습** | 2 | -1.28 | -0.71 | -0.71 | 12. Congress Style (+0.21%) | 11. Berkshire Style (-1.64%) | 24 | $18.86 |
| **SPY / 랜덤 / 대조군** | 3 | -0.59 | -0.19 | -0.25 | 9. Buy-and-Hold SPY (+2.46%) | 10. Random Trader (-2.79%) | 65 | $33.16 |

- **전략군 인사이트**: 위험 회피(Risk-Off) 장세에서 숏 리버설(`xs_short_reversal`) 및 밸류-모멘텀 콤보 등 횡단면 팩터 전략군이 방어력과 초과 수익을 동시에 증명했습니다. 반면, LLM 및 공시 기반 전략군은 하락장에서 적극적인 포지션 구축 중 손절(Stop-Loss)이 다수 발생하여 부진한 성과를 기록했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 필터 및 상태 점검**:
  - `regime_score`: `0`
  - `regime_flags`: `C1: false`, `C2: false`, `C3: false`, `C4: false`
  - `slots`: `0` / `heat_dollars`: `$0.0` (Cap: `$350.0`, 3.5%)
  - `closed_trades_count`: `0` / `average_r`: `N/A`
- **행동 코드 분석**:
  - 당일 13개 사이클 전부에 걸쳐 `SKIP_REGIME_OFF` 코드가 기록되었으며, 이는 시장 하락 및 리스크-오프 레짐 조건에 따라 잔차 모멘텀 롱 진입 조건을 충족하지 못해 전량 현금 관망을 유지했음을 의미합니다.
- **노출도 추이**:
  - `spy_up_avg_exposure_pct`: `0.0%`
  - `spy_down_avg_exposure_pct`: `0.0%`
  - `exposure_sample_days`: `8일` (대회 개시 이후 보수적 필터 작동 지속)

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 및 청산 복기
- **코딩 추세 추종 (`coded_trend`)**: `LMT` 매수 후 추세 이탈로 손실 청산(`-20.77`), `GLD` 손절(`-16.82`), `XLC` 신규 매수 및 `XLRE` 익절(+15.41) 등 활발한 리밸런싱을 수행했습니다.
- **평균 회귀 전략 (`coded_mean_rev`)**: `QQQ`, `AVGO`, `XLI` 등에서 장 초반 급락으로 인한 스탑로스(Stop-Loss)가 대거 발동(`-38.24`, `-74.03`, `-38.07`)되었으나, 이후 `HD`, `HON`, `NKE`, `CAT` 등 초과 낙폭 종목에 대해 분할 저가 매수를 집행했습니다.
- **LLM 뉴스 캐탈리스트 (`llm_catalyst`)**: 웨드부시(Wedbush)의 목표가 상향 리포트가 발표된 `PANW`를 매수했으나, 장중 전반적인 지수 하락 압력으로 스탑로스가 발동하며 손실을 기록했습니다.

### 6.2 리스크 거부 (Rejections) 감사
- **에이전트**: `ctrl_random` (10. Random Trader)
- **거부 사유 및 타임스탬프**:
  - `2026-12-07T16:04:20Z` — `ADBE` 매수 거부 (`Max open positions (5) reached`)
  - `2026-12-07T18:04:28Z` — `CAT` 매수 거부 (`Max open positions (5) reached`)
  - `2026-12-07T18:30:38Z` — `HON` 매수 거부 (`Max open positions (5) reached`)
  - `2026-12-07T19:32:22Z` — `PANW` 매수 거부 (`Max open positions (5) reached`)
  - `2026-12-07T20:03:10Z` — `SMH` 매수 거부 (`Max open positions (5) reached`)
- **감사 의견**: 시스템 포지션 한도(Max 5개) 초과에 따른 정상적인 리스크 통제 거부로 확인됩니다.

### 6.3 거래 마찰(Friction) 상위 에이전트
1. `coded_mean_rev` (2. Mean Reversion): 총 마찰비용 `$98.77` (초기 자금 대비 `0.99%`, 총 65회 체결)
2. `ctrl_random` (10. Random Trader): 총 마찰비용 `$83.51` (초기 자금 대비 `0.84%`, 총 57회 체결)
3. `coded_sector` (4. Sector ETF Rotation): 총 마찰비용 `$71.91` (초기 자금 대비 `0.72%`, 총 51회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 리스크 모니터링
- **변동성 및 지지선 테스트**: SPY(719.71)가 50일 이내 주요 지지선 및 720선 부근에서 방어력을 보일지, 혹은 추가적인 하방 이탈로 이어질지 관찰합니다.
- **과매도 종목 반발 매수세**: `TSLA`, `NVDA`, `ORCL` 등 기술주 중심의 과매도 구간(RSI < 30)에서 단기 반전(Mean Reversion) 시그널이 유효하게 작동하는지 점검합니다.

### 7.2 에이전트별 관전 포인트
- **서킷 브레이커 근접 에이전트 추적**:
  - `llm_macro` (7번, 누적 `-4.58%`, DD `-6.79%`, 버퍼 `3.21 pp`)
  - `eod_loser_overnight` (17번, 누적 `-3.15%`, DD `-3.26%`, 버퍼 `6.74 pp`)
  - 두 에이전트의 추가 손실 발생 시 마이너스 3% 일일 손실 한도 및 10% 누적 손실 한도 근접 여부를 실시간 모니터링합니다.
- **14번 `claude_rmp` 레짐 전환 여부**: 시장 반등 시그널 출현에 따른 레짐 필터 해제 및 잔차 모멘텀 롱 포지션 재개 여부를 주시합니다.
