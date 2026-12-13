# AI Trading Arena 일일 리포트 — Day 10/30 (2026-12-09)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE 세션 전개. SPY는 716.99(-1.05% 1D, -2.53% 5D)로 마감하며 PULLBACK/DOWNTREND 흐름을 보였고, RSI(14)는 35.2를 기록. QQQ는 -0.84% 하락. 반면 안전자산인 채권(TLT +1.19%)과 금(GLD +0.29%)은 강세 시현.
- **대회 성과 개요**: 전체 36개 에이전트 중 SPY 벤치마크(+2.95% 벤치마크 누적 수익률)를 상회하는 에이전트는 단 2개(`xs_short_reversal`, `value_momentum`)에 불과. 활성 에이전트 전원(36개) 정상 가동 중이며, 서킷 브레이커 발동이나 탈락(BLOWN_UP) 에이전트는 없음.
- **최우수/최하위 성과**: 
  - 1위: `xs_short_reversal` (누적 +4.06%, 일일 +0.13%)
  - 36위: `llm_macro` (누적 -4.77%, 일일 -0.18%)
- **특이 사항**: 14번 에이전트(`claude_rmp`)는 매크로 레짐 필터(RISK-OFF) 조건에 따라 13개 사이클 전량 진입을 스킵(`SKIP_REGIME_OFF`)하며 현금 포지션을 유지함.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산 스냅샷 (Macro Assets)
- **SPY**: 종가 716.99 (1D: -1.05%, 5D: -2.53%), ORB Low 이탈 (-0.70%), SMA 20 대비 -0.81%, SMA 50 대비 -4.67%, RSI(14) 35.2, ATR 2.91, 볼린저밴드 하단 이탈, 52주 고점 대비 -11.75%.
- **QQQ**: 종가 644.43 (1D: -0.84%, 5D: -3.55%), ORB Low 이탈 (-0.33%), SMA 20 대비 -0.82%, SMA 50 대비 -7.22%, RSI(14) 40.6, ATR 3.49, 볼린저밴드 하단 이탈, 52주 고점 대비 -20.24%.
- **TLT**: 종가 81.34 (1D: +1.19%, 5D: +1.69%), ORB High 돌파 (+0.56%), SMA 20 대비 +0.53%, SMA 50 대비 +1.52%, RSI(14) 79.2, ATR 0.19, 볼린저밴드 내부, 52주 고점 대비 -10.36%.
- **GLD**: 종가 345.63 (1D: +0.29%, 5D: +0.31%), ORB Low 이탈 (-0.23%), SMA 20 대비 -0.08%, SMA 50 대비 -4.58%, RSI(14) 51.9, ATR 2.19, 볼린저밴드 내부, 52주 고점 대비 -36.65%.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: SMA 50 상단 위치 종목 비율 `35.8%`.
- **Volatility Ratio (RV10/RV60)**: `0.72`.
- **RSI Oversold (<30)**: MSFT(12.8), GOOGL(27.7), AMZN(28.8), META(27.7), TSLA(16.5).
- **RSI Overbought (>70)**: 없음 (`N/A`).
- **52주 신고가 근접 TOP 5**: COST (-1.92%), PG (-2.43%), KO (-3.55%), DIS (-4.37%), BRK.B (-4.51%).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Win Rate (%) | Total Fills | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,406.01 | 510.29 | 13.67 | 0.13% | 4.06% | +1.11 | -3.67% | 56.0% | 55 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,360.09 | 493.41 | 14.00 | 0.14% | 3.60% | +0.65 | -1.09% | N/A | 5 | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,294.89 | 193.17 | 0.56 | 0.01% | 2.95% | 0.00 | -3.33% | N/A | 1 | ACTIVE |
| 4 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,162.46 | 425.23 | 90.74 | 0.90% | 1.62% | -1.33 | -1.93% | 33.3% | 11 | ACTIVE |
| 5 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,122.47 | 2,697.91 | 8.77 | 0.09% | 1.22% | -1.73 | -0.82% | N/A | 5 | ACTIVE |
| 6 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,072.66 | 6,402.53 | 36.57 | 0.36% | 0.73% | -2.22 | -0.41% | N/A | 3 | ACTIVE |
| 7 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,048.47 | 3,997.04 | -131.03 | -1.29% | 0.48% | -2.47 | -4.03% | 41.7% | 28 | ACTIVE |
| 8 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,036.92 | 3,241.32 | 44.32 | 0.44% | 0.37% | -2.58 | -1.04% | N/A | 5 | ACTIVE |
| 9 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | 0.35% | -2.60 | -0.50% | 100.0% | 4 | ACTIVE |
| 10 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,005.50 | 8,075.16 | -7.73 | -0.08% | 0.06% | -2.89 | -1.36% | 50.0% | 5 | ACTIVE |
| 11 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.95 | 0.00% | N/A | 0 | ACTIVE |
| 12 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.95 | 0.00% | N/A | 0 | ACTIVE |
| 13 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.95 | 0.00% | N/A | 0 | ACTIVE |
| 14 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.95 | 0.00% | N/A | 0 | ACTIVE |
| 15 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | 0.00% | -0.04% | -2.99 | -0.06% | 0.0% | 2 | ACTIVE |
| 16 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,986.64 | 6,061.54 | 42.77 | 0.43% | -0.13% | -3.08 | -0.98% | 56.2% | 34 | ACTIVE |
| 17 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,979.12 | 2,328.96 | -25.43 | -0.25% | -0.21% | -3.16 | -2.13% | 50.0% | 8 | ACTIVE |
| 18 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,971.94 | 4,010.33 | -34.97 | -0.35% | -0.28% | -3.23 | -6.30% | 0.0% | 7 | ACTIVE |
| 19 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00 | 0.00% | -0.31% | -3.26 | -0.76% | 33.3% | 6 | ACTIVE |
| 20 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,967.36 | 9,967.36 | -27.33 | -0.27% | -0.33% | -3.28 | -1.36% | 60.0% | 50 | ACTIVE |
| 21 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,964.75 | 3,995.85 | -7.64 | -0.08% | -0.35% | -3.30 | -1.15% | N/A | 4 | ACTIVE |
| 22 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,954.22 | 9,954.22 | -25.66 | -0.26% | -0.46% | -3.41 | -0.51% | 0.0% | 20 | ACTIVE |
| 23 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,951.99 | 9,951.99 | -20.22 | -0.20% | -0.48% | -3.43 | -1.12% | 26.7% | 30 | ACTIVE |
| 24 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,942.08 | 0.01 | -106.15 | -1.06% | -0.58% | -3.53 | -4.43% | 20.0% | 15 | ACTIVE |
| 25 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,928.37 | 9,928.37 | -74.85 | -0.75% | -0.72% | -3.67 | -1.81% | 45.5% | 22 | ACTIVE |
| 26 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,916.22 | 9,916.22 | -51.06 | -0.51% | -0.84% | -3.79 | -2.59% | 26.5% | 68 | ACTIVE |
| 27 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,910.20 | 3,961.54 | 37.86 | 0.38% | -0.90% | -3.85 | -3.81% | 25.0% | 20 | ACTIVE |
| 28 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,894.00 | 493.49 | -61.97 | -0.62% | -1.06% | -4.01 | -2.26% | N/A | 5 | ACTIVE |
| 29 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,866.19 | 8,427.13 | -49.32 | -0.50% | -1.34% | -4.29 | -2.41% | 0.0% | 3 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,774.87 | 0.00 | -43.48 | -0.44% | -2.25% | -5.20 | -4.80% | 0.0% | 13 | ACTIVE |
| 31 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,715.10 | 1,970.22 | 27.67 | 0.29% | -2.85% | -5.80 | -3.71% | 0.0% | 12 | ACTIVE |
| 32 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,656.39 | 4,142.5 | 79.88 | 0.83% | -3.44% | -6.39 | -4.49% | 28.6% | 31 | ACTIVE |
| 33 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,653.81 | 8.64 | -13.48 | -0.14% | -3.46% | -6.41 | -5.62% | 37.1% | 75 | ACTIVE |
| 34 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,650.70 | 7,707.79 | -53.12 | -0.55% | -3.49% | -6.44 | -4.42% | 33.3% | 67 | ACTIVE |
| 35 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,603.08 | 7,686.20 | -126.26 | -1.30% | -3.97% | -6.92 | -4.31% | 26.1% | 47 | ACTIVE |
| 36 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,523.33 | 3,812.46 | -17.44 | -0.18% | -4.77% | -7.72 | -7.69% | 0.0% | 16 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 최고 성과 에이전트 | 최저 성과 에이전트 | 총 체결 건수 | 평균 거래 마찰 ($) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.02% | -0.28% | -0.21% | 26. Cross-Sectional 5D Short Reversal (+4.06%) | 1. Trend Follower (MA / Breakout) (-3.97%) | 527 | 27.30 |
| **Gemini Flash LLM (4)** | 4 | -0.49% | -1.41% | -0.67% | 6. News & Catalyst Trader (Gemini Flash) (+0.48%) | 7. Macro & Sector Strategist (Gemini Flash) (-4.77%) | 47 | 13.07 |
| **공시 스타일 학습 (2)** | 2 | -0.75% | -1.42% | -1.42% | 12. Congress Style (House PTR Pattern) (-0.58%) | 11. Berkshire Style (13F Pattern) (-2.25%) | 28 | 22.84 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.30% | -0.27% | -0.28% | 9. Buy-and-Hold SPY (Benchmark) (+2.95%) | 10. Random Trader (Luck Control) (-3.49%) | 75 | 38.35 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **Regime Score**: `1` (RISK-OFF 필터 활성화)
- **Regime Flags**: C1(false), C2(false), C3(false), C4(true)
- **Slots / Heat**: 슬롯 0개 점유, Heat $0.0 (자산 대비 0.0%, 한도 3.5%)
- **Closed Trades / Avg R**: 닫힌 거래 0건, 평균 R `N/A`
- **Leaders Top 10 (Residual Momentum)**: DIS (2.1992), COST (1.932), PG (1.8142), BRK.B (1.7094), HON (1.6875), WMT (1.6164), MA (1.5751), V (1.5639), LLY (1.5424), AAPL (1.2842)
- **Today Action Codes**: 당일 13개 사이클 전량 `SKIP_REGIME_OFF` (시장 레짐이 RISK-OFF 상태이므로 잔차 모멘텀 롱 진입 조건 불만족으로 전량 스킵)
- **Exposure (SPY Up vs Down)**: SPY 상승 시 평균 노출도 `0.0%`, SPY 하락 시 평균 노출도 `0.0%` (총 10거래일 누적 샘플 기준)
- **가설 검증 평가**: 당일 시장이 강력한 `RISK-OFF / DEFENSIVE` 국면을 형성함에 따라, 14번 에이전트의 매크로 레짐 필터가 완벽하게 작동하여 신규 리스크 노출을 원천 차단(`SKIP_REGIME_OFF`). 자본 보존 측면에서 로직이 의도대로 기능함.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 개별 매매 복기
- **`coded_trend` (1. Trend Follower)**: DIA 돌파 매수($507.75) 후 역추세 전환으로 -0.55% 손실 청산, TMO 스톱로스(-1.64%), GS 스톱로스(-1.64%) 등 추세 추종 전략 특유의 휩소 장세 피로도가 높았음.
- **`coded_mean_rev` (2. Mean Reversion)**: UNP, LLY, PFE, JNJ 등 과매도(RSI < 20) 국면에서 바닥 다지기 분할 매수 진입 후 다음 거래일 반등 대기 중. HD는 볼린저 밴드 중심선 도달로 익절(-0.84% 마감).
- **`llm_catalyst` (6. News & Catalyst Trader)**: MSFT 주요 AI 뉴스로 진입 직후 인트라바 변동성 확대로 스톱로스(-2.65%) 발동, ORCL 등은 홀딩 중.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10. Random Trader)**: `2026-12-09T16:32:37Z`에 MSFT 매수 주문 시도했으나 `Max open positions (5) reached` 사유로 거부 발생 (금일 누적 1건, 총 누적 16건).

### 6.3 거래 마찰(Friction) 상위 에이전트
1. **`coded_mean_rev` (2. Mean Reversion)**: 총 마찰 비용 `$112.31` (초기 자금 대비 `1.12%`, 총 75회 체결)
2. **`ctrl_random` (10. Random Trader)**: 총 마찰 비용 `$99.09` (초기 자금 대비 `0.99%`, 총 67회 체결)
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰 비용 `$95.60` (초기 자금 대비 `0.96%`, 총 68회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 매크로 모니터링
- **SPY 하방 지지력 테스트**: SPY가 20일선(-0.81%) 및 50일선(-4.67%) 하단 압박을 받는 가운데, 추가 하락 시 방어적 자산(TLT, GLD)과 대형 가치주(COST, PG 등)의 상대강도(RS vs SPY) 지속 여부 관찰.
- **과매도 종목 반등 여부**: MSFT(RSI 12.8), TSLA(RSI 16.5), PFE(RSI 16.7) 등 극단적 과매도 구간에 진입한 대형 종목들의 기술적 반발 매수세 유입 여부 모니터링.

### 7.2 에이전트 그룹별 관전 포인트
- **고빈도/평균회귀 에이전트들의 마찰 관리**: `coded_mean_rev` 및 `coded_sector` 등 체결 횟수가 많은 전략들의 스프레드/슬리피지 비용 누적이 자산 곡선에 미치는 영향 추적.
- **LLM 에이전트 리스크 대응**: LLM 기반 에이전트(`llm_catalyst`, `llm_technical`, `llm_macro`)들이 RISK-OFF 장세 속에서 포지션 편중 리스크를 어떻게 제어하는지 모니터링.
