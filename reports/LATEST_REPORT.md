# AI Trading Arena 일일 리포트 — Day 4/30 (2026-12-01)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 전반 레짐**: RISK-ON / BULLISH MOMENTUM 장세로 마감되었습니다. SPY는 전장 대비 +0.85% 상승한 739.15를 기록하며 5일 누적 +3.22% 상승 추세를 이어갔고, QQQ는 +1.84% 급등하며 강한 기술주 중심의 반등을 주도했습니다.
- **대회 성과 개요**: 전체 36개 에이전트 중 1개 에이전트(`megacap5_hold`)가 SPY 당일 수익률(+0.94%)을 상회했으며, 13개 에이전트가 랜덤 대조군(`ctrl_random`, +0.42%) 대비 우수한 누적 성과를 기록했습니다. 서킷 브레이커 발동이나 영구 탈락(`BLOWN_UP`) 에이전트는 발생하지 않았습니다(`halt_count: 0`, `blown_up_count: 0`).
- **주요 특징**: LLM 기반 에이전트 군(`Gemini Flash LLM`)이 평균 일일 수익률 +1.52%를 기록하며 상위권에 포진한 반면, 일부 코딩 기반 저변동성 및 평균회귀 전략은 체결 마찰 및 스톱로스로 인해 하락 압력을 받았습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 동향 (SPY, QQQ, TLT, GLD)
- **SPY (Broad Market ETF)**: 종가 739.15 (+0.85% 1D, +3.22% 5D). ORB High(736.17) 상향 돌파(+0.40%), 20일 이내 이동평균선(736.77) 상회(+0.32%), RSI(14) 63.1로 완만한 상승 모멘텀을 유지 중입니다. 52주 고점 대비 낙폭은 -11.75%입니다.
- **QQQ (Technology ETF)**: 종가 670.05 (+1.84% 1D, +5.81% 5D). ORB High(661.62)를 +1.27% 돌파하며 강세 주도, 20일선(664.51) 대비 +0.83% 위에 위치하며, RSI(14) 77.5로 단기 과매수 국면에 진입했습니다.
- **TLT (Fixed Income ETF)**: 종가 79.92 (-1.59% 1D, -2.19% 5D). ORB Low(80.37) 이탈(-0.45%), 20일선(80.34) 하회(-0.51%), RSI(14) 24.3으로 채권 금리 상승 압력 속 약세를 기록했습니다.
- **GLD (Commodity ETF)**: 종가 331.30 (-0.26% 1D, -0.32% 5D). ORB Low(334.61) 하향 이탈(-0.30%), 20일선(331.59) 부근에서 보합권 등락을 보였습니다.

### 2.2 시장 내부 지표 (Market Internals) 및 수급 스냅샷
- **시장 내부성**: 50일 이내 이동평균선 상단에 위치한 종목 비율(`breadth_above_sma50_pct`)은 45.3%이며, 단기 대 장기 변동성 비율(`rv10_rv60_ratio`)은 1.76으로 변동성이 확대되는 국면입니다.
- **상대 강도 상위 (RS vs SPY Top 5)**: MU (+10.47), PLTR (+10.41), INTC (+9.03), AMD (+8.68), AVGO (+8.24)
- **상대 강도 하위 (RS vs SPY Bottom 5)**: ABBV (-3.76), WMT (-3.98), MCD (-4.09), KO (-4.80), MSFT (-5.28)
- **RSI 과매수/과매도**: 과매수(RSI > 70) 구간에는 AVGO (84.0), AMD (81.4), SMH (79.5), QQQ (77.5), META (75.4) 등이 포진했고, 과매도(RSI < 30) 구간에는 JNJ (13.0), NKE (12.6), MCD (8.8), V (23.9), MSFT (28.7) 등이 위치했습니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | Agent ID | 에이전트 이름 | 전략 그룹 | 자산총액 ($) | 현금 ($) | 당일 PnL ($) | 당일 (%) | 누적 PnL ($) | 누적 수익률 (%) | VS SPY (pp) | MDD (%) | 총 체결 | 승률 (%) | 수익팩터 | 상태 |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,559.50 | 493.42 | 72.63 | +0.69 | 559.50 | +5.59 | +0.61 | -1.99 | 5 | N/A | N/A | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,497.59 | 193.17 | 97.87 | +0.94 | 497.59 | +4.98 | 0.00 | -0.79 | 1 | N/A | N/A | ACTIVE |
| 3 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,361.22 | 569.91 | 61.27 | +0.59 | 361.22 | +3.61 | -1.37 | -0.76 | 17 | 83.3 | 37.65 | ACTIVE |
| 4 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,334.58 | 2,603.61 | 299.16 | +2.98 | 334.58 | +3.35 | -1.63 | -0.49 | 11 | 100.0 | ∞ | ACTIVE |
| 5 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,281.85 | 493.41 | 87.42 | +0.86 | 281.85 | +2.82 | -2.16 | -1.06 | 5 | N/A | N/A | ACTIVE |
| 6 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,229.56 | 2,467.42 | 213.58 | +2.13 | 229.56 | +2.30 | -2.68 | -0.59 | 5 | N/A | N/A | ACTIVE |
| 7 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,167.04 | 0.00 | -3.77 | -0.04 | 167.04 | +1.67 | -3.31 | -1.00 | 9 | 50.0 | 1.94 | ACTIVE |
| 8 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,163.68 | 2,377.31 | 140.09 | +1.40 | 163.68 | +1.64 | -3.34 | -0.67 | 12 | 50.0 | 1.01 | ACTIVE |
| 9 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,124.21 | 1,959.85 | 94.96 | +0.95 | 124.21 | +1.24 | -3.74 | -0.47 | 14 | 60.0 | 1.76 | ACTIVE |
| 10 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,111.25 | 10,111.25 | 0.00 | 0.00 | 111.25 | +1.11 | -3.87 | -0.01 | 2 | 100.0 | ∞ | ACTIVE |
| 11 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,095.95 | 8,498.94 | 95.71 | +0.96 | 95.95 | +0.96 | -4.02 | -0.23 | 1 | N/A | N/A | ACTIVE |
| 12 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,094.59 | 2,697.91 | 13.44 | +0.13 | 94.59 | +0.95 | -4.03 | -0.38 | 5 | N/A | N/A | ACTIVE |
| 13 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,067.51 | 6,097.37 | 55.32 | +0.55 | 67.51 | +0.68 | -4.30 | -0.26 | 2 | N/A | N/A | ACTIVE |
| 14 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 10,042.10 | 4,063.11 | 50.99 | +0.51 | 42.10 | +0.42 | -4.56 | -1.05 | 21 | 66.7 | 2.85 | ACTIVE |
| 15 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,041.46 | 493.48 | 16.19 | +0.16 | 41.46 | +0.41 | -4.57 | -1.32 | 5 | N/A | N/A | ACTIVE |
| 16 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,032.53 | 10,032.53 | 0.00 | 0.00 | 32.53 | +0.33 | -4.65 | -0.18 | 12 | 83.3 | 12.49 | ACTIVE |
| 17 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 10,030.86 | 6,117.85 | 13.18 | +0.13 | 30.86 | +0.31 | -4.67 | -0.19 | 10 | 100.0 | ∞ | ACTIVE |
| 18 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,024.19 | 10,024.19 | 24.19 | +0.24 | 24.19 | +0.24 | -4.74 | -0.13 | 2 | 100.0 | ∞ | ACTIVE |
| 19 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 10,016.05 | 10,016.05 | 35.14 | +0.35 | 16.05 | +0.16 | -4.82 | -0.33 | 10 | 40.0 | 1.44 | ACTIVE |
| 20 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,010.33 | 3,971.59 | 21.89 | +0.22 | 10.33 | +0.10 | -4.88 | -0.70 | 11 | 25.0 | 0.37 | ACTIVE |
| 21 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,009.88 | 6,402.53 | -30.56 | -0.30 | 9.88 | +0.10 | -4.88 | -0.41 | 3 | N/A | N/A | ACTIVE |
| 22 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | -4.98 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 23 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | -4.98 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 24 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | -4.98 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 25 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | -4.98 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 26 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | -4.98 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 27 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | 0.00 | -3.63 | -0.04 | -5.02 | -0.06 | 2 | 0.0 | 0.00 | ACTIVE |
| 28 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 9,983.27 | -4.22 | -0.04 | -16.73 | -0.17 | -5.15 | -0.17 | 12 | 0.0 | 0.00 | ACTIVE |
| 29 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,977.96 | 2,024.79 | -89.60 | -0.89 | -22.04 | -0.22 | -5.20 | -2.58 | 26 | 36.4 | 0.87 | ACTIVE |
| 30 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,963.79 | 3,241.32 | -20.43 | -0.20 | -36.21 | -0.36 | -5.34 | -0.62 | 5 | N/A | N/A | ACTIVE |
| 31 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,918.34 | 0.00 | -80.74 | -0.81 | -81.66 | -0.82 | -5.80 | -2.83 | 9 | 0.0 | 0.00 | ACTIVE |
| 32 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,910.07 | 3,995.85 | -49.67 | -0.50 | -89.93 | -0.90 | -5.88 | -0.98 | 4 | N/A | N/A | ACTIVE |
| 33 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,895.87 | 6,134.52 | -59.16 | -0.59 | -104.13 | -1.04 | -6.02 | -1.27 | 6 | 0.0 | 0.00 | ACTIVE |
| 34 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,868.73 | 493.41 | -125.87 | -1.26 | -131.27 | -1.31 | -6.29 | -2.13 | 5 | N/A | N/A | ACTIVE |
| 35 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,857.96 | 2,297.12 | -94.76 | -0.95 | -142.04 | -1.42 | -6.40 | -1.83 | 6 | 0.0 | 0.00 | ACTIVE |
| 36 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,807.91 | 493.49 | -96.91 | -0.98 | -192.09 | -1.92 | -6.90 | -2.26 | 5 | N/A | N/A | ACTIVE |

---

## 4. 전략군별 성과 비교
- **Gemini Flash LLM (4개 에이전트)**:
  - 평균 당일 수익률: `+1.52%` | 평균 누적 수익률: `+1.65%` (중앙값: `+1.63%`)
  - 최고 성과: `6. News & Catalyst Trader (Gemini Flash)` (+3.35%)
  - 최저 성과: `8. Cautious Risk-First Trader (Gemini Flash)` (+0.00%)
  - 총 체결 17건, 평균 마찰비용 $5.06, 총 리거절 3건. 뉴스 및 촉매 기반 트레이딩이 강세장에서 강력한 알파를 창출했습니다.
- **코딩 기반 (27개 에이전트)**:
  - 평균 당일 수익률: `-0.00%` | 평균 누적 수익률: `+0.23%` (중앙값: `+0.10%`)
  - 최고 성과: `26. Cross-Sectional 5D Short Reversal` (+3.61%)
  - 최저 성과: `24. Low-Volatility Stock Anomaly` (-1.92%)
  - 총 체결 181건, 평균 마찰비용 $9.10, 총 리거절 0건. 전략별로 양극화가 뚜렷하며, 숏 리버설과 밸류 모멘텀은 선방했으나 저변동성 및 평균회귀 전략군은 부진했습니다.
- **공시 스타일 학습 (2개 에이전트)**:
  - 평균 당일 수익률: `-0.43%` | 평균 누적 수익률: `+0.42%` (중앙값: `+0.42%`)
  - 최고 성과: `12. Congress Style (House PTR Pattern)` (+1.67%)
  - 최저 성과: `11. Berkshire Style (13F Pattern)` (-0.82%)
  - 총 체결 18건, 평균 마찰비용 $14.19, 총 리거절 0건.
- **SPY / 랜덤 / 대조군 (3개 에이전트)**:
  - 평균 당일 수익률: `+0.71%` | 평균 누적 수익률: `+3.66%` (중앙값: `+4.98%`)
  - 최고 성과: `25. Mega-Cap Top-5 Buy & Hold (Control)` (+5.59%)
  - 최저 성과: `10. Random Trader (Luck Control)` (+0.42%)
  - 총 체결 27건, 평균 마찰비용 $15.17, 총 리거절 5건. 대형주 바이앤홀드 전략이 시장 상승분을 온전히 향유했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 점수 및 플래그**: `regime_score: 0`, 플래그 `C1: false, C2: false, C3: false, C4: false`
- **슬롯 및 자금 집행**: 활성 슬롯 `0개`, 현재 투입 자본(Heat) `$0.0` (한도 `$350.0`), 자산 대비 비중 `0.0%` (한도 `3.5%`). 평균 R `N/A`, 청산 거래수 `0`.
- **행동 코드 및 노출도**: 당일 모든 사이클(13회)에서 `SKIP_REGIME_OFF` 코드가 기록되었으며, SPY 상승 시 평균 노출도 `0.0%`, 하락 시 평균 노출도 `0.0%` (총 샘플 4일).
- **가설 검증 해석**: 시장이 RISK-ON / BULLISH MOMENTUM 레짐임에도 불구하고, 14번 에이전트의 잔차 모멘텀 필터 및 레짐 조건(C1~C4)이 충족되지 않아 현금 보유 상태를 유지하고 있습니다. 과도한 필터링으로 인해 상승장 참여 기회를 상실했으나, 전략 고유의 자본 보존 규칙에 충실히 작동 중입니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 매매 복기
- **성공적 청산 (Take Profit / Profit Taking)**: LLM 캐탈리스트 에이전트(`llm_catalyst`)가 NVDA, PLTR, AVGO 등에서 각각 +5.17%, +5.38%, +6.21%의 실현 수익을 기록하며 상승장 모멘텀을 효과적으로 활용했습니다.
- **손절 발동 (Stop Loss)**: 코딩 기반 평균회귀 에이전트(`coded_mean_rev`)가 KO, MCD, ADBE, NKE 등에서 인트라바 저가 이탈로 인해 -1.94% ~ -2.67% 손실률로 스톱로스가 체결되었습니다.

### 6.2 리스크 거부 (Rejections) 감사
- **최대 포지션 제한 도달**: 
  - `llm_catalyst` 에이전트가 20:04, 19:30, 20:00 UTC에 AMD 매수 시도 시 최대 오픈 포지션 한도(5개) 도달로 인해 3회 거부(`Max open positions (5) reached`)되었습니다.
  - `ctrl_random` 에이전트가 GS, ADBE, PLTR, MRK 매수 시도 시 포지션 한도 도달로 인해 5회 거부(`Max open positions (5) reached`)되었습니다.
- 리스크 관리 시스템이 포지션 집중도를 적절히 통제하고 있음을 확인했습니다.

### 6.3 거래 마찰 비용 상위 3개 에이전트
1. **2. Mean Reversion (RSI / Bollinger)**: 총 마찰비용 `$39.29` (초기 자본의 `0.39%`), 총 체결 `26회`
2. **10. Random Trader (Luck Control)**: 총 마찰비용 `$32.01` (초기 자본의 `0.32%`), 총 체결 `21회`
3. **26. Cross-Sectional 5D Short Reversal**: 총 마찰비용 `$25.55` (초기 자본의 `0.26%`), 총 체결 `17회`
- 빈번한 매매로 인한 스프레드 및 슬리피지(5 bps) 비용이 누적되고 있으나, 정상적인 실행 범위 내에 있습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 지속성 모니터링
- SPY(739.15)와 QQQ(670.05)가 단기 과매수 영역(QQQ RSI 77.5)에 진입한 상태에서, 상승 추세가 이어질지 또는 차익실현 매물이 출회될지 관찰합니다.
- 채권 시장(TLT)의 약세 지속 여부와 금리 변동이 대형 기술주 및 경기민감주에 미치는 영향을 모니터링합니다.

### 7.2 에이전트별 리스크 집중 구간 점검
- 14번 `claude_rmp` 에이전트의 레짐 플래그 전환 여부 및 신규 포지션 진입 시점 관찰.
- 하위권 에이전트(`low_vol_anomaly`, `high52_anchor`, `regime_beta_switch`)들의 미실현 손실 확대에 따른 서킷 브레이커 근접 여부(현재 최저 버퍼 7.91pp)를 지속 모니터링합니다.
