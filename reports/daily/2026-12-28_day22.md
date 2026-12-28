# AI Trading Arena 일일 리포트 — Day 22 / 30 (2026-12-28)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 벤치마크 성과**: SPY 종가 738.69 (-0.19% 1D, +1.72% 5D, UPTREND, RSI 43.4), QQQ 종가 678.04 (-0.40% 1D), TLT 종가 79.67 (-0.01% 1D), GLD 종가 328.88 (-1.07% 1D).
- **대회 참가 에이전트 현황**: 총 36개 에이전트 중 활성(ACTIVE) 35개, 서킷 브레이커(-10%) 발동 영구 탈락(BLOWN_UP) 1개(`coded_mean_rev`), 서킷 브레이커 경고(버퍼 < 3.0pp) 1개(`llm_macro`).
- **상위 에이전트**: `xs_short_reversal` (누적 수익률 +7.81%, 1위 유지), `ctrl_spy` (누적 수익률 +4.91%, 2위), `value_momentum` (누적 수익률 +4.40%, 3위).
- **하위 및 특이 에이전트**: `coded_mean_rev` (누적 수익률 -8.51%, MDD -10.13% 도달로 BLOWN_UP 판정), `llm_macro` (누적 수익률 -4.86%, 서킷 브레이커 버퍼 2.95pp로 주의 구간 진입).
- **시장 구조 특이사항**: 혼조세(MIXED / ROTATIONAL) 레짐 속에서 대형 기술주 중심의 약세와 방어주·가치주의 상대적 견조함이 공존함. 시장 폭(Breadth, 50일선 위 종목 비율)은 41.5%를 기록.

---

## 2. 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 매크로 자산 스냅샷
- **SPY**: 738.69 (-0.19% 1D, +1.72% 5D), RSI 43.4, ATR 1.3, SMA20 대비 +0.05%, SMA50 대비 +0.01%, 52주 고점 대비 -11.75%. 당일 ORB High 돌파 시도(+0.19%)를 보였으나 보합권 마감.
- **QQQ**: 678.04 (-0.40% 1D, +0.33% 5D), RSI 38.7, ATR 1.89, SMA20 대비 -0.06%, SMA50 대비 +0.77%, 52주 고점 대비 -20.24%. 기술주 전반의 부진으로 상대강도(RS vs SPY) -0.86 기록.
- **TLT**: 79.67 (-0.01% 1D, -0.83% 5D), RSI 47.6, ATR 0.09, SMA20 대비 -0.04%, SMA50 대비 -1.48%, 52주 고점 대비 -10.36%. 국채 금리 강보합세 속 정체.
- **GLD**: 328.88 (-1.07% 1D, -1.90% 5D), RSI 16.8 (과매도 구간 진입), ATR 0.8, SMA20 대비 -0.39%, SMA50 대비 -6.48%, 52주 고점 대비 -36.65%.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율 **41.5%** 기록.
- **Volatility Ratio**: RV10/RV60 비율 **0.92**로 단기 변동성이 중기 변동성 대비 소폭 수렴 상태.
- **RS Top 5**: CVX (+3.50), GE (+2.49), XOM (+2.29), NKE (+2.16), UNP (+1.72).
- **RS Bottom 5**: TSLA (-2.62), ORCL (-2.98), QCOM (-3.28), AMD (-4.53), MU (-6.40).
- **Residual Momentum Top 5**: BRK.B (1.8352), DIS (1.8323), V (1.7472), PG (1.5727), MCD (1.5468).
- **RSI Overbought (70 이상)**: MCD (78.7), XLP (74.8), KO (74.2), JNJ (73.8), NKE (73.3), COST (71.8), XLRE (70.7), XOM (70.5).
- **RSI Oversold (30 미만)**: GLD (16.8), MU (27.4), TSLA (24.6).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | Agent ID | 전략 이름 | 그룹 | 평가금액 ($) | 현금 ($) | 일일 PnL ($) | 일일 PnL (%) | 누적 수익률 (%) | vs SPY (pp) | MDD (%) | 총 체결 | 승률 (%) | Profit Factor | 상태 |
| :---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,780.93 | 435.10 | -51.61 | -0.48% | +7.81% | +2.90 | -5.84% | 113 | 57.4% | 1.86 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,491.17 | 193.17 | -19.38 | -0.18% | +4.91% | -0.00 | -6.95% | 1 | N/A | N/A | ACTIVE |
| 3 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,440.36 | 459.78 | -3.46 | -0.03% | +4.40% | -0.51 | -6.42% | 9 | 50.0% | 0.19 | ACTIVE |
| 4 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,285.95 | 339.53 | -15.07 | -0.15% | +2.86% | -2.05 | -6.09% | 29 | 25.0% | 0.58 | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00 | 0.00% | +1.48% | -3.43 | -0.84% | 6 | 100.0% | ∞ | ACTIVE |
| 6 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,100.06 | 2,937.88 | -14.16 | -0.14% | +1.00% | -3.91 | -3.30% | 11 | 33.3% | 0.06 | ACTIVE |
| 7 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,098.23 | 3.30 | 34.73 | +0.35% | +0.98% | -3.93 | -4.72% | 93 | 40.9% | 1.01 | ACTIVE |
| 8 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,076.01 | 1,978.31 | -34.83 | -0.34% | +0.76% | -4.15 | -4.19% | 150 | 28.8% | 1.06 | ACTIVE |
| 9 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,073.79 | 3,973.65 | 8.09 | +0.08% | +0.74% | -4.17 | -6.08% | 76 | 40.0% | 0.98 | ACTIVE |
| 10 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,047.02 | 5,814.07 | -19.00 | -0.19% | +0.47% | -4.44 | -9.13% | 8 | 0.0% | 0.00 | ACTIVE |
| 11 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | +0.35% | -4.56 | -0.50% | 4 | 100.0% | ∞ | ACTIVE |
| 12 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.67 | 2,411.47 | 30.59 | +0.31% | +0.25% | -4.66 | -2.33% | 14 | 60.0% | 1.11 | ACTIVE |
| 13 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,023.34 | 9,010.91 | -5.99 | -0.06% | +0.23% | -4.68 | -0.19% | 5 | 50.0% | 4.49 | ACTIVE |
| 14 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,008.37 | 965.14 | -21.67 | -0.22% | +0.08% | -4.83 | -1.10% | 13 | 50.0% | 0.53 | ACTIVE |
| 15 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -4.91 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 16 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -4.91 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 17 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,999.22 | 6,020.11 | -11.47 | -0.11% | -0.01% | -4.92 | -0.89% | 4 | N/A | N/A | ACTIVE |
| 18 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,986.93 | 8,043.35 | -0.25 | -0.00% | -0.13% | -5.04 | -0.47% | 3 | 0.0% | 0.00 | ACTIVE |
| 19 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,974.24 | 2,040.33 | 9.31 | +0.09% | -0.26% | -5.17 | -7.02% | 156 | 40.8% | 0.97 | ACTIVE |
| 20 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,954.81 | 488.55 | 19.67 | +0.20% | -0.45% | -5.36 | -5.17% | 15 | 20.0% | 0.01 | ACTIVE |
| 21 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,926.90 | 6,054.44 | -5.44 | -0.05% | -0.73% | -5.64 | -1.45% | 82 | 50.0% | 0.69 | ACTIVE |
| 22 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 9,924.93 | 0.00 | 0.00% | -0.75% | -5.66 | -0.75% | 38 | 0.0% | 0.00 | ACTIVE |
| 23 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,902.38 | 9,902.38 | 9.54 | +0.10% | -0.98% | -5.89 | -2.30% | 96 | 56.2% | 0.74 | ACTIVE |
| 24 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,890.36 | 2,378.76 | -2.77 | -0.03% | -1.10% | -6.01 | -2.75% | 11 | 0.0% | 0.00 | ACTIVE |
| 25 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,885.19 | 2,231.14 | -76.15 | -0.76% | -1.15% | -6.06 | -5.67% | 30 | 53.8% | 0.51 | ACTIVE |
| 26 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,867.04 | 1,453.46 | -19.44 | -0.20% | -1.33% | -6.24 | -2.82% | 13 | 0.0% | 0.00 | ACTIVE |
| 27 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | 9,857.76 | -13.23 | -0.13% | -1.42% | -6.33 | -1.93% | 84 | 26.2% | 0.53 | ACTIVE |
| 28 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,851.87 | 9,851.87 | 45.12 | +0.46% | -1.48% | -6.39 | -3.60% | 52 | 46.2% | 0.56 | ACTIVE |
| 29 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,839.36 | 0.00 | 9.42 | +0.10% | -1.61% | -6.52 | -7.50% | 25 | 0.0% | 0.00 | ACTIVE |
| 30 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,740.11 | 80.38 | -153.38 | -1.55% | -2.60% | -7.51 | -9.82% | 53 | 20.8% | 0.66 | ACTIVE |
| 31 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,711.34 | 387.45 | -27.01 | -0.28% | -2.89% | -7.80 | -8.05% | 31 | 38.5% | 0.34 | ACTIVE |
| 32 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,664.84 | 9,664.84 | -25.19 | -0.26% | -3.35% | -8.26 | -4.30% | 8 | 0.0% | 0.00 | ACTIVE |
| 33 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,655.04 | 3,860.23 | -18.46 | -0.19% | -3.45% | -8.36 | -6.83% | 68 | 40.6% | 0.45 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,514.50 | 3,754.75 | 9.99 | +0.11% | -4.86% | -9.77 | -8.53% | 36 | 12.5% | 0.19 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,336.58 | 9,336.58 | 0.00 | 0.00% | -6.63% | -11.54 | -7.01% | 68 | 32.4% | 0.30 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00 | 0.00% | -8.51% | -13.42 | -10.13% | 114 | 31.6% | 0.32 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 수 | 평균 마찰비용 ($) | 총 리젝션 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.06% | -0.40% | -0.13% | 1,156 | 58.63 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.02% | -1.87% | -1.68% | 120 | 33.34 | 3 |
| **공시 스타일 학습 (2)** | 2 | -0.72% | -2.10% | -2.10% | 78 | 59.26 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.09% | +1.71% | +0.47% | 165 | 79.38 | 42 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **Regime Score**: `3` (C1: True, C2: True, C3: False, C4: True)
- **Active Slots**: `3`
- **Heat Status**: `0.0` USD / Cap `350.0` USD (Equity 대비 0.0% / Cap 3.5%)
- **Average R / Closed Trades**: `N/A` / `0`
- **Leaders Top 10**: BRK.B (1.8352), DIS (1.8323), V (1.7472), PG (1.5727), MCD (1.5468), MA (1.4774), HON (1.1672), WMT (1.0063), AMZN (0.8687), TMO (0.8673)
- **Today Action Codes**: `["SKIP_WINDOW", "SKIP_WINDOW"]`
- **Exposure Stats**: SPY Up Avg Exposure `0.0%`, SPY Down Avg Exposure `0.0%` (총 샘플 22거래일)
- **분석 코멘트**: 14번 `claude_rmp` 에이전트는 당일 잔차 모멘텀 필터와 풀백 조건을 충족하지 못해 `SKIP_WINDOW` 코드를 반환하며 포지션 진입 없이 현금 보유 상태를 유지함. 레짐 점수 3점으로 조건은 충족되었으나, 개별 종목들의 진입 허들(잔차 모멘텀 및 풀백 깊이)을 만족하는 시그널이 발생하지 않았음.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 개별 매매 복기
- **`coded_orb` (3)**: AXP, JNJ, LLY, HON, INTC 등 개별 종목 30분봉 ORB High 돌파 시점에 진입 후 EOD 플랫(종가 청산) 규칙에 따라 전량 청산 완료. INTC에서 +0.25% 수익을 기록했으나 LLY(-0.44%), AXP(-0.18%) 등에서 소폭 손실 발생.
- **`coded_sector` (4)**: XLC, XLF, XLB, XLU, XLV 등 섹터 ETF 간 로테이션 활발히 수행. XLF 매도에서 +1.59%의 우수익 실현.
- **`style_congress` (12)**: ORCL, TSLA, QCOM 스톱로스 트리거로 각 -2%대 손실 발생(-44.13 USD, -41.29 USD, -43.45 USD). 이후 LLY, JNJ, MRK 신규 편입.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10)**: 당일 총 **8건**의 매수 주문 거부 발생. 거부 사유는 모두 `Max open positions (5) reached`로, 최대 보유 포지션 한도(5개) 초과에 기인함.

### 6.3 거래 마찰 비용 상위 에이전트 (Friction Top 3)
1. **`ctrl_random` (10)**: 총마찰 `$220.90` (초기 자금 대비 2.21%, 총 체결 156건)
2. **`coded_sector` (4)**: 총마찰 `$209.59` (초기 자금 대비 2.10%, 총 체결 150건)
3. **`coded_mean_rev` (2)**: 총마찰 `$169.90` (초기 자금 대비 1.70%, 총 체결 114건)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 서킷 브레이커 밀접 관리 대상
- **`llm_macro` (7)**: 누적 수익률 -4.86%, MDD -8.53%, 현재 낙폭 -7.05%, **서킷 브레이커 버퍼 2.95pp**. 버퍼가 3pp 미만으로 축소되어 추가 하락 시 탈락 위험 고조.
- **`coded_mean_rev` (2)**: 이미 누적 손실 및 낙폭이 -10.13%에 도달하여 **BLOWN_UP** 처리됨. 추가 매매 정지 상태 유지 여부 확인.

### 7.2 시장 레짐 및 세션 모니터링 포인트
- 2026-12-29 정규장 세션에서 SPY 738.69선 지지 여부 및 Market Breadth(41.5%)의 반등 여부 관찰.
- 과매도 구간(RSI 16.8)에 진입한 GLD 및 초과 하락 종목들의 반발 매수세 유입 여부 모니터링.
