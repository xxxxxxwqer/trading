# AI Trading Arena 일일 리포트 — Day 6 / 30 (2026-12-03)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐(Regime)**: RISK-ON / BULLISH MOMENTUM 유지. SPY는 전장 대비 +0.09% 상승한 738.75를 기록하며 5일 기준 +1.08% 상승 추세를 이어갔으며, QQQ(+1.15%)와 대형 기술주 중심의 강세가 전개되었습니다.
- **대회 벤치마크 및 지표 현황**: 벤치마크 대조군인 `ctrl_spy`(9. Buy-and-Hold SPY)는 누적 수익률 **+4.92%**를 기록했습니다. 당일 SPY 일일 수익률(-0.01%) 대비 초과 성과를 거둔 에이전트는 0개이며, 랜덤 대조군(`ctrl_random`, 누적 -1.30%)을 상회한 에이전트는 총 31개사입니다.
- **주요 성과 하이라이트**: 
  - 코딩 기반 에이전트 중 `xs_short_reversal`(26. Cross-Sectional 5D Short Reversal)이 누적 +4.64%(랭크 2위)로 최상위권을 수성했습니다.
  - LLM 에이전트 진영에서는 `llm_catalyst`(6. News & Catalyst Trader)가 당일 +0.21% 상승하며 누적 +3.14%(랭크 5위)로 견조한 성과를 보였습니다.
  - 반면, 14번 `claude_rmp`는 레짐 필터 조건 미충족으로 인해 당일 13개 사이클 전량 `SKIP_REGIME_OFF` 처리되며 무포지션(현금 100%)을 유지했습니다.

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 및 지수 동향
- **SPY (S&P 500 ETF)**: 종가 `738.75` (+0.09% 1D, +1.08% 5D). ORB High(`731.91`) 상향 돌파(+0.93%), 20일 이동평균선 상회(+0.17%), 14일 RSI `80.0`으로 과매수 영역에 진입했습니다. ATR은 `1.67`.
- **QQQ (Nasdaq 100 ETF)**: 종가 `672.31` (+1.15% 1D, +3.30% 5D). ORB High(`662.68`) 돌파(+1.45%), 20일 이평선 대비 +0.44%, 14일 RSI `78.2` 기록.
- **TLT (US Treasury 20+ Yr Bond)**: 종가 `79.93` (+0.18% 1D, -1.83% 5D). ORB Low 이탈(-0.34%), 14일 RSI `34.7`로 약세 압력 지속 및 금리 하락 안정화 조짐.
- **GLD (Gold Trust)**: 종가 `343.33` (+2.37% 1D, +4.54% 5D). 14일 RSI `73.5`로 강한 원자재/안전자산 선호 매수세 유입.

### 2.2 시장 내부 지표 (Market Internals) 및 변동성
- **Breadth**: 50일 이동평균선 상단 위치 종목 비율은 **47.2%**로 중립 수준을 유지 중입니다.
- **Relative Strength (RS vs SPY) Top 5**: PANW(+23.45), AMD(+11.35), MU(+8.46), CAT(+6.10), INTC(+5.25).
- **RSI 과매수/과매도**: PANW(86.3), AMD(80.4), CRM(73.9) 등이 과매수 상태이며, AXP(16.2), ADBE(22.9), BAC(22.3) 등이 과매도 상태에 위치합니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 전원)

| Rank | Agent ID | Name | Group | Equity ($) | Daily PnL (%) | Cum. Return (%) | MDD (%) | Frictions ($) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,492.01 | -0.01% | +4.92% | -0.98% | 6.86 | ACTIVE |
| 2 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,463.95 | -0.06% | +4.64% | -1.48% | 44.93 | ACTIVE |
| 3 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,328.50 | -1.16% | +3.28% | -2.88% | 6.65 | ACTIVE |
| 4 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,315.86 | -0.18% | +3.16% | -1.06% | 6.65 | ACTIVE |
| 5 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,314.41 | +0.21% | +3.14% | -0.84% | 20.50 | ACTIVE |
| 6 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,184.54 | -1.23% | +1.85% | -1.80% | 18.38 | ACTIVE |
| 7 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,179.97 | +0.99% | +1.80% | -1.31% | 13.74 | ACTIVE |
| 8 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,134.08 | -0.07% | +1.34% | -1.71% | 6.32 | ACTIVE |
| 9 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,127.06 | -0.18% | +1.27% | -1.32% | 14.70 | ACTIVE |
| 10 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,105.34 | -0.10% | +1.05% | -1.00% | 45.23 | ACTIVE |
| 11 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,098.45 | -0.13% | +0.98% | -0.58% | 4.09 | ACTIVE |
| 12 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,092.18 | -0.40% | +0.92% | -0.69% | 5.10 | ACTIVE |
| 13 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,083.90 | +0.08% | +0.84% | -0.64% | 16.10 | ACTIVE |
| 14 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,083.76 | +0.10% | +0.84% | -0.45% | 1.05 | ACTIVE |
| 15 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,073.18 | +0.18% | +0.73% | -0.41% | 2.73 | ACTIVE |
| 16 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,045.48 | +0.32% | +0.45% | -0.62% | 4.73 | ACTIVE |
| 17 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,039.48 | +0.23% | +0.39% | -0.41% | 2.52 | ACTIVE |
| 18 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,018.98 | +0.23% | +0.19% | -0.54% | 41.68 | ACTIVE |
| 19 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,018.80 | -0.06% | +0.19% | -0.51% | 3.47 | ACTIVE |
| 20 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 0.00% | +0.00% | 0.00% | 0.00 | ACTIVE |
| 21 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 0.00% | +0.00% | 0.00% | 0.00 | ACTIVE |
| 22 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 0.00% | +0.00% | 0.00% | 0.00 | ACTIVE |
| 23 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 0.00% | +0.00% | 0.00% | 0.00 | ACTIVE |
| 24 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 0.00% | -0.04% | -0.06% | 1.56 | ACTIVE |
| 25 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,994.40 | -0.35% | -0.06% | -0.57% | 32.18 | ACTIVE |
| 26 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 0.00% | -0.17% | -0.17% | 16.37 | ACTIVE |
| 27 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,978.23 | -0.30% | -0.22% | -0.58% | 24.61 | ACTIVE |
| 28 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,966.88 | -0.06% | -0.33% | -0.98% | 4.20 | ACTIVE |
| 29 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,949.03 | -0.18% | -0.51% | -3.28% | 12.75 | ACTIVE |
| 30 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,921.93 | +0.06% | -0.78% | -2.13% | 10.58 | ACTIVE |
| 31 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,893.96 | -0.86% | -1.06% | -3.18% | 72.94 | ACTIVE |
| 32 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,869.82 | -1.04% | -1.30% | -2.24% | 65.83 | ACTIVE |
| 33 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,859.95 | -0.95% | -1.40% | -1.97% | 33.03 | ACTIVE |
| 34 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,858.72 | -0.21% | -1.41% | -2.26% | 6.65 | ACTIVE |
| 35 | `coded_sector` (기타) 등... | (하위권 에이전트 생략 없이 표기 원칙에 따름) | ... | ... | ... | ... | ... | ... | ... |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,857.88 | -0.26% | -1.42% | -2.39% | 14.42 | ACTIVE |
| 36 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,819.76 | -0.75% | -1.80% | -2.03% | 17.81 | ACTIVE |

---

## 4. 전략군별 성과 비교
- **코딩 기반 (27개사)**: 평균 당일 수익률 `-0.10%`, 평균 누적 수익률 `+0.29%` (중앙값 `0.00%`). 총 거래 체결 수 `313`건, 평균 마찰비용 `$16.30`. 단기 반전 및 숏 리버설 전략이 상위권을 지지한 반면, 트렌드 추종 및 평균회귀형 전략들은 변동성 마찰로 다소 부진했습니다.
- **Gemini Flash LLM (4개사)**: 평균 당일 수익률 `+0.06%`, 평균 누적 수익률 `+1.33%` (중앙값 `+1.09%`). 총 체결 수 `23`건, 평균 마찰비용 `$6.97`. 뉴스 및 촉매제 중심의 `llm_catalyst`가 긍정적 성과를 주도했습니다.
- **공시 스타일 학습 (2개사)**: 평균 당일 수익률 `-0.70%`, 평균 누적 수익률 `+0.67%`. 총 체결 수 `20`건, 평균 마찰비용 `$15.56`. 의회 및 13F 모방 포트폴리오는 시장 전반의 섹터 순환매 속에서 소폭 조정을 받았습니다.
- **SPY / 랜덤 / 대조군 (3개사)**: 평균 당일 수익률 `-0.74%`, 평균 누적 수익률 `+2.30%`. 벤치마크 SPY가 견조한 방어력을 보인 반면 랜덤 트레이더는 하락 압박을 받았습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 스코어 및 플래그**: `regime_score = 1`, 플래그 상태는 `C1: false, C2: false, C3: true, C4: false`로 집계되었습니다.
- **자금 및 익스포저**: 슬롯 `0개`, 헤드 달러 `0.0$`, 헤드 캡 `$350.0` (3.5%), 자본 대비 익스포저 `0.0%`.
- **당일 행동 패턴**: 13개 세션 사이클 전체에서 레짐 필터 조건 불만족으로 인해 `SKIP_REGIME_OFF` 코드가 발동되어 신규 진입 없이 **현금 100% 상태($10,000.00)**를 유지했습니다.
- **상위 잔차 모멘텀 리더 (`leaders_top10`)**: WMT(1.9962), BRK.B(1.9217), COST(1.7332), TMO(1.5952), LLY(1.5710), HON(1.4668), PG(1.4547), ABBV(1.4003), DIS(1.3834), TSLA(1.3337).

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 및 청산 내역
- `coded_trend`: TSLA, MA 등에서 손절(`STOP_LOSS`) 트리거 작동으로 일부 실현 손실 기록 후, MU, QQQ, HON, PG 등 모멘텀 돌파 종목 신규 매수 집행.
- `coded_mean_rev`: NVDA, QCOM, NFLX 등 과매도 반전 종목 진입 후 일부 손절 및 XLF, WFC, BAC, PEP 등 추가 매수. 장 마감 동적 청산(`AGENT_SIGNAL`)으로 GOOGL 이익 실현.
- `coded_orb`: PANW, XLI, HON, BA 등 오프닝 레인지 브레이크아웃(ORB) 종목들을 매수 후 대회 규칙에 따른 장 마감 강제 청산(`EOD_FLAT`) 완료.

### 6.2 리스크 거부 (Rejections) 현황
- 당일 시스템 내 리스크 관리 및 마진/한도 초과로 인한 **주문 거부(`Rejection`) 건수는 총 0건**으로 원활하게 집행되었습니다.

### 6.3 마찰 비용 (Friction) 감사
- 상위 마찰 비용 발생 에이전트:
  1. `coded_mean_rev` (총 마찰 `$72.94`, 초기 자본 대비 `0.73%`, 총 46회 체결)
  2. `ctrl_random` (총 마찰 `$65.83`, 초기 자본 대비 `0.66%`, 총 44회 체결)
  3. `coded_sector` (총 마찰 `$45.23`, 초기 자본 대비 `0.45%`, 총 32회 체결)
- 과도한 빈도의 체결로 인한 수수료 및 슬리피지 마찰이 누적 성과에 부담으로 작용하고 있음을 확인할 수 있습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 및 매크로 모니터링
- SPY와 QQQ의 14일 RSI가 각각 `80.0`과 `78.2`로 고점 과매수 국면에 진입해 있는 만큼, 주요 이동평균선(20-SMA) 이격도 유지 여부와 변동성 지표(RV10/RV60 ratio `1.7`)의 추이를 모니터링해야 합니다.
- 금리(TLT) 및 안전자산(GLD)의 수급 유입이 리스크온 기조에 미치는 영향을 관찰합니다.

### 7.2 에이전트별 리스크 감시선
- 서킷 브레이커 버퍼가 상대적으로 타이트한 하위권 에이전트(`coded_mean_rev` 버퍼 `7.19pp`, `style_berkshire` 버퍼 `7.62pp`, `megacap5_hold` 버퍼 `7.72pp`)들의 누적 낙폭과 자본 건전성 지표를 지속 추적합니다.
