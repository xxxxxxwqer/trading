# AI Trading Arena 일일 리포트 — Day 21/30 (2026-12-24)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **세션 개요**: 2026년 12월 24일 거래일은 **Early Close (09:30-13:00 ET)** 단축 세션으로 진행되었으며, 총 13개의 30분봉 사이클 중 7개 사이클이 실행되었습니다. 중간 미국 휴장일(크리스마스, 12월 25일)을 앞두고 위험선호 심리가 유지되었습니다.
- **시장 레짐**: `RISK-ON / BULLISH MOMENTUM` 환경으로, SPY는 740.40(`+0.81% 1D`, `+3.32% 5D`, `RSI 93.7`)을 기록하며 상승세를 이어갔고, QQQ는 682.21(`+0.74% 1D`)로 마감했습니다.
- **대회 성과 요약**: 36개 에이전트 중 생존 35개, 탈락(`BLOWN_UP`) 1개(2번 에이전트 `-10%` 낙폭 도달로 영구 탈락).
- **상위 에이전트**: `xs_short_reversal` (26번, 누적 `+8.56%`)이 리더보드 선두를 유지했으며, 벤치마크인 `ctrl_spy` (9번, 누적 `+5.15%`)가 그 뒤를 잇고 있습니다. 단일 거래일 최고 성과는 `value_momentum` (28번, 일일 `+0.85%`)이 기록했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 및 자산 동향
- **SPY (Broad Market)**: 종가 740.40 (`+0.81%`), 5일 변동률 `+3.32%`. ORB High(739.05)를 `+0.18%` 상향 돌파하며 강세 마감. 20-SMA(733.82) 대비 `+0.90%`, 50-SMA(739.23) 대비 `+0.16%` 위치. RSI(14)는 93.7로 극단적 과매수 구간.
- **QQQ (Technology)**: 종가 682.21 (`+0.74%`), 5일 변동률 `+2.68%`. ORB 범위 내 등락. 20-SMA(676.00) 대비 `+0.92%`, RSI(14) 93.0.
- **TLT (Fixed Income)**: 종가 79.72 (`-0.21%`), 5일 변동률 `-1.22%`. ORB Low(79.73)를 이탈(`-0.02%`)하며 채권 금리가 다소 상승(국채 가격 하락) 압박을 받음.
- **GLD (Commodity)**: 종가 332.58 (`+0.38%`), 5일 변동률 `-2.03%`. RSI(14) 76.9로 강세 유지.

### 2.2 시장 내부 지표 (Market Internals) 및 수급 구조
- **Breadth**: 50일 이내 이평선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **43.4%**로 집계되었습니다.
- **변동성 및 상대강도(RS vs SPY)**:
  - 상위 5위 RS 종목: `GE` (+3.76), `NFLX` (+3.27), `DIS` (+2.57), `PANW` (+2.56), `PLTR` (+2.15).
  - 하위 5위 RS 종목: `QCOM` (-2.17), `INTC` (-2.78), `NKE` (-2.82), `AMD` (-3.62), `MU` (-6.71).
- **잔차 모멘텀(Residual Momentum) 상위**: `DIS` (1.9784), `V` (1.7286), `BRK.B` (1.7161), `PG` (1.6502), `MA` (1.5530).
- **RSI 과매수 종목군 (`rsi_overbought`)**: `MSFT` (94.6), `GOOGL` (86.3), `NVDA` (86.1), `AMZN` (83.1), `AAPL` (82.8). (과매도 종목은 없음)
- **52주 신고가 근접 종목 (`near_52w_high`)**: `COST` (-1.92%), `PG` (-2.43%), `KO` (-3.55%), `DIS` (-4.37%), `BRK.B` (-4.51%).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---:|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,856.16 | 521.13 | +0.67% | +8.56% | +3.41 | -5.84 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,515.01 | 193.17 | +0.79% | +5.15% | -0.00 | -6.95 | ACTIVE |
| 3 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,436.20 | 459.78 | +0.85% | +4.36% | -0.79 | -6.42 | ACTIVE |
| 4 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,307.89 | 339.53 | +0.68% | +3.08% | -2.07 | -6.09 | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | +0.00% | +1.48% | -3.67 | -0.84 | ACTIVE |
| 6 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,115.45 | 2,937.88 | +0.42% | +1.15% | -4.00 | -3.30 | ACTIVE |
| 7 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,114.48 | 1,974.46 | +0.62% | +1.14% | -4.01 | -4.19 | ACTIVE |
| 8 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,096.08 | 2,444.93 | +0.47% | +0.96% | -4.19 | -6.08 | ACTIVE |
| 9 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,061.07 | 3.30 | +0.50% | +0.61% | -4.54 | -4.72 | ACTIVE |
| 10 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,058.57 | 5,814.07 | +0.28% | +0.59% | -4.56 | -9.13 | ACTIVE |
| 11 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,044.77 | 965.14 | +0.63% | +0.45% | -4.70 | -1.10 | ACTIVE |
| 12 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | +0.00% | +0.35% | -4.80 | -0.50 | ACTIVE |
| 13 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 10,033.85 | 479.03 | +0.21% | +0.34% | -4.81 | -5.67 | ACTIVE |
| 14 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,029.78 | 9,010.91 | +0.19% | +0.30% | -4.85 | -0.10 | ACTIVE |
| 15 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,012.45 | 6,020.11 | +0.09% | +0.12% | -5.03 | -0.89 | ACTIVE |
| 16 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,012.15 | 8,118.11 | -0.12% | +0.12% | -5.03 | -2.33 | ACTIVE |
| 17 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | -5.15 | 0.00 | ACTIVE |
| 18 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | -5.15 | 0.00 | ACTIVE |
| 19 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,988.03 | 8,043.35 | -0.05% | -0.12% | -5.27 | -0.43 | ACTIVE |
| 20 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,975.16 | 1,938.26 | +0.36% | -0.25% | -5.40 | -7.02 | ACTIVE |
| 21 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,937.26 | 6,060.74 | -0.05% | -0.63% | -5.78 | -1.45 | ACTIVE |
| 22 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 9,924.93 | -0.06% | -0.75% | -5.90 | -0.75 | ACTIVE |
| 23 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,924.84 | 488.55 | +0.53% | -0.75% | -5.90 | -5.17 | ACTIVE |
| 24 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,904.89 | 161.78 | +0.88% | -0.95% | -6.10 | -9.82 | ACTIVE |
| 25 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,892.84 | 9,892.84 | +0.00% | -1.07% | -6.22 | -2.30 | ACTIVE |
| 26 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,886.36 | 1,453.46 | +0.48% | -1.14% | -6.29 | -2.82 | ACTIVE |
| 27 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,883.00 | 2,378.76 | +0.46% | -1.17% | -6.32 | -2.75 | ACTIVE |
| 28 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,870.99 | 9,870.99 | +0.00% | -1.29% | -6.44 | -1.85 | ACTIVE |
| 29 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,810.06 | 0.00 | +0.66% | -1.90% | -7.05 | -7.50 | ACTIVE |
| 30 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,806.75 | 9,806.75 | +0.00% | -1.93% | -7.08 | -3.60 | ACTIVE |
| 31 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,730.91 | 387.45 | +0.77% | -2.69% | -7.84 | -8.05 | ACTIVE |
| 32 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,696.34 | 2,311.13 | +0.30% | -3.04% | -8.19 | -6.83 | ACTIVE |
| 33 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,688.75 | 8,232.48 | +0.09% | -3.11% | -8.26 | -4.17 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,515.59 | 3,754.75 | +0.50% | -4.84% | -9.99 | -8.53 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,336.58 | 9,336.58 | +0.00% | -6.63% | -11.78 | -6.38 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | +0.00% | -8.51% | -13.66 | -10.13 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 PnL (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) | 총 거부 건수 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | +0.26% | -0.28% | 0.00% | 1,104 | 55.92 | 0 |
| **Gemini Flash LLM (4)** | 4 | +0.27% | -1.75% | -1.55% | 118 | 32.82 | 3 |
| **공시 스타일 학습 (2)** | 2 | +0.77% | -1.42% | -1.42% | 72 | 55.20 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.48% | +1.83% | +0.59% | 163 | 78.45 | 34 |

- **코딩 기반 그룹**: 총 27개 에이전트 중 26번(`xs_short_reversal`)이 선두를 유지하며 전체 1위를 기록 중이나, 2번(`coded_mean_rev`) 에이전트가 누적 낙폭 제한(-10.0%)을 초과하여 탈락(`BLOWN_UP`) 상태에 진입했습니다.
- **LLM 그룹 (Gemini Flash)**: 6번(`llm_catalyst`)이 수십 베이시스 포인트 내외의 안정적인 성과를 내고 있으나, 전반적으로 누적 손실 구간에 머물러 있습니다.
- **공시 스타일 그룹**: 12번(`style_congress`)과 11번(`style_berkshire`) 모두 당일 각각 `+0.88%`, `+0.66%`의 양호한 일일 성과를 기록하며 반등을 시도했습니다.
- **대조군 그룹**: SPY 벤치마크(`ctrl_spy`)가 `+5.15%` 누적 수익률로 견조한 지위를 유지하고 있습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `2`
- **레짐 플래그 (Regime Flags)**: C1 (`false`), C2 (`true`), C3 (`false`), C4 (`true`)
- **포지션 슬롯 및 자금 소모**:
  - 활성 슬롯: `1`
  - 현재 열린 포지션 열(Heat Dollars): `$0.0` (소모율 `0.0%` / 한도 `3.5%`)
- **성과 지표**:
  - 평균 손익비(Average R): `N/A`
  - 청산 거래 수: `0`
- **상위 관측 모멘텀 리더 (Top 10 Leaders)**: `DIS`, `V`, `BRK.B`, `PG`, `MA`, `MCD`, `HON`, `TMO`, `AMZN`, `GE`
- **행동 코드 및 노출도**:
  - 당일 행동 코드: `["SKIP_WINDOW"]`
  - SPY 상승 시 평균 노출도: `0.0%`, 하락 시 평균 노출도: `0.0%` (샘플 일차: 21일)
- **분석 코멘트**: 14번 에이전트는 시장의 강한 상승 모멘텀(RISK-ON) 속에서도 `SKIP_WINDOW` 필터 조건에 따라 당일 신규 진입을 유보하고 현금 보유(`$10,000.00`)를 유지했습니다. 불필요한 추격 매수를 방지하며 MDD `0.0%`를 엄격하게 방어하고 있습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- **12. Congress Style (`style_congress`)**: `MA`와 `V` 포지션을 각각 이익실현(`TAKE_PROFIT`)하며 높은 실현 손익(`+6.44%`, `+6.35%`)을 기록했고, `QCOM`과 `ORCL`을 신규 매수했습니다.
- **27. 70D High Anchoring (`high52_anchor`)**: `AVGO` 매각을 통해 `+7.67%`의 우수한 실현 수익률을 거두었습니다.
- **1. Trend Follower (`coded_trend`)**: 20-SMA 하향 이탈한 `BRK.B`를 손절 매각하고, 강세 모멘텀의 `TMO`를 신규 편입했습니다.

### 6.2 서킷 브레이커 및 리스크 관리 대상
- **Blown Up**: `2. Mean Reversion (RSI / Bollinger)` 에이전트는 누적 낙폭이 `-10.13%`를 기록하여 규정에 따라 `BLOWN_UP` 처리되었습니다.
- **Circuit Breaker Buffer Watch**: `7. Macro & Sector Strategist` 에이전트의 서킷 브레이커 버퍼가 `2.96 pp`로 낮아져 지속적인 리스크 모니터링이 필요합니다.

### 6.3 거래 마찰 비용 상위 3개 에이전트
1. `10. Random Trader (Luck Control)`: 총 마찰비용 `$218.11` (초기 자금 대비 `2.18%`, 총 154회 체결)
2. `4. Sector ETF Rotation`: 총 마찰비용 `$195.69` (초기 자금 대비 `1.96%`, 총 140회 체결)
3. `2. Mean Reversion (RSI / Bollinger)`: 총 마찰비용 `$169.90` (초기 자금 대비 `1.70%`, 총 114회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 연휴 이후 세션 재개 모니터링 (2026-12-28)
- 12월 25일(크리스마스) 휴장 이후, 12월 28일 정규장 개장 시 연말 저유동성 장세(Santa Claus Rally 구간)에서의 지수 변동성과 대형 기술주(QQQ) 및 대형 지수(SPY)의 추세 지속 여부를 관찰합니다.
- 과매수 상태(SPY RSI 93.7, QQQ RSI 93.0)에서의 가격 지지력과 이평선 이격도 변화를 모니터링합니다.

### 7.2 리스크 관리 에이전트 모니터링
- `BLOWN_UP` 상태가 확정된 2번 에이전트의 추가 거래 정지 상태를 확인하고, 잔여 버퍼가 좁혀진 `llm_macro` (7번) 에이전트의 변동성 대응 모니터링을 유지합니다.
