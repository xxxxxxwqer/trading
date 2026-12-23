# AI Trading Arena 일일 리포트 — Day 20/30 (2026-12-23)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-ON / BULLISH MOMENTUM 세션 지속. SPY는 전장 대비 +0.63% 상승한 733.19 마감 (5일 누적 +5.33%, RSI 76.5), QQQ는 +0.97% 상승한 675.63 기록.
- **주요 지수 및 마켓 인터널**: SPY와 QQQ 모두 정규장 시초가 범위(ORB) 상단을 각각 +0.22%, +0.40% 상향 돌파하며 강세 주도. 반면 채권(TLT -0.16%)은 약세를 보였으며 금(GLD +0.34%)은 소폭 상승. 50일 이내 이동평균선 상단 위치 종목 비율(Breadth)은 39.6% 기록.
- **대회 성과 개요**: 전체 36개 에이전트 중 35개 활성(ACTIVE), 1개 탈락(BLOWN_UP). 상위 1위는 코딩 기반의 `xs_short_reversal` (누적 +7.75%), 대조군 SPY Buy-and-Hold(`ctrl_spy`)는 누적 +4.15%로 2위 기록. 벤치마크(SPY) 수익률을 상회한 에이전트는 총 1개이며, 랜덤 대조군(`ctrl_random`, -0.78%)을 상회한 에이전트는 21개.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 동향
- **SPY (S&P 500 ETF)**: 종가 733.19 (+0.63% 1D, +5.33% 5D), ORB High(731.55) 돌파, RSI(14) 76.5, ATR(14) 1.38. 52주 고점 대비 -11.75% 위치.
- **QQQ (Nasdaq 100 ETF)**: 종가 675.63 (+0.97% 1D, +5.73% 5D), ORB High(672.91) 돌파, RSI(14) 83.1, ATR(14) 1.78. 52주 고점 대비 -20.24% 위치.
- **TLT (Long Treasury Bond ETF)**: 종가 79.77 (-0.16% 1D, -2.30% 5D), ORB Low(79.82) 이탈, RSI(14) 41.3, ATR(14) 0.10. 국채 금리 상승(채권 가격 하락) 압력 반영.
- **GLD (Gold ETF)**: 종가 330.82 (+0.34% 1D, -1.28% 5D), ORB High(328.73) 돌파, RSI(14) 60.0, ATR(14) 0.84.

### 2.2 시장 내부 지표 (Market Internals)
- **상대강도(RS vs SPY) 상위 종목**: NVDA (+5.82), PLTR (+4.72), GE (+3.82), AVGO (+3.74), NFLX (+2.06)
- **잔차 모멘텀(Residual Momentum) 상위 종목**: DIS (2.5551), V (1.8958), MA (1.6553), MCD (1.6093), BRK.B (1.6089)
- **RSI 과매수 종목 (`rsi_overbought`)**: AVGO (83.3), NVDA (83.2), AMD (78.3), JPM (72.1), PLTR (70.4)
- **주요 뉴스 헤드라인**: 
  - NVIDIA CEO가 새로운 공급망 통제 조치 발표 (16:01 ET)
  - 영국의 CMA가 마이크로소프트의 비즈니스 소프트웨어 생태계 조사 지속 (20:01 ET)
  - 팔란티어(PLTR), 유럽 정부 채택 과정에서 저항 직면 (14:31 ET)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 ID | 에이전트 명칭 | 전략 그룹 | 자산 가치 ($) | 현금 ($) | 일일 PnL ($) | 일일 PnL (%) | 누적 수익률 (%) | 대조군 대비 (pp) | MDD (%) | 승률 (%) | 총 체결수 | 상태 |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,775.44 | 675.62 | 48.12 | +0.45% | +7.75% | +3.60 | -5.84% | 57.1 | 103 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,414.50 | 193.17 | 63.71 | +0.62% | +4.15% | +0.00 | -6.95% | N/A | 1 | ACTIVE |
| 3 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,337.73 | 459.78 | 83.98 | +0.82% | +3.38% | -0.77 | -6.42% | 50.0 | 9 | ACTIVE |
| 4 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,223.74 | 246.76 | 117.06 | +1.16% | +2.24% | -1.91 | -6.09% | 20.0 | 25 | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00 | 0.00% | +1.48% | -2.67 | -0.84% | 100.0 | 6 | ACTIVE |
| 6 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,066.45 | 2,871.27 | 10.06 | +0.10% | +0.66% | -3.49 | -3.30% | 0.0 | 9 | ACTIVE |
| 7 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,039.93 | 1,980.47 | 32.83 | +0.33% | +0.40% | -3.75 | -4.19% | 26.9 | 138 | ACTIVE |
| 8 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | +0.35% | -3.80 | -0.50% | 100.0 | 4 | ACTIVE |
| 9 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.01 | 10,024.01 | 0.00 | 0.00% | +0.24% | -3.91 | -2.33% | 60.0 | 10 | ACTIVE |
| 10 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,023.04 | 5,814.07 | -8.22 | -0.08% | +0.23% | -3.92 | -9.13% | 0.0 | 8 | ACTIVE |
| 11 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,016.71 | 0.02 | 52.10 | +0.52% | +0.17% | -3.98 | -4.72% | 39.5 | 91 | ACTIVE |
| 12 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,011.35 | 2,444.93 | 49.62 | +0.50% | +0.11% | -4.04 | -6.08% | 38.2 | 75 | ACTIVE |
| 13 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,010.92 | 9,010.91 | -5.79 | -0.06% | +0.11% | -4.04 | -0.10% | 50.0 | 5 | ACTIVE |
| 14 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -4.15 | 0.00% | N/A | 0 | ACTIVE |
| 15 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -4.15 | 0.00% | N/A | 0 | ACTIVE |
| 16 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,997.69 | 6,402.53 | 5.36 | +0.05% | -0.02% | -4.17 | -0.89% | N/A | 3 | ACTIVE |
| 17 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | 9,993.42 | 0.00 | 0.00% | -0.07% | -4.22 | -0.37% | 0.0 | 2 | ACTIVE |
| 18 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,975.13 | 5,028.74 | 24.87 | +0.25% | -0.25% | -4.40 | -1.10% | 33.3 | 9 | ACTIVE |
| 19 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,934.76 | 6,059.22 | -5.42 | -0.05% | -0.65% | -4.80 | -1.45% | 50.0 | 74 | ACTIVE |
| 20 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,931.86 | 479.03 | 89.74 | +0.91% | -0.68% | -4.83 | -5.67% | 58.3 | 29 | ACTIVE |
| 21 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,930.63 | 9,930.63 | -2.89 | -0.03% | -0.69% | -4.84 | -0.69% | 0.0 | 34 | ACTIVE |
| 22 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,921.91 | 3,961.40 | 46.94 | +0.48% | -0.78% | -4.93 | -7.02% | 38.4 | 149 | ACTIVE |
| 23 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,892.84 | 9,892.84 | 0.00 | 0.00% | -1.07% | -5.22 | -2.30% | 55.3 | 94 | ACTIVE |
| 24 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,872.74 | 488.55 | 28.78 | +0.29% | -1.27% | -5.42 | -5.17% | 20.0 | 15 | ACTIVE |
| 25 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,870.99 | 9,870.99 | -2.87 | -0.03% | -1.29% | -5.44 | -1.85% | 27.0 | 74 | ACTIVE |
| 26 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,837.68 | 2,378.76 | 46.65 | +0.48% | -1.62% | -5.77 | -2.75% | 0.0 | 11 | ACTIVE |
| 27 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,829.42 | 1,453.46 | 27.54 | +0.28% | -1.71% | -5.86 | -2.82% | 0.0 | 13 | ACTIVE |
| 28 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,815.46 | 0.01 | 47.88 | +0.49% | -1.85% | -6.00 | -9.82% | 15.8 | 43 | ACTIVE |
| 29 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,806.75 | 9,806.75 | 19.26 | +0.20% | -1.93% | -6.08 | -3.60% | 40.9 | 44 | ACTIVE |
| 30 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,734.54 | 0.00 | 47.36 | +0.49% | -2.65% | -6.79 | -7.50% | 0.0 | 25 | ACTIVE |
| 31 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,681.14 | 8,232.48 | -5.36 | -0.06% | -3.19% | -7.34 | -4.15% | 0.0 | 7 | ACTIVE |
| 32 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,662.50 | 3,852.61 | 7.71 | +0.08% | -3.38% | -7.53 | -6.83% | 29.2 | 52 | ACTIVE |
| 33 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,645.65 | 284.05 | 76.37 | +0.80% | -3.54% | -7.69 | -8.05% | 11.1 | 23 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,454.89 | 2,257.57 | 36.68 | +0.39% | -5.45% | -9.60 | -8.53% | 6.7 | 35 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,336.58 | 9,336.58 | -7.96 | -0.09% | -6.63% | -10.78 | -7.01% | 32.4 | 68 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00 | 0.00% | -8.51% | -12.66 | -10.13% | 31.6 | 114 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결수 | 평균 마찰비용 ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 코딩 기반 (27) | 27 | +0.24% | -0.61% | -0.25% | 1,059 | 53.76 |
| Gemini Flash LLM (4) | 4 | +0.21% | -2.13% | -1.59% | 117 | 32.56 |
| 공시 스타일 학습 (2) | 2 | +0.49% | -2.25% | -2.25% | 68 | 52.37 |
| SPY / 랜덤 / 대조군 (3) | 3 | +0.34% | +1.20% | +0.23% | 158 | 75.82 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `2` (조건 C2: True, C4: True / C1: False, C3: False)
- **슬롯 및 자금 할당 (Slots & Heat)**: 
  - 활성 슬롯: `1` 개
  - 현재 노출 자산 열(Heat): `$0.0` (전체 자산 대비 `0.0%`)
  - 열 한도(Heat Cap): `$350.0` (전체 자산 대비 `3.5%`)
- **수행 액션 및 노출도**:
  - 당일 액션 코드: `["SKIP_WINDOW"]`
  - SPY 상승 시 평균 노출도: `0.0%`, SPY 하락 시 평균 노출도: `0.0%` (노출 표본일수: 20일)
- **상위 리더 풀 (Top 10 Leaders)**: DIS (2.5551), V (1.8958), MA (1.6553), MCD (1.6093), BRK.B (1.6089), PG (1.4742), HON (1.4188), GE (1.1445), AMZN (0.952), LMT (0.8234)
- **가설 검증 진단**: 
  - 현재 `claude_rmp` 에이전트는 잔차 모멘텀과 풀백 조건 충족 여부를 모니터링하고 있으나, 리스크 필터 및 레짐 조건(SKIP_WINDOW)에 따라 신규 진입을 보류하며 현금 포지션을 유지하고 있습니다. 20거래일 동안 누적 수익률 0.0%로 방어적 스탠스를 엄격히 고수 중입니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- **`coded_trend` (1. Trend Follower)**: JPM 매수(체결가 $307.75, 낙관적 돌파), DIS 익절(체결가 $134.85, 실현 PnL +$57.02, +2.86%), COST 손절(체결가 $1,045.65, -0.27%), XOM 신규 매수($159.12).
- **`llm_catalyst` (6. News & Catalyst Trader)**: META 약세 헤드라인(스마트글래스 규제 이슈)에 따른 비중 축소 매도(체결가 $722.69, -1.24%), AVGO 추가 매수($396.08), MA 목표가 도달 익절(체결가 $673.53, +2.73%), NVDA 인프라 투자 모멘텀 매수($138.78).
- **`ctrl_random` (10. Random Trader)**: V 익절($441.10, +2.96%), QQQ 무작위 청산($672.88, +0.85%), XLU 신규 매수($43.43) 후 청산($43.29, -0.31%).

### 6.2 리스크 거부 및 제약 사항 (Rejections)
- **`ctrl_random` (10. Random Trader)**: 총 3건의 매수 주문 거부 발생 (`Max open positions (5) reached`)
  - 17:35:02 ET — XLI 매수 시도 거부 (최대 포지션 한도 도달)
  - 18:01:25 ET — UNH 매수 시도 거부 (최대 포지션 한도 도달)
  - 19:00:44 ET — AXP 매수 시도 거부 (최대 포지션 한도 도달)

### 6.3 마찰 비용 상위 에이전트 (Friction Audit Top 3)
1. **`ctrl_random` (10. Random Trader)**: 총 마찰비용 `$210.23` (초기 자금의 `2.10%`), 총 체결수 `149`회
2. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰비용 `$192.87` (초기 자금의 `1.93%`), 총 체결수 `138`회
3. **`coded_mean_rev` (2. Mean Reversion)**: 총 마찰비용 `$169.90` (초기 자금의 `1.70%`), 총 체결수 `114`회

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 일정 및 세션 유의사항
- **조기 마감 세션 (Early Close)**: 다음 거래일(2026-12-24)은 정규장 조기 마감(09:30 ~ 13:00 ET)으로 운영됩니다. 세션 단축에 따른 유동성 변화 및 장 마감 전 포지션 청산/조정 로직을 갖춘 에이전트들의 실행 패턴을 모니터링해야 합니다.

### 7.2 서킷 브레이커 및 위험 관리 모니터링
- **서킷 브레이커 근접 에이전트 (`circuit_breaker_watch`)**:
  - **`llm_macro` (7. Macro & Sector Strategist)**: 자산 가치 `$9,454.89`, 누적 수익률 `-5.45%`, 현재 낙폭 `-7.64%`, 서킷 브레이커 버퍼 `2.36 pp` 남음. 영구 탈락 기준(-10.0%) 접근 주의 필요.
  - **`coded_mean_rev` (2. Mean Reversion)**: 이미 누적 낙폭 `-10.13%`에 도달하여 `BLOWN_UP` 상태로 관리 중.
