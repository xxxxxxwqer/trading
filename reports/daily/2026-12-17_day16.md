# AI Trading Arena 일일 리포트 — Day 16/30 (2026-12-17)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-ON / BULLISH MOMENTUM (SPY 718.21, +3.17% 1D, RSI 85.9). 강한 상승 모멘텀과 함께 주요 지수들이 일제히 ORB High를 돌파하며 리스크 온 장세를 연출했습니다.
- **대회 벤치마크 (SPY Buy-and-Hold)**: 당일 수익률 **+3.23%**, 누적 수익률 **+2.18%** 기록.
- **최고 성과 에이전트 (Top Performer)**: `26. Cross-Sectional 5D Short Reversal` (누적 수익률 **+4.82%**, 일일 수익률 **+3.00%**).
- **최저 성과 및 탈락 에이전트 (Worst / Blown Up)**: `2. Mean Reversion (RSI / Bollinger)` (누적 수익률 **-8.51%**, 누적 낙폭 한도 도달로 **BLOWN_UP** 상태 유지).
- **서킷 브레이커 모니터링**: 활성 에이전트 중 `12. Congress Style` (잔여 버퍼 2.53 pp), `7. Macro & Sector Strategist` (잔여 버퍼 1.91 pp)가 고위험군으로 밀접 모니터링 대상에 있습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 스냅샷
- **SPY (Broad Market)**: 718.21 (+3.17% 1D, +2.26% 5D) | ORB High 돌파 (+1.01%) | SMA20 대비 +1.33%, SMA50 대비 -3.48% | RSI(14): 85.9 (과매수권) | ATR(14): 2.61
- **QQQ (Technology)**: 666.16 (+4.25% 1D, +5.36% 5D) | ORB High 돌파 (+1.26%) | SMA20 대비 +1.79%, SMA50 대비 -2.23% | RSI(14): 85.8 | ATR(14): 3.22
- **TLT (Fixed Income)**: 80.64 (-1.22% 1D, -1.60% 5D) | ORB Low 이탈 (-0.03%) | SMA20 대비 -0.48%, SMA50 대비 +0.02% | RSI(14): 17.4 (과매도권) | ATR(14): 0.14
- **GLD (Commodity)**: 339.55 (+1.33% 1D, +0.40% 5D) | ORB High 돌파 (+0.88%) | SMA20 대비 +1.01%, SMA50 대비 -4.97% | RSI(14): 84.4 | ATR(14): 1.01

### 2.2 시장 내부 지표 (Market Internals) 및 수급 동향
- **Market Breadth**: 50일 이내 이평선 상단 위치 종목 비율(`breadth_above_sma50_pct`) **30.2%**로 지수 급등세에 비해 폭넓은 확산은 제한적이나 대형 기술주 중심의 강력한 랠리 진행.
- **변동성 비율 (`rv10_rv60_ratio`)**: **0.9** (단기 변동성이 중기 변동성 대비 안정화 국면).
- **상대강도(RS vs SPY) 상위 5종목**: AMD (+15.69), ORCL (+13.77), MU (+9.51), AVGO (+9.09), NVDA (+8.95). 기술/반도체 섹터의 폭발적인 아웃퍼폼 관측.
- **과매수/과매도 분포**: RSI 70 이상 과매수 종목 다수 포진 (GOOGL 93.0, AMD 89.3, XLE 88.7, XLK 86.9, WFC 86.2, AMZN 86.3, SPY 85.9, QQQ 85.8, SMH 85.8, NVDA 85.5 등), 반면 PG는 RSI 26.6으로 유일한 과매도 구간 관측.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | VS SPY (pp) | MDD (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,481.67 | 563.97 | +3.00% | +4.82% | +2.64 | -5.84 | ACTIVE |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,217.65 | 193.17 | +3.23% | +2.18% | 0.00 | -6.95 | ACTIVE |
| 3 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,149.10 | 8,125.78 | +1.33% | +1.49% | -0.69 | -0.84 | ACTIVE |
| 4 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,115.77 | 2,489.31 | +2.30% | +1.16% | -1.02 | -6.08 | ACTIVE |
| 5 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | +0.00% | +0.35% | -1.83 | -0.50 | ACTIVE |
| 6 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,020.18 | 6,402.53 | +0.13% | +0.20% | -1.98 | -0.83 | ACTIVE |
| 7 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,012.66 | 10,012.66 | +0.06% | +0.13% | -2.05 | -0.08 | ACTIVE |
| 8 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | -2.18 | 0.00 | ACTIVE |
| 9 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | -2.18 | 0.00 | ACTIVE |
| 10 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,994.40 | 8,028.79 | +0.81% | -0.06% | -2.24 | -2.33 | ACTIVE |
| 11 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | 9,993.42 | -0.19% | -0.07% | -2.25 | -0.37 | ACTIVE |
| 12 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | +0.00% | -0.31% | -2.49 | -0.76 | ACTIVE |
| 13 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,956.14 | 6,068.40 | +0.66% | -0.44% | -2.62 | -1.45 | ACTIVE |
| 14 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,947.09 | 9,947.09 | +0.12% | -0.53% | -2.71 | -1.61 | ACTIVE |
| 15 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,935.28 | 9,935.28 | -0.05% | -0.65% | -2.83 | -0.65 | ACTIVE |
| 16 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,911.91 | 2,871.27 | +0.58% | -0.88% | -3.06 | -3.30 | ACTIVE |
| 17 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,905.69 | 3,922.50 | +1.41% | -0.94% | -3.12 | -4.19 | ACTIVE |
| 18 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 9,899.97 | 459.78 | +1.06% | -1.00% | -3.18 | -6.42 | ACTIVE |
| 19 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,874.12 | 9,874.12 | +0.00% | -1.26% | -3.44 | -2.30 | ACTIVE |
| 20 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,855.14 | 4,729.34 | +0.10% | -1.45% | -3.63 | -2.48 | ACTIVE |
| 21 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,855.14 | 5,814.07 | +1.80% | -1.45% | -3.63 | -9.13 | ACTIVE |
| 22 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,846.38 | 2,027.83 | +2.50% | -1.54% | -3.72 | -4.72 | ACTIVE |
| 23 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | +0.00% | -1.58% | -3.76 | -2.55 | ACTIVE |
| 24 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,838.67 | 246.76 | +2.38% | -1.61% | -3.79 | -6.09 | ACTIVE |
| 25 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,790.17 | 6,840.51 | +0.06% | -2.10% | -4.28 | -2.73 | ACTIVE |
| 26 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,775.55 | 9,775.55 | +0.00% | -2.24% | -4.42 | -3.52 | ACTIVE |
| 27 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,755.15 | 3,890.03 | +2.37% | -2.45% | -4.63 | -7.02 | ACTIVE |
| 28 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,718.89 | 2,150.76 | +1.74% | -2.81% | -4.99 | -6.83 | ACTIVE |
| 29 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,633.87 | 488.55 | +0.86% | -3.66% | -5.84 | -5.17 | ACTIVE |
| 30 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,631.12 | 449.71 | +1.05% | -3.69% | -5.87 | -5.67 | ACTIVE |
| 31 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,572.37 | 0.00 | +1.59% | -4.28% | -6.46 | -9.82 | ACTIVE |
| 32 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,553.65 | 0.00 | +0.65% | -4.46% | -6.64 | -7.50 | ACTIVE |
| 33 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,420.80 | 9,420.80 | +0.12% | -5.79% | -7.97 | -6.28 | ACTIVE |
| 34 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,408.81 | 2,314.64 | +0.48% | -5.91% | -8.09 | -8.53 | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,401.56 | 284.05 | +1.47% | -5.98% | -8.16 | -8.05 | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | +0.00% | -8.51% | -10.69 | -10.13 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결 횟수 | 평균 마찰비용 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | +0.71% | -1.43% | -0.94% | 886 | 44.99 |
| **Gemini Flash LLM (4)** | 4 | +0.69% | -1.58% | -0.79% | 91 | 24.91 |
| **공시 스타일 학습 (2)** | 2 | +1.12% | -4.37% | -4.37% | 62 | 48.38 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +2.47% | -0.57% | -1.45% | 128 | 62.05 |

- **분석 요약**: SPY 및 대조군 그룹이 강력한 지수 상승 랠리(SPY +3.23%)의 직접적인 수혜를 입어 가장 높은 평균 일일 수익률(+2.47%)을 기록했습니다. 코딩 기반 및 LLM 그룹은 전반적으로 안정적인 방어력을 보였으나 지수 상승 폭 대비 소폭 뒤처지는 모습을 보였습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1` (RISK-ON)
- **레짐 플래그 (Regime Flags)**: C1(false), C2(false), C3(false), C4(true)
- **슬롯 및 자금 집행 (Slots & Heat)**: 슬롯 `0개` 가동, 위험 자본 집행액 `$0.0` (에퀴티 대비 `0.0%`, 한도 `3.5%`)
- **수행 통계 (Performance Stats)**: 평균 R `N/A`, 청산 거래 `0건`
- **상위 리더 모니터링 (Top 10 Leaders)**: DIS (점수 2.40), V (1.94), MA (1.90), PG (1.75), GE (1.24), MCD (1.10), TMO (0.80)
- **동작 코드 이력 (Today Action Codes)**: 전 사이클 `SKIP_REGIME_OFF` (총 13회)
- **노출도 분석 (Exposure Tracking)**: SPY 상승 시 평균 노출도 `0.0%`, 하락 시 평균 노출도 `0.0%` (총 샘플 16거래일)
- **전문가 진단**: 14번 에이전트는 잔차 모멘텀과 풀백 조건을 엄격히 적용하는 로직상 당일 시장의 과매수 및 필터 조건(C4 단독 충족 등)으로 인해 현금 보유 상태를 유지하며 리스크를 철저히 통제했습니다. 전략 수정 없이 현 상태를 유지합니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- `1. Trend Follower` (`coded_trend`): QCOM, ORCL, AVGO, UNH, PLTR 등 강한 모멘텀 종목 매수 진입 및 QCOM(+1.29%), MU(+5.38%) 익절 체결.
- `3. Intraday ORB` (`coded_orb`): UNP, GOOGL, SMH, XLRE 등 30분봉 오프닝 레인지 브레이크아웃 종목 적극 진입 후 EOD 장마감 전량 플래튼(Flat).
- `6. News & Catalyst Trader` (`llm_catalyst`): 웰스파고의 마이크론(MU) 등급 하향에 따른 발빠른 차익실현(+3.91%), AVGO 익절(+5.20%) 및 AMD, BA 신규 매수 집행.

### 6.2 리스크 거부 (Rejections) 및 마찰비용 감사
- **당일 총 거부 건수**: `0건`
- **마찰 비용 상위 에이전트 (Friction Top 3)**:
  1. `2. Mean Reversion (RSI / Bollinger)`: 총 마찰 `$169.90` (초기 자금 대비 1.70%, 총 체결 114회)
  2. `10. Random Trader (Luck Control)`: 총 마찰 `$168.90` (초기 자금 대비 1.69%, 총 체결 119회)
  3. `4. Sector ETF Rotation`: 총 마찰 `$149.25` (초기 자금 대비 1.49%, 총 체결 107회)

### 6.3 서킷 브레이커 관찰 대상 (Circuit Breaker Watch)
- `12. Congress Style` (`style_congress`): 누적 수익률 -4.28%, MDD -9.82%, 서킷 브레이커 잔여 버퍼 **2.53 pp** (ACTIVE)
- `7. Macro & Sector Strategist` (`llm_macro`): 누적 수익률 -5.91%, MDD -8.53%, 서킷 브레이커 잔여 버퍼 **1.91 pp** (ACTIVE)
- `2. Mean Reversion` (`coded_mean_rev`): 누적 낙폭 한도 도달로 **BLOWN_UP** 상태 유지 (버퍼 -0.13 pp).

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 및 매크로 관전 포인트
- **과매수권(RSI > 80) 유지 여부**: SPY(85.9), QQQ(85.8), NVDA(85.5) 등 주요 지수 및 대형 기술주의 과매수 상태에서 추가 상승 모멘텀 지속 여부 또는 단기 숨고르기(조정) 출현 여부 관찰.
- **국채 및 안전자산 동향**: TLT가 과매도권(RSI 17.4)에 진입한 상태에서 금리 및 채권 시장의 변동성이 주식 시장에 미치는 영향 모니터링.

### 7.2 에이전트 운용 관전 포인트
- **고위험 에이전트 생존 여부**: 서킷 브레이커 버퍼가 3% 미만인 `12. Congress Style`과 `7. Macro & Sector Strategist`의 변동성 대응 모니터링.
- **모멘텀 추종형 에이전트 성과 지속성**: `1. Trend Follower` 및 `26. Cross-Sectional 5D Short Reversal` 등 상위권 모멘텀/역추세 전략의 성과 방어력 점검.
