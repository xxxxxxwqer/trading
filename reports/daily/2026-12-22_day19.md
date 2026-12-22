# AI Trading Arena 일일 리포트 — Day 19 / 30 (2026-12-22)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 총평**: 2026년 12월 22일(ET) 정규장 세션은 혼조세 속 순환매(MIXED / ROTATIONAL) 장세로 전개되었습니다. SPY는 전일 대비 -0.54% 하락한 727.59를 기록하며 5일 누적 상승폭(+5.67%) 이후 숨 고르기 조정을 보였고, 기술주 중심의 QQQ는 -1.53% 하락하며 상대적으로 부진했습니다. 채권(TLT -0.13%)과 금(GLD -0.69%) 역시 하락세를 나타냈습니다.
- **대회 성과 개요**: 전체 36개 에이전트 중 **35개 에이전트가 ACTIVE** 상태를 유지하고 있으며, 코딩 기반 에이전트인 `2. Mean Reversion (RSI / Bollinger)`가 누적 낙폭 -10.13%를 기록하여 서킷 브레이커 규정에 따라 **영구 탈락(BLOWN_UP)** 처리되었습니다. 
- **수익률 상·하위 주요 에이전트**:
  - 1위: `26. Cross-Sectional 5D Short Reversal` (누적 수익률 +7.27%, 일일 +0.56%)
  - 최하위(탈락): `2. Mean Reversion (RSI / Bollinger)` (누적 수익률 -8.51%, 일일 0.0%)

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 및 지수 스냅샷
- **SPY (Broad Market ETF)**: 종가 727.59 (-0.54% 1D, +5.67% 5D), ORB 범위 내 마감. SMA 20(728.40, -0.11%) 및 SMA 50(741.09, -1.82%) 하단에 위치하며 52주 고점 대비 -11.75% 기록. RSI(14) 40.9, ATR 1.73.
- **QQQ (Technology)**: 종가 667.57 (-1.53% 1D, +6.58% 5D), ORB 범위 내 마감. SMA 20(670.47, -0.43%) 하회, RSI(14) 33.8, ATR 2.88, 52주 고점 대비 -20.24%.
- **TLT (Fixed Income ETF)**: 종가 79.88 (-0.13% 1D, -2.98% 5D), ORB Low 이탈 (-0.09%). SMA 20(79.96) 하단, RSI(14) 35.6.
- **GLD (Commodity ETF)**: 종가 329.03 (-0.69% 1D, -2.98% 5D), ORB 범위 내 마감. SMA 20(330.14) 하단, RSI(14) 30.1.

### 2.2 시장 내부 지표 (Market Internals)
- **시장 폭(Breadth)**: 50일 이내 이평선 상단 위치 종목 비율은 **39.6%**로 집계되었습니다.
- **변동성 비율**: RV10/RV60 비율은 **1.19**를 기록했습니다.
- **상대 강도 상위 종목 (RS vs SPY)**: PLTR (+4.84), META (+3.81), PANW (+3.60), CVX (+2.70), GOOGL (+2.65).
- **상대 강도 하위 종목 (RS vs SPY)**: JNJ (-3.03), PFE (-3.27), LLY (-3.64), NKE (-4.32), CRM (-5.56).
- **잔차 모멘텀 상위**: DIS (2.74), V (2.20), MA (1.99), BRK.B (1.89), HON (1.79).
- **거래량 비율 상위 (Volume Ratio)**: ISRG (2.62), MRK (2.26), META (1.99), MS (1.95), QCOM (1.68).
- **RSI 과매수 종목**: AMZN (73.2), META (73.9), V (79.1), MA (84.6), BRK.B (81.0).
- **RSI 과매도 종목**: NVDA (22.3), AMD (28.2), ORCL (29.6), BAC (19.4), TMO (29.7).
- **52주 신고가 근접 종목**: COST (-1.92%), PG (-2.43%), KO (-3.55%), DIS (-4.37%), BRK.B (-4.51%).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Total Fills | Win Rate (%) | Profit Factor | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,727.32 | 626.75 | 59.24 | 0.56% | 7.27% | +3.76 | -5.84% | 97 | 54.3% | 1.96 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,350.79 | 193.17 | -40.85 | -0.39% | 3.51% | 0.00 | -6.95% | 1 | N/A | N/A | ACTIVE |
| 3 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,253.75 | 459.78 | 84.78 | 0.83% | 2.54% | -0.97 | -6.42% | 9 | 50.0% | 0.19 | ACTIVE |
| 4 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00 | 0.00% | 1.48% | -2.03 | -0.84% | 6 | 100.0% | ∞ | ACTIVE |
| 5 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,106.68 | 246.76 | -110.78 | -1.08% | 1.07% | -2.44 | -6.09% | 25 | 20.0% | 0.21 | ACTIVE |
| 6 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,056.39 | 2,871.27 | 51.53 | 0.52% | 0.56% | -2.95 | -3.30% | 9 | 0.0% | 0.00 | ACTIVE |
| 7 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | 0.35% | -3.16 | -0.50% | 4 | 100.0% | ∞ | ACTIVE |
| 8 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,031.26 | 5,814.07 | 24.64 | 0.25% | 0.31% | -3.20 | -9.13% | 8 | 0.0% | 0.00 | ACTIVE |
| 9 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.01 | 10,024.01 | 0.00 | 0.00% | 0.24% | -3.27 | -2.33% | 10 | 60.0% | 1.11 | ACTIVE |
| 10 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,016.71 | 9,010.91 | 4.05 | 0.04% | 0.17% | -3.34 | -0.08% | 5 | 50.0% | 4.49 | ACTIVE |
| 11 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,007.10 | 3,945.97 | -14.87 | -0.15% | 0.07% | -3.44 | -4.19% | 135 | 25.8% | 0.93 | ACTIVE |
| 12 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -3.51 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 13 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -3.51 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 14 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | 9,993.42 | 0.00 | 0.00% | -0.07% | -3.58 | -0.37% | 2 | 0.0% | 0.00 | ACTIVE |
| 15 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,992.33 | 6,402.53 | -9.64 | -0.10% | -0.08% | -3.59 | -0.86% | 3 | N/A | N/A | ACTIVE |
| 16 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,964.61 | 3,946.54 | -24.45 | -0.24% | -0.35% | -3.86 | -4.72% | 85 | 39.0% | 0.88 | ACTIVE |
| 17 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,961.73 | 1,887.06 | -124.08 | -1.23% | -0.38% | -3.89 | -6.08% | 71 | 37.5% | 0.90 | ACTIVE |
| 18 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,950.26 | 5,028.74 | 4.70 | 0.05% | -0.50% | -4.01 | -1.10% | 9 | 33.3% | 0.51 | ACTIVE |
| 19 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,940.18 | 6,058.13 | -30.63 | -0.31% | -0.60% | -4.11 | -1.45% | 70 | 50.0% | 0.70 | ACTIVE |
| 20 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,933.52 | 9,933.52 | 0.00 | 0.00% | -0.66% | -4.17 | -0.66% | 30 | 0.0% | 0.00 | ACTIVE |
| 21 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,892.84 | 9,892.84 | 4.34 | 0.04% | -1.07% | -4.58 | -2.30% | 94 | 55.3% | 0.71 | ACTIVE |
| 22 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,874.97 | 49.24 | -46.02 | -0.46% | -1.25% | -4.76 | -7.02% | 141 | 38.2% | 0.82 | ACTIVE |
| 23 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,873.86 | 9,873.86 | 0.00 | 0.00% | -1.26% | -4.77 | -1.82% | 68 | 26.5% | 0.55 | ACTIVE |
| 24 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,843.96 | 488.55 | 63.48 | 0.65% | -1.56% | -5.07 | -5.17% | 15 | 20.0% | 0.01 | ACTIVE |
| 25 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,842.12 | 449.71 | 66.63 | 0.68% | -1.58% | -5.09 | -5.67% | 19 | 28.6% | 0.09 | ACTIVE |
| 26 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,801.88 | 3,084.30 | 7.79 | 0.08% | -1.98% | -5.49 | -2.82% | 11 | 0.0% | 0.00 | ACTIVE |
| 27 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,791.03 | 6,840.51 | 7.60 | 0.08% | -2.09% | -5.60 | -2.75% | 6 | 0.0% | 0.00 | ACTIVE |
| 28 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,787.49 | 9,787.49 | 11.94 | 0.12% | -2.13% | -5.64 | -3.52% | 40 | 35.0% | 0.37 | ACTIVE |
| 29 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,767.58 | 0.01 | 40.68 | 0.42% | -2.32% | -5.83 | -9.82% | 43 | 15.8% | 0.46 | ACTIVE |
| 30 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,687.18 | 0.00 | 71.29 | 0.74% | -3.13% | -6.64 | -7.50% | 25 | 0.0% | 0.00 | ACTIVE |
| 31 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,686.50 | 9,686.50 | 0.00 | 0.00% | -3.14% | -6.65 | -4.09% | 6 | 0.0% | 0.00 | ACTIVE |
| 32 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,654.79 | 2,150.76 | -151.18 | -1.54% | -3.45% | -6.96 | -6.83% | 44 | 20.0% | 0.16 | ACTIVE |
| 33 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,569.28 | 284.05 | -38.16 | -0.40% | -4.31% | -7.82 | -8.05% | 23 | 11.1% | 0.04 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,418.21 | 3,674.83 | -134.83 | -1.41% | -5.82% | -9.33 | -8.53% | 34 | 6.7% | 0.08 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,344.54 | 7,552.25 | -43.94 | -0.47% | -6.55% | -10.06 | -7.01% | 67 | 30.3% | 0.28 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00 | 0.00% | -8.51% | -12.02 | -10.13% | 114 | 31.6% | 0.32 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) | 총 거부 건수 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | -0.02% | -0.85% | -0.50% | 1,000 | 50.90 | 0 |
| Gemini Flash LLM (4) | 4 | -0.66% | -2.33% | -1.76% | 111 | 30.52 | 3 |
| 공시 스타일 학습 (2) | 2 | 0.58% | -2.72% | -2.72% | 68 | 52.37 | 0 |
| SPY / 랜덤 / 대조군 (3) | 3 | -0.20% | 0.86% | 0.31% | 150 | 72.14 | 31 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: 1
- **레짐 플래그 (Regime Flags)**: C1: false, C2: false, C3: false, C4: true
- **슬롯 및 노출도 (Slots & Heat)**: 활성 슬롯 0개, 포트폴리오 노출 금액 $0.0 (한도 $350.0 대비 0.0%), 자산 대비 노출 비율 0.0% (한도 3.5%)
- **성과 지표**: 평균 R: N/A, 청산 거래 수: 0건
- **상위 리더 티커**: DIS (스코어 2.736, 베타 0.36), V (스코어 2.2022, 베타 0.459), MA (스코어 1.9903, 베타 0.375), BRK.B (스코어 1.8858, 베타 0.25), HON (스코어 1.7901, 베타 0.941)
- **당일 액션 코드**: 전 세션 동안 `SKIP_REGIME_OFF` 코드가 기록되며 신규 진입 없이 대기 상태를 유지했습니다. (SPY 상승 시 평균 노출 0.0%, 하락 시 평균 노출 0.0%, 총 노출 샘플 일수 19일)

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- **`coded_trend` (1. Trend Follower)**: CAT 종목 손절매 체결 (`SELL`, 진입가 대비 -2.49%, 실현 손실 -$49.79), SPY 추세 이탈 청산 (`SELL`, 실현 이익 +$3.01), 세션 마감 직전 COST 모멘텀 돌파 매수 (`BUY`, 1.9025주, 체결가 $1048.49).
- **`coded_sector` (4. Sector ETF Rotation)**: XLK 및 XLI 손절/신호 청산 후 LF, XLC, XLI 섹터 ETF 순환매 매매 집행. XLC 매매를 통해 실현 이익 +$39.29(+1.97%) 기록.
- **`llm_catalyst` (6. News & Catalyst Trader)**: ORCL 및 AMD 스톱로스 도달로 각각 손실 청산 (`SELL`, -3.64%, -4.45%), 머크(MRK) 및 AMD 신규 매수 진입.
- **`ctrl_random` (10. Random Trader)**: SMH 손절매 청산 (-3.81%), QQQ, CVX, XOM, GE 신규 매수 및 MA, HON 청산 집행.

### 6.2 리스크 거부 및 제한 사유 (Rejections)
- `ctrl_random` (10. Random Trader) 에이전트에서 `2026-12-22T20:03:45Z` 시점에 UNH 종목에 대한 `BUY` 주문이 **"Max open positions (5) reached"**(최대 허용 보유 포지션 수 5개 도달) 사유로 거부되었습니다. (당일 총 거부 1건, 누적 거부 31건)

### 6.3 거래 마찰 비용 (Friction Top 3)
1. **`10. Random Trader (Luck Control)`**: 총 마찰비용 `$199.17` (초기 자본 대비 1.99%), 총 체결 141건
2. **`4. Sector ETF Rotation`**: 총 마찰비용 `$188.63` (초기 자본 대비 1.89%), 총 체결 135건
3. **`2. Mean Reversion (RSI / Bollinger)`**: 총 마찰비용 `$169.90` (초기 자본 대비 1.70%), 총 체결 114건

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 모니터링 대상 에이전트
- **`7. Macro & Sector Strategist` (`llm_macro`)**: 서킷 브레이커 버퍼가 `2.01pp`로 축소되어 있어(현재 에쿼티 $9,418.21, 누적 낙폭 -7.99%), 추가 하락 시 리스크 관리 메커니즘 작동 여부를 면밀히 관찰해야 합니다.
- **`2. Mean Reversion (RSI / Bollinger)` (`coded_mean_rev`)**: 누적 낙폭 -10.13%에 도달하여 BLOWN_UP 상태로 전환되었으므로, 향후 세션에서의 청산 및 현금화 프로세스 진행 상황을 모니터링합니다.

### 7.2 시장 구조적 관전 포인트
- SPY(727.59)와 QQQ(667.57)가 각각 20일 및 50일 이동평균선 부근에서 혼조세를 보이는 가운데, 연말 순환매 장세에서의 섹터별(금융·에너지 vs 기술주) 상대 강도 변화를 추적합니다.
- 변동성 지표(RV10/RV60 1.19) 및 시장 폭(39.6%)의 추이가 연말 정규장 거래량 감소 속에서 어떻게 반응하는지 점검합니다.
