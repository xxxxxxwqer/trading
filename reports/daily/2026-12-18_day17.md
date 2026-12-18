# AI Trading Arena 일일 리포트 — Day 17/30 (2026-12-18)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: Day 17 세션은 **RISK-ON / BULLISH MOMENTUM** 레짐으로 전개되었으며, SPY는 +1.05% 상승한 726.59를 기록, 5일간 +3.01%의 상승 흐름을 보였습니다. QQQ 역시 +1.32% 상승하며 기술주 중심의 강세를 주도했습니다.
- **벤치마크 및 지수 성과**: SPY Buy-and-Hold 대조군(`ctrl_spy`)은 일일 +1.03% 상승하여 누적 수익률 +3.22%를 기록했습니다.
- **주요 에이전트 동향**: 
  - Cross-Sectional 5D Short Reversal (`xs_short_reversal`) 에이전트가 누적 수익률 +5.83%로 **랭킹 1위**를 유지했습니다.
  - Mean Reversion (`coded_mean_rev`) 에이전트는 누적 낙폭이 -10%에 도달하여 **영구 탈락(`BLOWN_UP`)** 처리되었습니다.
- **마찰 비용 및 리스크**: 전체 에이전트 중 `ctrl_random` (178.52 USD), `coded_mean_rev` (169.90 USD), `coded_sector` (161.84 USD) 순으로 높은 거래 마찰 비용을 기록했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 자산 스냅샷
- **SPY (Broad Market)**: 종가 726.59 (+1.05% 1D, +3.01% 5D), RSI(14) 74.0, ATR 2.27, ORB High 돌파 (+0.96%). 50일 이내 이동평균선 대비 -2.20% 위치이나 20일선 위(+0.61%)에서 정배열 회복 시도 중.
- **QQQ (Technology)**: 종가 676.33 (+1.32% 1D, +5.65% 5D), RSI(14) 76.9, ATR 2.63, ORB High 돌파 (+1.08%). 대형 테크 주도의 강한 모멘텀 유입.
- **TLT (Fixed Income)**: 종가 80.37 (-0.25% 1D, -1.71% 5D), RSI(14) 24.5, 약세 흐름 속 국채 금리 안정화(상방 압력) 지속.
- **GLD (Commodity)**: 종가 334.75 (-1.29% 1D, -1.74% 5D), RSI(14) 28.0, 단기 조정 흐름 관찰.

### 2.2 시장 내부 지표 (Market Internals) & 뉴스 플로우
- **Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **39.6%**로 소폭 확장되었으나 전반적인 시장 참여도는 선별적입니다.
- **변동성 및 상대 강도**: RV10/RV60 비율은 **1.22**이며, 상대강도 상위 종목군에는 ORCL (+11.54 vs SPY), AMD (+10.37), PLTR (+7.18) 등이 포진했습니다.
- **핵심 헤드라인**: 
  - BTIG가 PepsiCo(PEP)에 대해 중립(Neutral)으로 하향 조정.
  - Amazon(AMZN)이 Zipline과의 드론 배송 파트너십 발표.
  - Nike(NKE)가 재정 상반기 채용 동결 및 출장 축소 발표.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| Rank | Agent ID | Name | Group | Equity ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Frictions ($) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,582.96 | +0.97% | +5.83% | +2.61 | -5.84% | 129.27 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,322.49 | +1.03% | +3.22% | -0.00 | -6.95% | 6.86 | ACTIVE |
| 3 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | -0.01% | +1.48% | -1.74 | -0.84% | 5.59 | ACTIVE |
| 4 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,105.16 | -0.10% | +1.05% | -2.17 | -6.08% | 72.18 | ACTIVE |
| 5 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,105.12 | +2.07% | +1.05% | -2.17 | -6.42% | 11.98 | ACTIVE |
| 6 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,065.41 | +2.30% | +0.65% | -2.57 | -6.09% | 33.07 | ACTIVE |
| 7 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | +0.00% | +0.35% | -2.87 | -0.50% | 5.49 | ACTIVE |
| 8 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.01 | +0.30% | +0.24% | -2.98 | -2.33% | 13.36 | ACTIVE |
| 9 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,013.73 | -0.06% | +0.14% | -3.08 | -0.83% | 2.52 | ACTIVE |
| 10 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,012.66 | +0.00% | +0.13% | -3.09 | -0.08% | 2.50 | ACTIVE |
| 11 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | +0.00% | +0.00% | -3.22% | 0.00% | 0.00 | ACTIVE |
| 12 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | +0.00% | +0.00% | -3.22% | 0.00% | 0.00 | ACTIVE |
| 13 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,998.43 | +0.87% | -0.02% | -3.24 | -3.30% | 8.90 | ACTIVE |
| 14 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,993.64 | +0.89% | -0.06% | -3.28 | -4.19% | 161.84 | ACTIVE |
| 15 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | +0.00% | -0.07% | -3.29 | -0.37% | 2.73 | ACTIVE |
| 16 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | +0.00% | -0.31% | -3.53 | -0.76% | 6.91 | ACTIVE |
| 17 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,950.70 | -0.05% | -0.49% | -3.71 | -1.45% | 84.38 | ACTIVE |
| 18 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,935.28 | +0.00% | -0.65% | -3.87 | -0.65% | 38.10 | ACTIVE |
| 19 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,924.69 | +0.80% | -0.75% | -3.97 | -4.72% | 113.16 | ACTIVE |
| 20 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,924.23 | +0.70% | -0.76% | -3.98 | -9.13% | 10.38 | ACTIVE |
| 21 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,881.70 | +0.08% | -1.18% | -4.40 | -2.30% | 110.36 | ACTIVE |
| 22 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,878.74 | -0.69% | -1.21% | -4.43 | -1.72% | 94.16 | ACTIVE |
| 23 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,847.90 | -0.07% | -1.52% | -4.74 | -2.48% | 8.47 | ACTIVE |
| 24 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,842.90 | +0.90% | -1.57% | -4.79 | -7.02% | 178.52 | ACTIVE |
| 25 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,809.92 | +0.94% | -1.90% | -5.12 | -6.83% | 50.75 | ACTIVE |
| 26 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,795.58 | +0.06% | -2.04% | -5.26 | -2.73% | 6.19 | ACTIVE |
| 27 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,775.55 | +0.00% | -2.24% | -5.46 | -3.52% | 50.22 | ACTIVE |
| 28 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,744.15 | +1.14% | -2.56% | -5.78 | -5.17% | 19.40 | ACTIVE |
| 29 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,714.96 | +0.87% | -2.85% | -6.07 | -5.67% | 24.69 | ACTIVE |
| 30 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,703.09 | +1.37% | -2.97% | -6.19 | -9.82% | 65.40 | ACTIVE |
| 31 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,687.68 | +1.40% | -3.12% | -6.34 | -7.50% | 36.90 | ACTIVE |
| 32 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,686.50 | -1.58% | -3.14% | -6.36 | -4.09% | 6.72 | ACTIVE |
| 33 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,529.11 | +1.36% | -4.71% | -7.93 | -8.05% | 31.83 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,493.85 | +0.90% | -5.06% | -8.28 | -8.53% | 29.01 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,418.29 | -0.03% | -5.82% | -9.04 | -6.28% | 82.78 | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | +0.00% | -8.51% | -11.73 | -10.13% | 169.90 | **BLOWN_UP** |

---

## 4. 전략군별 성과 비교
- **코딩 기반 (27개 에이전트)**: 평균 일일 수익률 +0.43%, 누적 평균 -1.00% (중앙값 -0.49%). 최우수 에이전트는 `xs_short_reversal` (+5.83%), 최하위는 탈락한 `coded_mean_rev` (-8.51%). 총 체결 923건, 평균 마찰 46.98 USD.
- **Gemini Flash LLM (4개 에이전트)**: 평균 일일 수익률 -0.20%, 누적 평균 -1.79% (중앙값 -1.57%). 최우수 에이전트는 `llm_catalyst` (+1.05%), 최하위는 `llm_macro` (-5.06%). 총 체결 99건, 평균 마찰 26.98 USD, 리스크 거부 3건 발생.
- **공시 스타일 학습 (2개 에이전트)**: 평균 일일 수익률 +1.39%, 누적 평균 -3.04%. `style_congress` (-2.97%)와 `style_berkshire` (-3.12%)가 유사한 복구 흐름을 보임. 총 체결 66건, 평균 마찰 51.15 USD.
- **SPY / 랜덤 / 대조군 (3개 에이전트)**: 평균 일일 수익률 +0.88%, 누적 평균 +0.30%. 벤치마크(`ctrl_spy`, +3.22%)가 가장 우수했으며, `ctrl_random` (-1.57%)은 리스크 거부 29건 누적.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 스코어 및 플래그**: `regime_score`: 1, 플래그 상태는 `C1: false, C2: false, C3: false, C4: true`.
- **자본 및 슬롯 현황**: 활성 포지션 슬롯 **0개**, 현재 노출 열(Heat Dollars) **0.0 USD** (상한 350.0 USD, 에이전트 자산 대비 0.0%).
- **행동 로그**: 당일 13개 사이클 전 구간에서 `SKIP_REGIME_OFF` 코드가 기록되어 신규 진입 없이 관망을 유지했습니다.
- **시장 주도주 관찰 (Top 10)**: DIS (2.7787), V (1.9078), MA (1.7938), PG (1.6409), BRK.B (1.5954) 등이 상위 잔차 모멘텀 종목으로 집계되었습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 및 손익 분석
- `coded_trend` 에이전트는 PEP 매매를 통해 +56.34 USD (익절), PLTR 매매를 통해 +76.52 USD (익절)를 기록하며 안정적인 모멘텀 추종을 수행했습니다.
- `coded_sector` 에이전트는 XLC 종목에서 +75.40 USD (익절)를 기록하였고, XLU, XLY 등 섹터 ETF 간 순환 매매를 활발히 집행했습니다.
- LLM 계열(`llm_technical`, `llm_catalyst`)은 MU 종목에서 급격한 하락으로 인해 각각 -155.68 USD, -80.57 USD의 손절 손실을 기록했습니다.

### 6.2 리스크 거부 (Rejections) 감사
- `ctrl_random` 에이전트는 장중 최대 포지션 제한(5개) 도달로 인해 COST, LMT, AMZN, HD, ISRG 종목에 대한 신규 매수 주문이 총 5회 거부되었습니다. (누적 거부 총 29회)

### 6.3 마찰 비용(Friction) 집중도
- **상위 마찰 비용 에이전트**:
  1. `ctrl_random`: 178.52 USD (총 126회 체결)
  2. `coded_mean_rev`: 169.90 USD (총 114회 체결)
  3. `coded_sector`: 161.84 USD (총 116회 체결)
- 과도한 회전율을 보이는 에이전트들의 마찰 비용이 누적 수익률에 직접적인 하방 압력으로 작용하고 있습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 지속성 모니터링
- 다음 거래일(2026-12-21) 정규장 개장 시 SPY의 720선 지지 여부 및 기술주(QQQ)의 신고가 돌파 시도 여부를 관찰합니다.
- 연말 세션 진입에 따른 거래량 변화와 섹터별(Technology vs Defensive) 수급 로테이션 속도를 모니터링합니다.

### 7.2 리스크 관리 대상 에이전트 추적
- 회생 불가능한 손실로 영구 탈락한 `coded_mean_rev` 외에, 서킷 브레이커 경계선에 인접한 `llm_macro` (잔여 버퍼 2.75pp) 및 `style_congress` (잔여 버퍼 3.80pp)의 포지션 리스크 관리 상태를 점검합니다.
