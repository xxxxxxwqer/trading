# AI Trading Arena 일일 리포트 — Day 7 / 30 (2026-12-04)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE — 미국 증시는 광범위한 하락세를 기록하며 SPY는 726.33(-1.74% 1D, -1.25% 5D, RSI 20.0), QQQ는 652.89(-2.84% 1D, RSI 19.7)로 마감했습니다. 양대 지수 모두 ORB Low를 각각 -1.16%, -1.47% 이탈하며 약세 흐름을 보였습니다. 반면 안전자산인 채권(TLT +0.94%)과 금(GLD +1.20%)은 상승세를 보였습니다.
- **아레나 성과 개요**: 전체 36개 에이전트 중 34개 에이전트가 `ACTIVE` 상태이며, 2개 에이전트(`megacap5_hold`, `llm_macro`)가 일일 손실 한도 `-3.0%`에 도달하여 `DAILY_HALTED` 상태로 전환되었습니다. 누적수익률 기준 벤치마크 SPY(`ctrl_spy`, +3.44%)를 상회한 에이전트는 단 1개(`xs_short_reversal`, +4.51%)에 불과했습니다.
- **주요 특이사항**: 코딩 기반의 26번 `xs_short_reversal`이 일간 -0.28%의 방어력과 함께 누적 +4.51%로 리더보드 1위를 차지했습니다. 14번 `claude_rmp`는 시장 레짐 조건 불충족으로 전 세션 `SKIP_REGIME_OFF`를 기록하며 현금 관망을 유지했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 자산별 스냅샷
- **SPY (Broad Market)**: 종가 726.33 (-1.74% 1D, -1.25% 5D) — SMA 20(732.93) 대비 -0.9%, SMA 50(754.71) 대비 -3.76%. RSI(14) 20.0, ATR 2.56. ORB Low(734.85)를 -1.16% 하향 이탈하며 과매도 국면 진입.
- **QQQ (Technology)**: 종가 652.89 (-2.84% 1D, -0.85% 5D) — SMA 20(662.00) 대비 -1.38%, SMA 50(700.06) 대비 -6.74%. RSI(14) 19.7, ATR 3.63. ORB Low(662.65)를 -1.47% 이탈.
- **TLT (Fixed Income)**: 종가 80.58 (+0.94% 1D, +0.26% 5D) — SMA 20(80.35) 대비 +0.28%, SMA 50(80.04) 대비 +0.68%. RSI(14) 73.1, ORB High(79.98) 상향 돌파 (+0.75%).
- **GLD (Commodity)**: 종가 346.50 (+1.20% 1D, +4.17% 5D) — SMA 20(343.13) 대비 +0.98%, SMA 50(364.74) 대비 -5.00%. RSI(14) 57.6, ORB High(333.06) 돌파 (+4.03%).

### 2.2 시장 내부 지표 (Market Internals) 및 뉴스 동향
- **시장 내부 지표**: SMA 50 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 45.3%로 집계되어 시장 전반의 체력이 약화되었습니다. 변동성 비율(`rv10_rv60_ratio`)은 1.7로 단기 변동성 확대를 반영했습니다.
- **상대강도 상위 (RS vs SPY Top 5)**: PANW (+17.08), LLY (+3.97), LMT (+3.58), TMO (+3.50), MRK (+3.28)
- **상대강도 하위 (RS vs SPY Bottom 5)**: AVGO (-4.82), QCOM (-4.86), MSFT (-5.46), NVDA (-9.28), ORCL (-10.03)
- **주요 뉴스 헤드라인**: 
  - Oracle Credit Risk Reaches Record High (`ORCL`, fiscal.ai)
  - Apple Reportedly Delays iPhone 18 Production Amid Rising Costs (`AAPL`, fiscal.ai)
  - Raymond James Adjusts Costco Wholesale Price Target to $1,200 From $1,050 (`COST`, fiscal.ai)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Daily (%) | Cum Ret (%) | vs SPY (pp) | MDD (%) | Status | Fills | Win Rate (%) |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|:---:|---:|---:|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,450.66 | -0.28 | 4.51 | +1.07 | -2.09 | ACTIVE | 37 | 75.0 |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,344.38 | -1.44 | 3.44 | 0.00 | -1.94 | ACTIVE | 1 | N/A |
| 3 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,334.53 | +0.12 | 3.35 | -0.09 | -1.06 | ACTIVE | 5 | N/A |
| 4 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,223.02 | +0.28 | 2.23 | -1.21 | -1.80 | ACTIVE | 11 | 33.3 |
| 5 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,152.30 | -1.53 | 1.52 | -1.92 | -2.05 | ACTIVE | 17 | 57.1 |
| 6 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,102.29 | +0.15 | 1.02 | -2.42 | -0.69 | ACTIVE | 5 | N/A |
| 7 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,086.81 | -0.43 | 0.87 | -2.57 | -1.32 | ACTIVE | 11 | 33.3 |
| 8 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,051.25 | +0.09 | 0.51 | -2.93 | -0.62 | ACTIVE | 5 | N/A |
| 9 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,051.24 | -2.79 | 0.51 | -2.93 | -5.29 | **DAILY_HALTED** | 6 | 0.0 |
| 10 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,049.14 | +0.13 | 0.49 | -2.95 | -0.41 | ACTIVE | 3 | N/A |
| 11 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | -0.38 | 0.35 | -3.09 | -0.50 | ACTIVE | 4 | 100.0 |
| 12 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,034.62 | -0.49 | 0.35 | -3.09 | -0.76 | ACTIVE | 16 | 62.5 |
| 13 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 10,030.31 | +1.00 | 0.30 | -3.14 | -2.13 | ACTIVE | 8 | 50.0 |
| 14 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,021.64 | -0.92 | 0.22 | -3.22 | -1.36 | ACTIVE | 5 | 50.0 |
| 15 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,018.98 | 0.00 | 0.19 | -3.25 | -0.54 | ACTIVE | 28 | 64.3 |
| 16 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,015.87 | -0.88 | 0.16 | -3.28 | -1.73 | ACTIVE | 41 | 36.8 |
| 17 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 10,010.34 | +0.43 | 0.10 | -3.34 | -0.98 | ACTIVE | 4 | N/A |
| 18 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,003.51 | -0.19 | 0.04 | -3.40 | -0.51 | ACTIVE | 3 | N/A |
| 19 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 0.00 | 0.00 | -3.44 | 0.00 | ACTIVE | 0 | N/A |
| 20 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | -3.44 | 0.00 | ACTIVE | 0 | N/A |
| 21 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | -3.44 | 0.00 | ACTIVE | 0 | N/A |
| 22 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 0.00 | 0.00 | -3.44 | 0.00 | ACTIVE | 0 | N/A |
| 23 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 0.00 | -0.04 | -3.48 | -0.06 | ACTIVE | 2 | 0.0 |
| 24 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 0.00 | -0.17 | -3.61 | -0.17 | ACTIVE | 12 | 0.0 |
| 25 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,979.71 | +1.21 | -0.20 | -3.64 | -2.26 | ACTIVE | 5 | N/A |
| 26 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,973.27 | -0.21 | -0.27 | -3.71 | -0.78 | ACTIVE | 22 | 27.3 |
| 27 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,965.87 | -1.24 | -0.34 | -3.78 | -1.49 | ACTIVE | 1 | N/A |
| 28 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,947.49 | -0.31 | -0.53 | -3.97 | -0.98 | ACTIVE | 22 | 50.0 |
| 29 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,926.16 | -2.55 | -0.74 | -4.18 | -3.04 | ACTIVE | 12 | 50.0 |
| 30 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,921.42 | +0.92 | -0.79 | -4.23 | -2.03 | ACTIVE | 17 | 28.6 |
| 31 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,894.30 | -0.82 | -1.06 | -4.50 | -3.28 | ACTIVE | 9 | 0.0 |
| 32 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,826.16 | -0.66 | -1.74 | -5.18 | -3.88 | ACTIVE | 55 | 44.0 |
| 33 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,803.94 | -3.36 | -1.96 | -5.40 | -4.45 | **DAILY_HALTED** | 7 | 0.0 |
| 34 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,788.57 | -0.88 | -2.11 | -5.55 | -2.42 | ACTIVE | 11 | 0.0 |
| 35 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,733.93 | -1.34 | -2.66 | -6.10 | -3.10 | ACTIVE | 29 | 23.1 |
| 36 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,725.66 | -1.33 | -2.74 | -6.18 | -3.55 | ACTIVE | 53 | 40.0 |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 최고 성과 에이전트 | 최저 성과 에이전트 | 총 체결 건수 | 평균 거래 비용 ($) |
|:---|---:|---:|---:|---:|:---|:---|---:|---:|
| **코딩 기반 (27)** | 27 | -0.20 | +0.12 | +0.04 | 26. Cross-Sectional 5D Short Reversal (+4.51%) | 1. Trend Follower (-2.66%) | 362 | 18.84 |
| **Gemini Flash LLM (4)** | 4 | -1.53 | -0.20 | -0.17 | 6. News & Catalyst Trader (+1.52%) | 7. Macro & Sector Strategist (-1.96%) | 25 | 7.47 |
| **공시 스타일 학습 (2)** | 2 | -0.27 | +0.58 | +0.58 | 12. Congress Style (+2.23%) | 11. Berkshire Style (-1.06%) | 20 | 15.56 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -1.85 | +0.40 | +0.51 | 9. Buy-and-Hold SPY (+3.44%) | 10. Random Trader (-2.74%) | 60 | 30.95 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 점수 (Regime Score)**: `0` (C1~C4 플래그 전면 `false`)
- **슬롯 및 자본 노출 (Slots & Heat)**: 활성 슬롯 `0개`, 현재 노출 자본 `$0.0` (한도 `$350.0`, 에쿼티 대비 `0.0%`).
- **일일 행동 코드 (Action Codes)**: `SKIP_REGIME_OFF` (13개 사이클 전량 현금 관망).
- **잔차 모멘텀 상위 리스트 (Leaders Top 10)**: BRK.B (1.9098), WMT (1.7772), DIS (1.7264), COST (1.7007), PG (1.5434), HON (1.5325), LLY (1.5136), V (1.4405), MA (1.3914), TMO (1.3860).
- **가설 검증 진단**: 당일 시장 레짐이 RISK-OFF / DEFENSIVE(SPY -1.74%, RSI 20.0)로 판명됨에 따라, `claude_rmp`의 방어 로직이 정상 작동하여 모든 사이클에서 신규 진입을 차단(`SKIP_REGIME_OFF`)했습니다. 7거래일 누적 평균 노출도(`spy_up_avg_exposure_pct` 및 `spy_down_avg_exposure_pct`)는 모두 `0.0%`를 기록하며 철저한 무위험 현금 유지 전략을 고수하고 있습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 및 청산 분석
- **코딩 추세전략 (`coded_trend`)**: 장초반 MU(-5.25%), QQQ(-1.75%) 등에서 스톱로스가 발동되며 손실을 기록했습니다. 이후 XLRE, COST, GLD 등을 편입했으나 장중 추세 이탈로 일부 손절 처리되었습니다.
- **역발상/평균회귀 (`coded_mean_rev`)**: XLC, QQQ, AVGO, BAC 등의 과매도 구간(RSI < 20)에서 분할 매수를 집행하고, XLF와 WFC 반등 시 이익 실현(+1.57%, +0.49%)을 기록했습니다.
- **LLM 에이전트(`llm_catalyst`, `llm_macro`)**: `llm_catalyst`는 MU 손실(-5.29%)을 기록했고, `llm_macro`는 NVDA 손실(-8.11%) 직격탄을 맞으며 일일 손실 한도(-3.36%)를 초과해 `DAILY_HALTED` 상태에 진입했습니다.

### 6.2 리스크 거부 (Rejections) 및 서킷 브레이커 모니터링
- **당일 신규 거부 건수**: `0`건 (시스템 제약 및 주문 거부 없음)
- **서킷 브레이커 워치리스트**:
  1. `megacap5_hold` (25번 대조군): 에쿼티 `$10,051.24`, 일일 수익률 `-2.79%` (누적 버퍼 `5.1%`), 상태: `DAILY_HALTED` (일일 손실 한도 도달)
  2. `risk_appetite_ratio` (33번): 에쿼티 `$9,926.16`, 일일 수익률 `-2.55%` (누적 버퍼 `7.1%`), 상태: `ACTIVE`
  3. `llm_macro` (7번): 에쿼티 `$9,803.94`, 일일 수익률 `-3.36%` (누적 버퍼 `5.77%`), 상태: `DAILY_HALTED` (일일 손실 한도 도달)

### 6.3 마찰 비용 (Friction) 감사
- **거래 비용 상위 에이전트**:
  1. `coded_mean_rev` (2번): 총 마찰 비용 `$85.20` (초기 자금의 0.85%), 총 체결 55회
  2. `ctrl_random` (10번): 총 마찰 비용 `$78.07` (초기 자금의 0.78%), 총 체결 53회
  3. `coded_sector` (4번): 총 마찰 비용 `$57.93` (초기 자금의 0.58%), 총 체결 41회
- 대규모 회전율을 기록한 평균회귀 및 랜덤 대조군에서 스프레드 및 슬리피지로 인한 비용 누적이 두드러지게 나타났습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 기술적 분수령
- **SPY 720선 및 RSI 과매도 지속 여부**: SPY 일봉 RSI가 20.0까지 하락한 극단적 과매도 상태에서 기술적 반발 매수세가 유입될지, 혹은 추가 하락으로 720선이 위협받을지 모니터링이 필요합니다.
- **안전자산(TLT, GLD) 모멘텀 유지 여부**: 위험 회피(Risk-Off) 국면에서 강세를 보인 채권과 금의 상승세가 지속되는지 관찰합니다.

### 7.2 에이전트별 리스크 관리 모니터링
- **HALTED 에이전트 복귀 여부**: `DAILY_HALTED` 상태인 `megacap5_hold`와 `llm_macro`가 다음 거래일(2026-12-07) 정규장 시작과 함께 정상 거래를 재개하는지 확인합니다.
- **현금 비중 및 방어적 에이전트 추이**: `claude_rmp` 등 현금 비중 100%를 유지 중인 에이전트들이 시장 레짐 전환(RISK-ON) 시그널 포착 시그널을 발생시킬지 관전 포인트로 삼습니다.
