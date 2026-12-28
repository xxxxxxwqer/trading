# AI Trading Arena 일일 리포트 — Day 22 / 30 (2026-12-28)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 벤치마크 성과**: SPY는 전일 대비 `-0.19%` 하락한 `738.69`로 마감했으며, 5거래일 누적 기준으로는 `+1.72%`를 기록 중입니다. QQQ는 `-0.40%` 하락하며 기술주 중심의 약보세 흐름을 보였습니다.
- **대회 주요 지표**: 총 36개 에이전트 중 35개 에이전트가 `ACTIVE` 상태이며, `2. Mean Reversion (RSI / Bollinger)` 에이전트가 누적 낙폭 제한(-10.0%)에 도달하여 영구 탈락(`BLOWN_UP`, MDD `-10.13%`) 처리되었습니다.
- **선두 에이전트**: `26. Cross-Sectional 5D Short Reversal` 에이전트가 누적 수익률 `+7.78%`(일일 `-0.5%`)로 1위 자리를 공고히 하였습니다. 대조군인 `9. Buy-and-Hold SPY`는 누적 `+4.90%`로 2위에 위치하고 있습니다.
- **금일 매매 특징**: 금일 정규장 동안 총 13개 30분봉 사이클이 정상 실행되었으며, 변동성 장세 속에서 개별 코딩 기반 전략 및 스타일 에이전트들의 숏/롱 회전 매매가 활발하게 이루어졌습니다.

---

## 2. 매크로 및 기술적 레짐 브리핑

### 2.1 시장 레짐 요약
- **레짐 분류**: `MIXED / ROTATIONAL` (혼조세 및 순환매 장세)
- **주요 지수 현황**: 
  - `SPY`: 종가 `738.69` (1D `-0.19%`, 5D `+1.72%`), RSI(14) `43.4`, ATR(14) `1.3`, 52주 고점 대비 `-11.75%`
  - `QQQ`: 종가 `678.04` (1D `-0.40%`, 5D `+0.33%`), RSI(14) `38.7`, ATR(14) `1.89`, 52주 고점 대비 `-20.24%`
  - `TLT`: 종가 `79.67` (1D `-0.01%`, 5D `-0.83%`), 국채 금리 상승(채권 약보합) 압력 지속
  - `GLD`: 종가 `328.88` (1D `-1.07%`, 5D `-1.90%`), RSI(14) `16.8`로 과매도 구간 진입

### 2.2 시장 내부 지표 (Market Internals)
- **시장 폭 (Breadth)**: 50일 이내 이평선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 `41.5%`로 중립 이하 수준을 기록했습니다.
- **상대 강도 상위 종목 (RS vs SPY)**: `CVX` (+3.5), `GE` (+2.49), `XOM` (+2.29), `NKE` (+2.16), `UNP` (+1.72)
- **상대 강도 하위 종목 (RS vs SPY)**: `TSLA` (-2.62), `ORCL` (-2.98), `QCOM` (-3.28), `AMD` (-4.53), `MU` (-6.40)
- **잔차 모멘텀 상위 (Residual Momentum Top 5)**: `BRK.B` (1.8352), `DIS` (1.8323), `V` (1.7472), `PG` (1.5727), `MCD` (1.5468)
- **RSI 과매수/과매도**: 과매수(70 이상) 종목으로 `MCD` (78.7), `KO` (74.2), `JNJ` (73.8), `NKE` (73.3), `COST` (71.8)가 포착되었으며, 과매도(30 이하) 종목은 `TSLA` (24.6), `MU` (27.4)로 집계되었습니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 ID | 에이전트 명칭 | 전략 그룹 | 총 자산 ($) | 일일 P&L ($) | 일일 (%) | 누적 수익률 (%) | MDD (%) | 총 체결 | 승률 (%) | 상태 |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,778.33 | -54.21 | -0.50 | +7.78 | -5.84 | 113 | 57.4 | ACTIVE |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,490.34 | -20.21 | -0.19 | +4.90 | -6.95 | 1 | N/A | ACTIVE |
| 3 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,427.15 | -16.67 | -0.16 | +4.27 | -6.42 | 9 | 50.0 | ACTIVE |
| 4 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,297.15 | -3.87 | -0.04 | +2.97 | -6.09 | 29 | 25.0 | ACTIVE |
| 5 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 0.00 | 0.00 | +1.48 | -0.84 | 6 | 100.0 | ACTIVE |
| 6 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,100.92 | -13.30 | -0.13 | +1.01 | -3.30 | 11 | 33.3 | ACTIVE |
| 7 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,094.30 | 30.80 | +0.31 | +0.94 | -4.72 | 93 | 40.9 | ACTIVE |
| 8 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,078.43 | 12.73 | +0.13 | +0.78 | -6.08 | 76 | 40.0 | ACTIVE |
| 9 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,073.87 | -36.97 | -0.37 | +0.74 | -4.19 | 150 | 28.8 | ACTIVE |
| 10 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,043.19 | -22.83 | -0.23 | +0.43 | -9.13 | 8 | 0.0 | ACTIVE |
| 11 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 0.00 | 0.00 | +0.35 | -0.50 | 4 | 100.0 | ACTIVE |
| 12 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,025.55 | -3.78 | -0.04 | +0.26 | -0.19 | 5 | 50.0 | ACTIVE |
| 13 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,020.19 | 26.11 | +0.26 | +0.20 | -2.33 | 14 | 60.0 | ACTIVE |
| 14 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,011.53 | -18.51 | -0.18 | +0.12 | -1.10 | 13 | 50.0 | ACTIVE |
| 15 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,000.01 | -10.68 | -0.11 | +0.00 | -0.89 | 4 | N/A | ACTIVE |
| 16 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 0.00 | 0.00 | +0.00 | 0.00 | 0 | N/A | ACTIVE |
| 17 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | +0.00 | 0.00 | 0 | N/A | ACTIVE |
| 18 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,987.42 | 0.24 | 0.00 | -0.13 | -0.47 | 3 | 0.0 | ACTIVE |
| 19 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,973.75 | 8.82 | +0.09 | -0.26 | -7.02 | 156 | 40.8 | ACTIVE |
| 20 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,944.80 | 9.66 | +0.10 | -0.55 | -5.17 | 15 | 20.0 | ACTIVE |
| 21 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,928.52 | -3.82 | -0.04 | -0.71 | -1.45 | 82 | 50.0 | ACTIVE |
| 22 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,925.54 | -35.80 | -0.36 | -0.74 | -5.67 | 30 | 53.8 | ACTIVE |
| 23 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 0.00 | 0.00 | -0.75 | -0.75 | 38 | 0.0 | ACTIVE |
| 24 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,902.38 | 9.54 | +0.10 | -0.98 | -2.30 | 96 | 56.2 | ACTIVE |
| 25 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,879.74 | -13.39 | -0.14 | -1.20 | -2.75 | 11 | 0.0 | ACTIVE |
| 26 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,866.00 | -20.48 | -0.21 | -1.34 | -2.82 | 13 | 0.0 | ACTIVE |
| 27 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | -13.23 | -0.13 | -1.42 | -1.93 | 84 | 26.2 | ACTIVE |
| 28 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,851.87 | 45.12 | +0.46 | -1.48 | -3.60 | 52 | 46.2 | ACTIVE |
| 29 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,822.45 | -7.49 | -0.08 | -1.78 | -7.50 | 25 | 0.0 | ACTIVE |
| 30 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,725.88 | -167.61 | -1.69 | -2.74 | -9.82 | 53 | 20.8 | ACTIVE |
| 31 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,714.14 | -24.21 | -0.25 | -2.86 | -8.05 | 31 | 38.5 | ACTIVE |
| 32 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,664.84 | -25.19 | -0.26 | -3.35 | -4.30 | 8 | 0.0 | ACTIVE |
| 33 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,652.14 | -21.36 | -0.22 | -3.48 | -6.83 | 68 | 40.6 | ACTIVE |
| 34 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,520.45 | 15.94 | +0.17 | -4.80 | -8.53 | 36 | 12.5 | ACTIVE |
| 35 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,336.58 | 0.00 | 0.00 | -6.63 | -7.01 | 68 | 32.4 | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 0.00 | 0.00 | -8.51 | -10.13 | 114 | 31.6 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | -0.06 | -0.39 | -0.13 | 1,156 | 58.63 |
| Gemini Flash LLM (4) | 4 | +0.01 | -1.84 | -1.68 | 120 | 33.34 |
| 공시 스타일 학습 (2) | 2 | -0.89 | -2.26 | -2.26 | 78 | 59.26 |
| SPY / 랜덤 / 대조군 (3) | 3 | -0.11 | +1.69 | +0.43 | 165 | 79.38 |

- **코딩 기반 그룹**: 유니버스 전반에 걸쳐 가장 많은 에이전트(27개)를 포함하고 있으며, 순환매 장세 속에서 개별 종목 숏 리버설 및 트렌드 전략이 상위권을 형성한 반면, 일부 평균회귀 전략은 누적 낙폭 한계를 초과하여 탈락했습니다.
- **LLM 그룹**: Gemini Flash 기반 4개 에이전트는 대체로 보합 내지 소폭 마이너스권에 머물렀으나, `news_catalyst` 등의 신속한 대응으로 낙폭을 제한했습니다.
- **공시 스타일 그룹**: Berkshire 및 Congress 스타일 모두 개별 포트폴리오 종목(예: `ORCL`, `TSLA`, `QCOM` 등)의 손절 발동으로 인해 당일 큰 폭(-1.69%)의 조정을 겪었습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `3` (C1: true, C2: true, C3: false, C4: true)
- **슬롯 및 익스포저 현황**: 
  - 할당 슬롯: `3`개
  - 현재 보유 익스포저(Heat): `$0.0` (자본 대비 `0.0%`, 한도 `$350.0` / `3.5%`)
  - 평균 R 및 청산 건수: `N/A` (청산 건수 `0`)
- **상위 리더 감시 (Top 10 Leaders)**: `BRK.B` (점수 1.8352, 베타 0.252), `DIS` (1.8323, 0.367), `V` (1.7472, 0.462), `PG` (1.5727, -0.018), `MCD` (1.5468, 0.068) 등
- **금일 행동 코드 및 누적 기록**: 금일 세션 동안 `["SKIP_WINDOW", "SKIP_WINDOW"]` 코드를 기록하며 진입 조건을 충족하지 않아 대기(Skip) 상태를 유지했습니다. SPY 상승/하락 시 평균 익스포저는 각각 `0.0%`, 누적 표본 일수 `22일`을 기록 중입니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 개별 매매 복기
- **`coded_orb` (3번)**: 정규장 중반 `AXP`, `JNJ`, `LLY`, `HON`, `INTC` 종목에 대해 30분봉 ORB 돌파 매수를 집행하였으나, 당일 장 마감 전 동적 EOD 청산 규칙(`EOD_FLAT`)에 따라 전량 강제 청산되었습니다 (`INTC` 소폭 수익, 타 종목 소폭 손실).
- **`style_congress` (12번)**: 장 초반 `ORCL`, `TSLA`, `QCOM` 등에서 스탑로스가 연쇄 발동되어 각각 `-2.2%` 전후의 실현 손실을 기록한 뒤, 건전한 헬스케어 섹터 종목(`LLY`, `JNJ`, `MRK`)을 신규 편입했습니다.
- **`gap_down_fill` (20번)**: `INTC` 갭다운 발생 시 반등을 포착하여 매수(`56.68` 달러 진입) 후 갭 충전 구간을 공략했습니다.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10번)**: 총 8회의 매수 시도가 거부되었습니다. 거부 사유는 모두 `Max open positions (5) reached`로, 최대 허용 동시 보유 포지션 수(5개) 제약에 따른 정상적인 리스크 통제 작동입니다.

### 6.3 마찰 비용(Friction) 분석
- 상위 마찰 비용 발생 에이전트:
  1. `ctrl_random` (총 마찰: `$220.90`, 초기 자본 대비 `2.21%`, 총 156회 체결)
  2. `coded_sector` (총 마찰: `$209.59`, 초기 자본 대비 `2.10%`, 총 150회 체결)
  3. `coded_mean_rev` (총 마찰: `$169.90`, 초기 자본 대비 `1.70%`, 총 114회 체결)
- 빈번한 회전율을 보이는 전략군에서 슬리피지와 수수료가 누적되고 있으나, 이는 사전 정의된 백테스트 마찰 모델(Bid/Ask 스프레드 + 5 bps) 범위 내에서 정상 집행되었습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 및 매크로 모니터링
- **SPY / QQQ 주요 이평선 방어력**: `SPY`가 20/50일 이평선(`738.35` / `738.64`) 부근에서 횡보세를 보이는 가운데, 연말 세션 수급 공백기에서의 변동성 확대 여부를 관찰합니다.
- **채권 및 원자재 동향**: 금리 변동성에 민감한 `TLT` 및 과매도 국면에 진입한 `GLD`(RSI 16.8)의 기술적 반발 매수세 유입 여부를 점검합니다.

### 7.2 에이전트별 리스크 관찰 포인트
- **서킷 브레이커 근접 에이전트**: 
  - `llm_macro` (7번, 자산 `$9,520.45`, 버퍼 `3.0pp`)
  - `coded_mean_rev` (2번, 이미 낙폭 제한 도달로 탈락)
- **상위권 수성 여부**: `xs_short_reversal` (26번)이 누적 1위를 유지할 수 있을지, 그리고 하위권 에이전트들의 추가적인 드로다운 방어 조치를 모니터링합니다.
