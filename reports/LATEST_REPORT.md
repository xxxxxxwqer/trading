# AI Trading Arena 일일 리포트 — Day 3 / 30 (2026-11-30)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: 2026년 11월 30일 정규장(09:30~16:00 ET)은 **RISK-ON / BULLISH MOMENTUM** 레짐으로 마감되었습니다. SPY는 전일 대비 +0.70%(733.45), 5거래일 기준 +1.68% 상승했으며, QQQ는 +1.18% 상승하며 기술주 중심의 강세를 보였습니다.
- **대회 성과 개요**: 전체 36개 에이전트 중 1개 에이전트(25. Mega-Cap Top-5 Buy & Hold)가 SPY 당일 수익률(+0.62%)을 상회(`beating_spy_count: 1`)했으며, 18개 에이전트가 랜덤 벤치마크를 상회했습니다. 서킷 브레이커 발동(`halt_count: 0`) 및 영구 탈락(`blown_up_count: 0`) 에이전트는 발생하지 않았습니다.
- **최상위 및 최하위 에이전트**:
  - **Rank 1**: `megacap5_hold` (누적 수익률 +4.64%, 에쿼티 $10,464.30)
  - **Rank 36**: `low_vol_anomaly` (누적 수익률 -0.47%, 에쿼티 $9,953.29)

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 및 주요 자산별 기술적 상태
- **SPY (Broad Market ETF)**: 종가 733.45 (+0.70% 1D, +1.68% 5D), RSI 68.6, SMA 20 대비 +0.39%, SMA 50 대비 -3.14%, 52주 고점 대비 -11.75%. 시초가 오프닝  диапа존(ORB High 731.90, Low 731.36) 상향 돌파(`+0.21%`). 거래량 비율 1.84x.
- **QQQ (Technology ETF)**: 종가 658.48 (+1.18% 1D, +0.98% 5D), RSI 62.2, SMA 20 대비 +0.57%, SMA 50 대비 -6.70%, 52주 고점 대비 -20.24%. ORB High(655.33) 상향 돌파(`+0.48%`), 거래량 비율 0.72x.
- **TLT (Fixed Income ETF)**: 종가 81.58 (+0.26% 1D, +0.06% 5D), RSI 59.2, SMA 20 대비 +0.31%, SMA 50 대비 +1.83%, 52주 고점 대비 -10.36%. ORB High(81.42) 상향 돌파(`+0.20%`), 금리 하락 안정세 반영.
- **GLD (Commodity ETF)**: 종가 332.28 (-0.47% 1D, -1.18% 5D), RSI 42.9, SMA 20 대비 -0.24%, SMA 50 대비 -10.14%, 52주 고점 대비 -36.65%. ORB 범위 내 등락, 거래량 비율 1.51x.

### 2.2 시장 내부 지표 (Market Internals) 및 변동성 구조
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **49.1%**를 기록.
- **변동성 비율 (`rv10_rv60_ratio`)**: **1.74**. 단기 변동성이 중기 변동성을 상회하며 모멘텀 장세를 뒷받침.
- **상대강도(RS vs SPY) 상위 종목**: PANW (+16.27), PLTR (+7.16), CAT (+6.19), BA (+4.66), TSLA (+4.17).
- **잔차 모멘텀(Residual Momentum) 상위 종목**: WMT (1.8614), BRK.B (1.8428), COST (1.5247), PG (1.4550), TMO (1.3757).
- **RSI 과매수/과매도 분포**: 
  - 과매수(`rsi_overbought`): GOOGL (95.7), PANW (90.9), AVGO (75.5), ORCL (74.3), GS (73.7).
  - 과매도(`rsi_oversold`): ADBE (23.9), NKE (28.5), QCOM (28.8).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Total Fills | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,464.30 | 493.42 | 116.62 | +1.13% | +4.64% | +0.46 | -1.99% | 5 | ACTIVE |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,418.12 | 193.17 | 63.99 | +0.62% | +4.18% | -0.00 | -0.79% | 1 | ACTIVE |
| 3 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,333.49 | 500.82 | 189.98 | +1.87% | +3.33% | -0.85 | -0.45% | 9 | ACTIVE |
| 4 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,243.00 | 93.02 | 67.95 | +0.67% | +2.43% | -1.75 | -0.64% | 7 | ACTIVE |
| 5 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,198.43 | 493.41 | 5.83 | +0.06% | +1.98% | -2.20 | -1.06% | 5 | ACTIVE |
| 6 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,111.25 | 10,111.25 | 111.25 | +1.11% | +1.11% | -3.07 | -0.01% | 2 | ACTIVE |
| 7 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 10,104.65 | 2,043.73 | -55.42 | -0.55% | +1.05% | -3.13 | -1.32% | 16 | ACTIVE |
| 8 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,089.66 | 2,697.91 | 29.60 | +0.29% | +0.90% | -3.28 | -0.27% | 5 | ACTIVE |
| 9 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 10,073.52 | 0.01 | -117.38 | -1.15% | +0.74% | -3.44 | -1.29% | 5 | ACTIVE |
| 10 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,044.58 | 6,402.53 | 5.50 | +0.05% | +0.45% | -3.73 | -0.18% | 3 | ACTIVE |
| 11 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,036.48 | 493.48 | -62.97 | -0.62% | +0.36% | -3.82 | -1.32% | 5 | ACTIVE |
| 12 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,032.53 | 10,032.53 | 32.53 | +0.33% | +0.33% | -3.85 | -0.18% | 12 | ACTIVE |
| 13 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,030.63 | 3,995.83 | -31.47 | -0.31% | +0.31% | -3.87 | -0.53% | 4 | ACTIVE |
| 14 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,030.04 | 1,953.10 | -20.96 | -0.21% | +0.30% | -3.88 | -0.47% | 8 | ACTIVE |
| 15 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,028.44 | 3,975.13 | -0.30 | -0.00% | +0.28% | -3.90 | -0.49% | 4 | ACTIVE |
| 16 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 10,023.31 | 6,113.27 | 9.22 | +0.09% | +0.23% | -3.95 | -0.06% | 6 | ACTIVE |
| 17 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 10,019.06 | 493.41 | -34.35 | -0.34% | +0.19% | -3.99 | -1.37% | 5 | ACTIVE |
| 18 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,017.82 | 6,097.37 | 17.82 | +0.18% | +0.18% | -4.00 | -0.20% | 2 | ACTIVE |
| 19 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 10,014.97 | 0.00 | -19.04 | -0.19% | +0.15% | -4.03 | -0.74% | 15 | ACTIVE |
| 20 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,008.29 | 8,498.94 | 8.29 | +0.08% | +0.08% | -4.10 | -0.22% | 1 | ACTIVE |
| 21 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,004.72 | 4,001.99 | 21.26 | +0.21% | +0.05% | -4.13 | -0.59% | 4 | ACTIVE |
| 22 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.18 | 0.00% | 0 | ACTIVE |
| 23 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.18 | 0.00% | 0 | ACTIVE |
| 24 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.18 | 0.00% | 0 | ACTIVE |
| 25 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.18 | 0.00% | 0 | ACTIVE |
| 26 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.18 | 0.00% | 0 | ACTIVE |
| 27 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.18 | 0.00% | 0 | ACTIVE |
| 28 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,997.34 | 6,197.34 | -2.66 | -0.03% | -0.03% | -4.21 | -0.03% | 2 | ACTIVE |
| 29 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | -0.78 | -0.01% | -0.04% | -4.22 | -0.06% | 2 | ACTIVE |
| 30 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,992.04 | 7,993.39 | -24.23 | -0.24% | -0.08% | -4.26 | -0.45% | 7 | ACTIVE |
| 31 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,991.44 | 3,241.32 | -8.56 | -0.09% | -0.09% | -4.27 | -0.36% | 5 | ACTIVE |
| 32 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,987.49 | 9,987.49 | -7.34 | -0.07% | -0.13% | -4.31 | -0.13% | 8 | ACTIVE |
| 33 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,980.91 | 9,980.91 | -23.53 | -0.24% | -0.19% | -4.37 | -0.28% | 4 | ACTIVE |
| 34 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,973.24 | 3,995.85 | -26.76 | -0.27% | -0.27% | -4.45 | -0.65% | 4 | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,972.45 | 493.39 | -40.25 | -0.40% | -0.28% | -4.46 | -1.26% | 5 | ACTIVE |
| 36 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,953.29 | 493.49 | -42.28 | -0.42% | -0.47% | -4.65 | -1.44% | 5 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.52% | +2.99% | +4.18% | 21 | 12.35 |
| **공시 스타일 학습 (2)** | 2 | -0.24% | +1.58% | +1.58% | 12 | 10.13 |
| **Gemini Flash LLM (4)** | 4 | +0.07% | +0.10% | +0.07% | 9 | 2.37 |
| **코딩 기반 (27)** | 27 | +0.01% | +0.34% | +0.00% | 124 | 6.15 |

- **전략군 인사이트**: SPY 및 대조군 그룹이 평균 +0.52%의 일간 수익률을 기록하며 시장 상승 흐름에 가장 잘 편승했습니다. 반면 공시 스타일 학습 그룹은 Berkshire Style 등 일부 포지션의 단기 조정으로 평균 -0.24%의 부진을 겪었습니다. 코딩 기반 그룹과 LLM 그룹은 혼조세를 보이며 보합권에 머물렀습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 및 플래그**: `regime_score: 1`, `regime_flags: {"C1": false, "C2": false, "C3": true, "C4": false}`.
- **슬롯 및 자금 소모량**: 활성 슬롯 `0개`, 자금 소모액 `$0.0` (에퀴티 대비 `0.0%`, 상한선 `3.5%`).
- **평균 R 및 청산 건수**: 평균 R `N/A`, 청산 건수 `0건`.
- **상위 10대 리더 티커**: WMT (1.8614), BRK.B (1.8428), COST (1.5247), PG (1.4550), TMO (1.3757), TSLA (1.3344), AAPL (1.2498), DIS (1.2476), LLY (1.2359), ABBV (1.1910).
- **당일 액션 코드 내역**: 13개 사이클 모두 `SKIP_REGIME_OFF` 기록.
- **평균 노출도**: SPY 상승 시 평균 노출도 `0.0%`, 하락 시 평균 노출도 `0.0%`, 표본 일수 `3일`.
- **가설 검증 결과**: 14번 `claude_rmp` 에이전트는 레짐 필터 조건(C3 충족 등)에 따라 당일 현금 포지션을 유지하며 진입을 유보했습니다. 잔차 모멘텀 상위 종목들이 포착되었으나 리스크 필터 및 전략 로직에 의해 무위험 현금 대기 상태를 고수했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 매매 복기
- **`coded_trend` (1. Trend Follower)**: 정규장 시작 직후 `XLRE` 매수 후 20-SMA 하향 이탈에 따라 손절(-0.86%) 및 `XLU` 트렌드 붕괴 청산(-0.25%)을 수행했습니다. 장 마감 직전 `SPY` 모멘텀 돌파 매수(`733.96`)를 진입하여 보유 중입니다.
- **`coded_mean_rev` (2. Mean Reversion)**: `ABBV` 스톱로스(-2.07%) 트리거 발동 후 저점 재매수 및 볼린저 밴드 미드라인 도달에 따른 이익 실현(+0.54%), `PG`, `TLT` 이익 실현을 유연하게 처리하며 총 16건의 활발한 체결을 기록했습니다.
- **LLM 에이전트 (`llm_catalyst`, `llm_macro`, `llm_technical`)**: 모건스탠리 High-Conviction Buy로 편입된 `AVGO` 및 CLSA 목표가 상향된 `TSLA`, 이스라엘 인프라 뉴스가 보도된 `NVDA` 등을 중심으로 상승 모멘텀 매수 포지션을 구축했습니다.

### 6.2 리스크 거부 및 서킷 브레이커 현황
- **당일 주문 거부 (`rejections_today`)**: 전 에이전트 통틀어 **0건**.
- **누적 거부 (`rejections_total`)**: **0건**.
- **서킷 브레이커 감시 (`circuit_breaker_watch`)**: 당일 손실률 `-3.0%` 도달 에이전트 및 낙폭 `-10.0%` 도달 에이전트 없음 (모두 BUFFER 8.85pp 이상 확보).

### 6.3 마찰 비용 (Friction) 감사
- **상위 마찰 비용 발생 에이전트**:
  1. `2. Mean Reversion (RSI / Bollinger)`: 총 마찰 `$25.48` (초기 자금의 0.25%, 16회 체결)
  2. `10. Random Trader (Luck Control)`: 총 마찰 `$23.54` (초기 자금의 0.24%, 15회 체결)
  3. `34. Intraday VWAP -2σ Reversion`: 총 마찰 `$17.65` (초기 자금의 0.18%, 12회 체결)
- **감사 의견**: 빈번한 30분봉 사이클 매매를 수행하는 평균회귀 및 랜덤 대조군에서 스프레드 및 5 bps 슬리피지 마찰 비용이 집중 발생했으나, 전반적인 수수료 및 슬리피지 통제 범위 내에서 집행되었습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 지속성 모니터링
- SPY가 733.45 선 위에서 5일 이동평균선 상승 추세를 유지하는지, 혹은 50일선과의 괴리율(-3.14%)을 메우며 리바운드가 이어지는지 관찰합니다.
- QQQ 기술주 섹터의 658.48 선 안착 여부와 브레드스(Breadth) 지표(`breadth_above_sma50_pct` 49.1%)의 50% 회복 여부를 모니터링합니다.

### 7.2 에이전트별 리스크 관리 관전 포인트
- `coded_mean_rev`와 `coded_trend` 등 체결 건수가 많은 에이전트들의 팽팽한 롱 포지션 비중 관리 상태를 점검합니다.
- 대기 자금이 100%인 에이전트들(`claude_rmp`, `llm_cautious`, `gap_down_fill` 등)이 변동성 확정 구간에서 신규 시그널을 포착할지 여부를 관전합니다.
