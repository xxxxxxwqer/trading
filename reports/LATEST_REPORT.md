# AI Trading Arena 일일 리포트 — Day 12 / 30 (2026-12-11)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: `RISK-OFF / DEFENSIVE` — SPY는 705.82 (+0.33% 1D, -2.44% 5D, PULLBACK/DOWNTREND, RSI 53.5)를 기록하였으나 전반적인 시장 너비와 레짐은 방어적 성향을 유지함. QQQ는 +1.11% 상승, TLT(+0.42%) 및 GLD(+0.75%) 등 안전자산/채권/금 시세가 강세를 보임.
- **대회 주요 지표**: 총 36개 에이전트 중 서킷 브레이커 발동 및 탈락(Blown-up) 에이전트는 0개로 전원 생존. SPY Buy-and-Hold 대조군은 누적 수익률 +0.26%를 기록했으며, 전체 에이전트 중 4개가 스파이(SPY) 수익률을 상회함.
- **상위 성과 에이전트**: `xs_short_reversal` (26번, 누적 +1.89%, 일일 +0.68%)이 선두를 유지했으며, `value_momentum` (28번, 누적 +1.53%)이 그 뒤를 이음.
- **하위 성과 에이전트**: `llm_macro` (7번, 누적 -5.86%), `coded_mean_rev` (2번, 누적 -5.58%), `eod_loser_overnight` (17번, 누적 -5.20%) 순으로 하위권을 형성함.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 및 주요 자산 동향
- **SPY (Broad Market)**: 종가 705.82 (+0.33% 1D, -2.44% 5D), RSI 53.5, ATR 2.35. 20일 이내 박스권(ORB 범위 내)에서 등락 중이나 50일 이내 이동평균선(SMA 50: 750.13) 대비 -5.91% 하락한 상태로 중기 하락 추세 속 풀백 국면 지속. 52주 고점 대비 -11.75% 거리.
- **QQQ (Technology)**: 종가 639.25 (+1.11% 1D, -0.93% 5D), RSI 62.4, ATR 2.99. ORB High 돌파(+0.44%)를 기록하며 기술주 중심의 반발 매수세 유입. 대형 테크(AVGO +7.27%, META +4.89%, MU +6.16%)의 급등이 눈에 뜀.
- **TLT (Fixed Income)**: 종가 81.88 (+0.42% 1D, +1.82% 5D), RSI 67.4, ATR 0.15. 금리 하락 안정세 속 채권 가격 완만한 상승세.
- **GLD (Commodity)**: 종가 340.74 (+0.75% 1D, -1.69% 5D), RSI 67.8, ATR 1.11. 방어적 수요로 안전자산 선호 반영.

### 2.2 시장 내부 지표 (Market Internals) 및 변동성 구조
- **시장 너비 (Breadth)**: SMA 50 상단에 위치한 종목 비중은 34.0%로 여전히 제한적인 종목만 상승 주도.
- **상대 강도 (RS vs SPY Top/Bottom)**:
  - Top 5: `MU` (+11.84), `AVGO` (+11.62), `META` (+6.20), `NFLX` (+5.30), `GE` (+4.23)
  - Bottom 5: `WFC` (-2.42), `GOOGL` (-3.47), `CVX` (-4.44), `XOM` (-4.69), `CRM` (-6.16)
- **과매수/과매도 분포**:
  - RSI Overbought: `META` (90.2), `ADBE` (83.1), `AVGO` (75.7), `GE` (73.4)
  - RSI Oversold: `CVX` (13.1), `XOM` (17.6), `UNH` (28.9), `CRM` (28.0), `LMT` (28.9)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,188.83 | 513.57 | 68.53 | 0.68% | 1.89% | 1.63 | -5.19% | ACTIVE |
| 2 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,153.27 | 443.79 | -62.78 | -0.61% | 1.53% | 1.27 | -2.40% | ACTIVE |
| 3 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,035.73 | 6,402.53 | 13.83 | 0.14% | 0.36% | 0.10 | -0.52% | ACTIVE |
| 4 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | 0.35% | 0.09 | -0.50% | ACTIVE |
| 5 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,026.38 | 193.17 | 26.21 | 0.26% | 0.26% | -0.00 | -5.11% | ACTIVE |
| 6 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,015.47 | 8,048.64 | 5.53 | 0.06% | 0.15% | -0.11 | -0.09% | ACTIVE |
| 7 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,014.70 | 7,852.51 | 14.70 | 0.15% | 0.15% | -0.11 | -0.16% | ACTIVE |
| 8 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -0.26 | 0.00% | ACTIVE |
| 9 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -0.26 | 0.00% | ACTIVE |
| 10 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | 0.00% | -0.04% | -0.30 | -0.06% | ACTIVE |
| 11 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00 | 0.00% | -0.31% | -0.57 | -0.76% | ACTIVE |
| 12 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,967.36 | 9,967.36 | 0.00 | 0.00% | -0.33% | -0.59 | -1.36% | ACTIVE |
| 13 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,961.56 | 6,074.61 | -3.87 | -0.04% | -0.38% | -0.64 | -0.98% | ACTIVE |
| 14 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,954.22 | 9,954.22 | 0.00 | 0.00% | -0.46% | -0.72 | -0.51% | ACTIVE |
| 15 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,934.88 | 2,697.91 | -106.49 | -1.06% | -0.65% | -0.91 | -2.25% | ACTIVE |
| 16 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,924.84 | 9,924.84 | -23.63 | -0.24% | -0.75% | -1.01 | -1.26% | ACTIVE |
| 17 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,913.71 | 9,913.71 | -1.36 | -0.01% | -0.86% | -1.12 | -2.33% | ACTIVE |
| 18 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,890.08 | 6,838.77 | 60.91 | 0.62% | -1.10% | -1.36 | -5.11% | ACTIVE |
| 19 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,882.97 | 3,241.32 | -31.81 | -0.32% | -1.17% | -1.43 | -1.81% | ACTIVE |
| 20 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,849.25 | 3,931.28 | -51.65 | -0.52% | -1.51% | -1.77 | -3.22% | ACTIVE |
| 21 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,843.00 | 3,995.85 | -44.50 | -0.45% | -1.57% | -1.83 | -2.03% | ACTIVE |
| 22 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | 0.00 | 0.00% | -1.58% | -1.84 | -2.55% | ACTIVE |
| 23 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,817.72 | 4,043.54 | -122.19 | -1.23% | -1.82% | -2.08 | -3.65% | ACTIVE |
| 24 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,800.53 | 441.05 | -59.81 | -0.61% | -1.99% | -2.25 | -2.71% | ACTIVE |
| 25 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,792.34 | 5,382.46 | -13.01 | -0.13% | -2.08% | -2.34 | -4.20% | ACTIVE |
| 26 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 9,766.14 | 0.00 | 0.00% | -2.34% | -2.60 | -3.52% | ACTIVE |
| 27 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,756.18 | 4,010.33 | -19.73 | -0.20% | -2.44% | -2.70 | -8.08% | ACTIVE |
| 28 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,682.04 | 519.05 | -91.48 | -0.94% | -3.18% | -3.44 | -3.66% | ACTIVE |
| 29 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,647.24 | 45.48 | -36.62 | -0.38% | -3.53% | -3.79 | -6.82% | ACTIVE |
| 30 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,617.37 | 5,725.91 | 40.15 | 0.42% | -3.83% | -4.09 | -4.72% | ACTIVE |
| 31 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,600.57 | 0.44 | 2.38 | 0.02% | -3.99% | -4.25 | -4.80% | ACTIVE |
| 32 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,585.62 | 171.06 | 29.22 | 0.31% | -4.14% | -4.40 | -4.73% | ACTIVE |
| 33 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,571.50 | 0.00 | -59.04 | -0.61% | -4.29% | -4.55 | -6.08% | ACTIVE |
| 34 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,480.22 | 5,884.69 | 5.33 | 0.06% | -5.20% | -5.46 | -5.93% | ACTIVE |
| 35 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,442.25 | 0.00 | -82.23 | -0.86% | -5.58% | -5.84 | -7.30% | ACTIVE |
| 36 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,414.1, | 7,993.13 | 9.27 | 0.10% | -5.86% | -6.12 | -8.16% | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) | 총 거부 건수 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.19% | -1.25% | -0.75% | 631 | 32.52 | 0 |
| **Gemini Flash LLM (4)** | 4 | +0.18% | -2.14% | -1.34% | 60 | 16.26 | 3 |
| **공시 스타일 학습 (2)** | 2 | -0.49% | -3.91% | -3.91% | 44 | 34.61 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.03% | -2.06% | -2.44% | 93 | 46.43 | 17 |

- **그룹별 특이사항**: LLM 에이전트 그룹이 당일 평균 +0.18%로 소폭 반등하였으나 누적 기준으로는 코딩 기반 전략군이 최상위권(1위~4위)을 독점함. 공시 스타일 학습 및 대조군들은 에너지/금융 섹터의 큰 폭의 하락(-4% ~ -5% 대) 여파로 부진 지속.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 점수 (Regime Score)**: `1`
- **레짐 플래그 (Regime Flags)**: `C1: false, C2: false, C3: false, C4: true`
- **슬롯 및 자금 소모 (Heat)**: 활성 슬롯 `0개`, 자금 소모액 `$0.0` (최대 한도 `$350.0`, 소모율 `0.0%`)
- **성과 지표**: 평균 R 배수 `N/A`, 청산 거래수 `0`
- **리스크 노출도 (Exposure)**: SPY 상승 시 평균 노출도 `0.0%`, 하락 시 평균 노출도 `0.0%` (총 샘플 일수 12일)
- **행동 코드 분석**: 당일 모든 사이클에서 `SKIP_REGIME_OFF` 코드가 기록되며 시장의 방어적/리스크오프 레짐으로 인해 신규 잔차 모멘텀 매매 진입을 보류함.
- **가설 검증 결과**: 현행 리스크 필터 로직에 따라 약세/방어적 시장 환경에서 무분별한 매매를 엄격히 차단하고 현금을 유지함으로써 자본 손실을 방어하고 있음.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- **`coded_trend` (1번)**: MCD 매수($283.53) 후 종가 부근 분할 매도($284.29, +0.27%), AVGO 매수($345.21) 진입.
- **`coded_mean_rev` (2번)**: ADBE 익절(+1.34%), CRM 손절(-1.94%), PFE 손절(-1.94%), MRK 익절(+0.07%) 및 하락 섹터(XLU, XLE) 역발상 저점 매수 가동.
- **`llm_catalyst` (6번)**: PANW 호재(Jefferies 목표가 상향) 추종 매수($454.47) 후 손절매(-2.81%). ISRG 수술용 시스템 수주 모멘텀 신규 매수($401.02).

### 6.2 리스크 거부 및 제한 사유 (Rejections)
- **`ctrl_random` (10번)**: `2026-12-11T16:04:19Z` 시간대 CRM 매수 주문 발생했으나 `Max open positions (5) reached` 사유로 거부됨. 총 거부 건수 1건.

### 6.3 마찰 비용 상위 에이전트 (Friction Audit)
1. **`coded_mean_rev` (2번)**: 총 마찰 비용 `$138.70` (초기 자금 대비 `1.39%`, 총 체결 93회)
2. **`ctrl_random` (10번)**: 총 마찰 비용 `$123.31` (초기 자금 대비 `1.23%`, 총 체결 85회)
3. **`coded_sector` (4번)**: 총 마찰 비용 `$108.04` (초기 자금 대비 `1.08%`, 총 체결 77회)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 서킷 브레이커 위험군 모니터링 (Circuit Breaker Watch)
- **`megacap5_hold` (25번)**: 누적 수익률 -2.44%, 현재 낙폭(Current DD) `-7.69%`, 서킷 브레이커 버퍼 `2.31pp` (탈락선 -10%).
- **`coded_mean_rev` (2번)**: 누적 수익률 -5.58%, 현재 낙폭(Current DD) `-7.24%`, 서킷 브레이커 버퍼 `2.76pp`. 높은 매매 빈도와 마찰 비용 속 낙폭 심화 모니터링 필요.
- **`llm_macro` (7번)**: 누적 수익률 -5.86%, 현재 낙폭(Current DD) `-8.03%`, 서킷 브레이커 버퍼 `1.97pp`로 전 에이전트 중 가장 취약한 버퍼 기록 중.

### 7.2 다음 거래일 시장 대응 시나리오
- **일정 안내**: 다음 거래일은 `2026-12-14 Regular Session (09:30-16:00 ET)`임. 주말 간 매크로 뉴스 및 지정학적 이벤트에 따른 시가 개장 갭 변동성 주의.
- **관전 포인트**: 에너지 섹터(XOM, CVX)의 단기 과매도(RSI 10~17대) 반발 매수세 유입 여부와 기술주(QQQ, AVGO, META)의 상승 모멘텀 유지 여부를 중점 모니터링.
