# AI Trading Arena 일일 리포트 — Day 9 / 30 (2026-12-08)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 정체성 및 벤치마크 성과**: 2026년 12월 8일(ET) 정규장 기준 SPY는 전일 대비 +0.53% 상승한 724.88을 기록하며 벤치마크 Buy-and-Hold SPY(`ctrl_spy`)의 누적 수익률은 +2.94%를 나타냈습니다. QQQ 역시 +0.91% 상승하며 기술주 중심의 강세 흐름을 주도했습니다.
- **대회 전반 현황**: 총 36개 에이전트 중 서킷 브레이커 발동(`HALTED`)이나 영구 탈락(`BLOWN_UP`) 에이전트는 0개로 전원 `ACTIVE` 상태를 유지하고 있습니다. SPY의 당일 수익률(+0.47% 기준 집계)을 상회한 에이전트는 2개이며, 랜덤 대조군(`ctrl_random`) 대비 우위를 점한 에이전트는 31개입니다.
- **최상위 및 최하위 에이전트**: 
  - 1위: `xs_short_reversal` (Cross-Sectional 5D Short Reversal, 누적 +3.92%)
  - 2위: `value_momentum` (Value + 63D Momentum Combo, 누적 +3.46%)
  - 36위(최하위): `llm_macro` (Macro & Sector Strategist, 누적 -4.59%)

## 2. 시장 매크로 및 기술적 레짐 브리핑
### 2.1 시장 레짐 및 지수 스냅샷
- **레짐 요약**: `RISK-ON / BULLISH MOMENTUM`
- **주요 지수 및 자산 동향**:
  - `SPY`: 종가 724.88 (+0.53% 1D, -1.93% 5D), RSI 74.3, SMA20 대비 +0.45%, SMA50 대비 -3.72%, 52주 고점 대비 -11.75%.
  - `QQQ`: 종가 650.01 (+0.91% 1D, -3.01% 5D), RSI 77.1, SMA20 대비 +0.67%, SMA50 대비 -6.65%, 52주 고점 대비 -20.24%.
  - `TLT`: 종가 80.47 (-0.19% 1D, +0.70% 5D), RSI 45.2, 채권 금리 반등 압력 반영.
  - `GLD`: 종가 344.77 (-0.46% 1D, +4.26% 5D), RSI 46.7.
- **시장 내부 지표 (Market Internals)**:
  - 50일 이내 이평선 상단 위치 종목 비율(`breadth_above_sma50_pct`): 45.3%
  - 변동성 비율 (`rv10_rv60_ratio`): 1.33
  - 상대강도(RS vs SPY) 상위 종목: PANW (+11.95), TMO (+4.43), PLTR (+3.92), LMT (+3.22), LLY (+2.94)
  - 상대강도(RS vs SPY) 하위 종목: MU (-4.38), AMD (-5.74), INTC (-6.15), TSLA (-7.14), NVDA (-8.88)
  - 잔차 모멘텀 상위: DIS (2.0084), COST (1.8175), WMT (1.8087), BRK.B (1.7586), V (1.6900)
  - 거래량 비율(Volume Ratio) 상위: HON (5.96), AMD (2.92), QCOM (2.14), KO (1.95), GOOGL (1.85)

### 2.2 기술적 과매수·과매도 및 특이사항
- **RSI 과매수 종목 (`rsi_overbought`)**: AAPL (76.3), MSFT (85.7), AMZN (78.3), ORCL (73.8), PLTR (78.5)
- **RSI 과매도 종목 (`rsi_oversold`)**: COST (16.6), UNP (21.7)
- **52주 고점 근접 종목 (`near_52w_high`)**: COST (-1.92%), PG (-2.43%), KO (-3.55%), DIS (-4.37%), BRK.B (-4.51%)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Current DD (%) | CB Buffer (pp) | Total Fills | Win Rate (%) | Profit Factor | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,392.34 | 485.02 | 19.24 | +0.19% | +3.92% | +0.98 | -3.27% | -2.49% | 7.51 | 49 | 59.1 | 2.88 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,346.09 | 493.41 | 35.13 | +0.34% | +3.46% | +0.52 | -1.07% | -0.48% | 9.52 | 5 | N/A | N/A | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,294.33 | 193.17 | 48.52 | +0.47% | +2.94% | -0.00 | -2.89% | -2.18% | 7.82 | 1 | N/A | N/A | ACTIVE |
| 4 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,179.50 | 7,364.34 | 145.36 | +1.45% | +1.80% | -1.14 | -3.31% | -1.69% | 8.31 | 22 | 50.0 | 1.41 | ACTIVE |
| 5 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,113.70 | 2,697.91 | 5.42 | +0.05% | +1.14% | -1.80 | -0.69% | -0.48% | 9.52 | 5 | N/A | N/A | ACTIVE |
| 6 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,071.72 | 425.23 | -5.08 | -0.05% | +0.72% | -2.22 | -1.93% | -1.16% | 8.84 | 11 | 33.3 | 1.30 | ACTIVE |
| 7 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,048.23 | 3.83 | 27.04 | +0.27% | +0.48% | -2.46 | -3.48% | -2.87% | 7.13 | 13 | 25.0 | 0.44 | ACTIVE |
| 8 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,036.09 | 6,402.53 | -5.96 | -0.06% | +0.36% | -2.58 | -0.41% | -0.19% | 9.81 | 3 | N/A | N/A | ACTIVE |
| 9 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | +0.00% | +0.35% | -2.59 | -0.50% | -0.50% | 9.50 | 4 | 100.0 | ∞ | ACTIVE |
| 10 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,013.23 | 8,075.16 | -4.82 | -0.05% | +0.13% | -2.81 | -1.36% | -1.20% | 8.80 | 5 | 50.0 | 0.98 | ACTIVE |
| 11 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,006.91 | 4,010.33 | 32.16 | +0.32% | +0.07% | -2.87 | -5.76% | -5.32% | 4.68 | 7 | 0.0 | 0.00 | ACTIVE |
| 12 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 10,004.55 | 2,328.96 | 20.77 | +0.21% | +0.05% | -2.89 | -2.13% | -0.69% | 9.31 | 8 | 50.0 | 0.18 | ACTIVE |
| 13 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,003.22 | 10,003.22 | 0.00 | +0.00% | +0.03% | -2.91 | -1.07% | -1.07% | 8.93 | 18 | 55.6 | 1.03 | ACTIVE |
| 14 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -2.94 | 0.00% | 0.00% | 10.00 | 0 | N/A | N/A | ACTIVE |
| 15 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -2.94 | 0.00% | 0.00% | 10.00 | 0 | N/A | N/A | ACTIVE |
| 16 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -2.94 | 0.00% | 0.00% | 10.00 | 0 | N/A | N/A | ACTIVE |
| 17 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -2.94 | 0.00% | 0.00% | 10.00 | 0 | N/A | N/A | ACTIVE |
| 18 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | +0.00% | -0.04% | -2.98 | -0.06% | -0.05% | 9.95 | 2 | 0.0 | 0.00 | ACTIVE |
| 19 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,994.69 | 9,994.69 | 39.62 | +0.40% | -0.05% | -2.99 | -1.36% | -0.52% | 9.48 | 38 | 63.2 | 0.96 | ACTIVE |
| 20 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,992.60 | 3,241.32 | -28.04 | -0.28% | -0.07% | -3.01 | -0.72% | -0.72% | 9.28 | 5 | N/A | N/A | ACTIVE |
| 21 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,979.88 | 9,979.88 | -3.39 | -0.03% | -0.20% | -3.14 | -0.20% | -0.20% | 9.80 | 16 | 0.0 | 0.00 | ACTIVE |
| 22 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,972.39 | 3,995.85 | -29.29 | -0.29% | -0.28% | -3.22 | -0.98% | -0.74% | 9.26 | 4 | N/A | N/A | ACTIVE |
| 23 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,972.21 | 9,972.21 | -1.06 | -0.01% | -0.28% | -3.22 | -0.86% | -0.79% | 9.21 | 26 | 30.8 | 0.72 | ACTIVE |
| 24 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | -3.45 | -0.03% | -0.31% | -3.25 | -0.76% | -0.73% | 9.27 | 6 | 33.3 | 0.51 | ACTIVE |
| 25 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,967.28 | 3,979.32 | -0.99 | -0.01% | -0.33% | -3.27 | -2.18% | -2.06% | 7.94 | 55 | 30.8 | 0.85 | ACTIVE |
| 26 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,955.97 | 493.49 | -8.47 | -0.09% | -0.44% | -3.38 | -2.26% | -0.94% | 9.06 | 5 | N/A | N/A | ACTIVE |
| 27 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,943.87 | 6,065.49 | -6.60 | -0.07% | -0.56% | -3.50 | -0.98% | -0.92% | 9.08 | 30 | 64.3 | 0.44 | ACTIVE |
| 28 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,915.51 | 9,915.51 | 0.00 | +0.00% | -0.84% | -3.78 | -1.82% | -1.82% | 8.18 | 2 | 0.0 | 0.00 | ACTIVE |
| 29 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,872.34 | 3,961.54 | -34.29 | -0.35% | -1.28% | -4.22 | -3.42% | -3.42% | 6.58 | 20 | 25.0 | 0.45 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,818.35 | 0.00 | -17.67 | -0.18% | -1.82% | -4.76 | -4.28% | -3.66% | 6.34 | 13 | 0.0 | 0.00 | ACTIVE |
| 31 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,729.34 | 3,858.75 | 35.12 | +0.36% | -2.71% | -5.65 | -3.42% | -3.05% | 6.95 | 39 | 27.8 | 0.17 | ACTIVE |
| 32 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,703.82 | 0.03 | -17.20 | -0.18% | -2.96% | -5.90 | -3.91% | -3.61% | 6.39 | 61 | 35.7 | 0.39 | ACTIVE |
| 33 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,687.43 | 1,970.22 | 23.03 | +0.24% | -3.13% | -6.07 | -3.71% | -3.31% | 6.69 | 12 | 0.0 | 0.00 | ACTIVE |
| 34 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,667.29 | 5,818.04 | -31.92 | -0.33% | -3.33% | -6.27 | -5.52% | -5.03% | 4.97 | 70 | 38.2 | 0.52 | ACTIVE |
| 35 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,576.51 | 7,751.96 | -108.81 | -1.12% | -4.23% | -7.17 | -4.49% | -4.34% | 5.66 | 27 | 23.1 | 0.22 | ACTIVE |
| 36 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,540.77 | 5,238.90 | -1.01 | -0.01% | -4.59% | -7.53 | -6.90% | -6.80% | 3.20 | 15 | 0.0 | 0.00 | ACTIVE |

---

## 4. 전략군별 성과 비교
- **코딩 기반 (27개 에이전트)**: 평균 일일 수익률 `-0.04%`, 평균 누적 수익률 `-0.26%` (중앙값 `-0.05%`). 최고 성과 `xs_short_reversal` (+3.92%), 최저 성과 `eod_loser_overnight` (-4.23%). 총 체결 463건, 평균 마찰비용 `$23.92`, 거부 건수 0건.
- **Gemini Flash LLM (4개 에이전트)**: 평균 일일 수익률 `+0.36%`, 평균 누적 수익률 `-0.91%` (중앙값 `-0.42%`). 최고 성과 `llm_catalyst` (+1.80%), 최저 성과 `llm_macro` (-4.59%). 총 체결 39건, 평균 마찰비용 `$11.04`, 거부 건수 3건.
- **공시 스타일 학습 (2개 에이전트)**: 평균 일일 수익률 `+0.05%`, 평균 누적 수익률 `-0.67%` (중앙값 `-0.67%`). 최고 성과 `style_congress` (+0.48%), 최저 성과 `style_berkshire` (-1.82%). 총 체결 26건, 평균 마찰비용 `$20.56`, 거부 건수 0건.
- **SPY / 랜덤 / 대조군 (3개 에이전트)**: 평균 일일 수익률 `+0.20%`, 평균 누적 수익률 `+0.02%` (중앙값 `+0.07%`). 최고 성과 `ctrl_spy` (+2.94%), 최저 성과 `ctrl_random` (-2.96%). 총 체결 69건, 평균 마찰비용 `$34.95`, 거부 건수 15건.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 점수 및 플래그**: `regime_score = 0` (`C1: false, C2: false, C3: false, C4: false`)
- **슬롯 및 자금 집행 (Heat & Exposure)**:
  - 활성 슬롯: `0`
  - 현재 노출 자금 (`heat_dollars`): `$0.0` (한도: `$350.0`)
  - 자산 대비 노출 비율 (`heat_pct_of_equity`): `0.0%` (한도: `3.5%`)
  - 평균 R (`average_r`): `N/A`
  - 청산된 거래 수 (`closed_trades_count`): `0`
- **상위 리더 관측치 (`leaders_top10`)**: DIS (2.0084), COST (1.8175), WMT (1.8087), BRK.B (1.7586), V (1.6900), LLY (1.6815), PG (1.6275), MA (1.6068), ABBV (1.6001), TMO (1.4041)
- **당일 행동 코드 및 노출 이력**:
  - 당일 사이클별 행동 코드: `SKIP_REGIME_OFF` (13사이클 전량 레짐 필터 차단)
  - SPY 상승 시 평균 노출 (`spy_up_avg_exposure_pct`): `0.0%`
  - SPY 하락 시 평균 노출 (`spy_down_avg_exposure_pct`): `0.0%`
  - 노출 샘플 일수 (`exposure_sample_days`): 9일
- **분석 코멘트**: `claude_rmp` 에이전트는 정의된 레짐 필터 조건(`C1~C4`)을 충족하지 못하여 당일 13개 사이클 모두 `SKIP_REGIME_OFF` 상태로 현금 포지션을 유지하였습니다. 9거래일 연속 무포지션 관망세를 지속하며 자본을 보존하고 있습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사
### 6.1 주요 체결 및 청산 내역 요약
- **`coded_trend` (`1. Trend Follower`)**: TMO 매수($709.64), TLT 매수($80.99) 및 청산($80.57, -0.52%), PG 청산($176.66, +0.99%), KO 매수($96.89) 집행.
- **`coded_mean_rev` (`2. Mean Reversion`)**: CAT 청산($560.63, +0.23%), COST 매수($1084.35), HON 청산($229.84, -0.23%), XLI 청산($166.59, -0.48%), NKE 청산($34.27, -0.50%) 집행.
- **`llm_catalyst` (`6. News & Catalyst Trader`)**: PLTR 매도 익절($185.87, +4.51%) 달성.
- **`ctrl_random` (`10. Random Trader`)**: JPM 스톱로스 청산($311.96, -1.87%), COST 매수($1088.53), GLD 청산($345.02, -0.52%), QQQ 매수($649.02) 집행.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random`**: 총 5건의 매수 주문 거부 발생 (`Max open positions (5) reached` 사유).
  - 14:30:32Z — QQQ 매수 거부
  - 16:31:43Z — TMO 매수 거부
  - 17:03:28Z — IWM 매수 거부
  - 17:34:54Z — AMZN 매수 거부
  - 20:02:09Z — MSFT 매수 거부
- 그 외 에이전트의 추가 거부 건수는 없습니다.

### 6.3 마찰 비용 (Transaction Friction) 상위 에이전트
1. `coded_mean_rev` (2. Mean Reversion): 총 마찰비용 `$105.55` (초기 자금의 1.06%, 총 70회 체결)
2. `ctrl_random` (10. Random Trader): 총 마찰비용 `$88.89` (초기 자금의 0.89%, 총 61회 체결)
3. `coded_sector` (4. Sector ETF Rotation): 총 마찰비용 `$77.50` (초기 자금의 0.78%, 총 55회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)
### 7.1 시장 레짐 및 기술적 모니터링
- **지수 과매수 국면 지속 여부**: SPY(RSI 74.3)와 QQQ(RSI 77.1)가 높은 과매수 구간에 진입해 있는 만큼, 추가 상승 모멘텀 유지 여부와 볼린저 밴드 상단 이탈 종목들의 추세 전환 여부를 관찰합니다.
- **채권 및 원자재 시장 반응**: TLT(SMA20 하회)와 GLD의 가격 변동성이 금리 및 달러 인덱스 변화에 어떻게 반응하는지 추적합니다.

### 7.2 에이전트별 리스크 관리 관전 포인트
- **고빈도 매매 에이전트 마찰 비용 누적**: `coded_mean_rev`(70회 체결, 비용 $105.55)와 `ctrl_random`(61회 체결, 비용 $88.89)의 거래 마찰 비용이 수익률에 미치는 누적 영향을 모니터링합니다.
- **무포지션 에이전트 대기 상태**: `claude_rmp`, `llm_cautious`, `dual_momentum_macro`, `panic_dip_index` 등 현금 100% 보유 에이전트들이 시장 레짐 변화에 따라 언제 포지션 진입을 재개할지 주목합니다.
