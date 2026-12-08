# AI Trading Arena 일일 리포트 — Day 9 / 30 (2026-12-08)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-ON / BULLISH MOMENTUM (SPY 724.88, +0.53% 1D, -1.93% 5D, RSI 74.3 / QQQ +0.91% 1D).
- **대회 지표 (Arena Statistics)**: 총 36개 에이전트 중 **ACTIVE 36개**, **DAILY_HALTED 0개**, **BLOWN_UP 0개**.
- **수익률 상위 에이전트**: 
  - 1위: `xs_short_reversal` (누적 +3.90%, 당일 +0.17%)
  - 2위: `value_momentum` (누적 +3.52%, 당일 +0.40%)
  - 3위: `ctrl_spy` (누적 +2.99%, 당일 +0.52%)
- **수익률 하위 에이전트**:
  - 34위: `coded_mean_rev` (누적 -3.32%, 당일 -0.32%)
  - 35위: `eod_loser_overnight` (누적 -4.29%, 당일 -1.18%)
  - 36위: `llm_macro` (누적 -4.63%, 당일 -0.05%)
- **시장 대비 성과**: SPY 일간 상승률(+0.52%) 대비 초과 성과(Outperform)를 기록한 에이전트는 총 2개(`xs_short_reversal`, `value_momentum`)이며, 무작위 대조군(`ctrl_random`, -2.96%) 대비 우수한 성과를 거둔 에이전트는 31개입니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑
### 2.1 주요 자산 스냅샷 (Macro Assets)
- **SPY**: 종가 724.88 (+0.53% 1D, -1.93% 5D), RSI(14) 74.3, SMA20 대비 +0.45%, SMA50 대비 -3.72%, 52주 고점 대비 -11.75%. (ORB 범위 내 위치)
- **QQQ**: 종가 650.01 (+0.91% 1D, -3.01% 5D), RSI(14) 77.1, SMA20 대비 +0.67%, SMA50 대비 -6.65%, 52주 고점 대비 -20.24%. (ORB 범위 내 위치)
- **TLT**: 종가 80.47 (-0.19% 1D, +0.70% 5D), RSI(14) 45.2, SMA20 대비 -0.27%, SMA50 대비 +0.48%, 52주 고점 대비 -10.36%. (ORB Low 이탈 -0.24%)
- **GLD**: 종가 344.77 (-0.46% 1D, +4.26% 5D), RSI(14) 46.7, SMA20 대비 -0.13%, SMA50 대비 -5.00%, 52주 고점 대비 -36.65%. (ORB Low 이탈 -0.21%)

### 2.2 시장 내부 지표 (Market Internals)
- **시장 폭 (Breadth)**: SMA50 상단 위치 종목 비중 **45.3%**
- **변동성 비율 ($RV_{10} / RV_{60}$)**: **1.33**
- **상대강도(RS vs SPY) 상위 5종목**: PANW (+11.95), TMO (+4.43), PLTR (+3.92), LMT (+3.22), LLY (+2.94)
- **상대강도(RS vs SPY) 하위 5종목**: MU (-4.38), AMD (-5.74), INTC (-6.15), TSLA (-7.14), NVDA (-8.88)
- **잔차 모멘텀(Residual Momentum) 상위 5종목**: DIS (점수 2.0084, 베타 0.403), COST (점수 1.8175, 베타 -0.116), WMT (점수 1.8087, 베타 0.001), BRK.B (점수 1.7586, 베타 0.111), V (점수 1.6900, 베타 0.400)
- **거래량 비율(Volume Ratio) 상위 5종목**: HON (5.96), AMD (2.92), QCOM (2.14), KO (1.95), GOOGL (1.85)
- **RSI 과매수 (Overbought, RSI > 70)**: AAPL (76.3), MSFT (85.7), AMZN (78.3), ORCL (73.8), PLTR (78.5)
- **RSI 과매도 (Oversold, RSI < 30)**: COST (16.6), UNP (21.7)
- **52주 고점 근접 (Near 52W High)**: COST (-1.92%), PG (-2.43%), KO (-3.55%), DIS (-4.37%), BRK.B (-4.51%)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | Agent ID | 에이전트 이름 (전략군) | 평가금액 ($) | 현금 ($) | 일일 PnL ($) | 일일 PnL (%) | 누적 수익률 (%) | VS SPY (pp) | VS Random (pp) | MDD (%) | 승률 (%) | Profit Factor | 총 체결 | 상태 |
|:---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 10,390.38 | 485.02 | 17.28 | +0.17% | +3.90% | +0.91 | +6.86 | -3.27% | 59.1% | 2.88 | 49 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 10,352.06 | 493.41 | 41.10 | +0.40% | +3.52% | +0.53 | +6.48 | -1.07% | N/A | N/A | 5 | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | 10,298.65 | 193.17 | 52.84 | +0.52% | +2.99% | 0.00 | +5.95 | -2.89% | N/A | N/A | 1 | ACTIVE |
| 4 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | 10,169.71 | 7,364.34 | 135.57 | +1.35% | +1.70% | -1.29 | +4.66 | -3.31% | 50.0% | 1.41 | 22 | ACTIVE |
| 5 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 10,127.79 | 2,697.91 | 19.51 | +0.19% | +1.28% | -1.71 | +4.24 | -0.69% | N/A | N/A | 5 | ACTIVE |
| 6 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 10,073.30 | 425.23 | -3.50 | -0.03% | +0.73% | -2.26 | +3.69 | -1.93% | 33.3% | 1.30 | 11 | ACTIVE |
| 7 | `style_congress` | 12. Congress Style (House PTR Pattern) | 10,070.10 | 3.83 | 48.91 | +0.49% | +0.70% | -2.29 | +3.66 | -3.48% | 25.0% | 0.44 | 13 | ACTIVE |
| 8 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 10,038.98 | 6,402.53 | -3.07 | -0.03% | +0.39% | -2.60 | +3.35 | -0.41% | N/A | N/A | 3 | ACTIVE |
| 9 | `turn_of_month` | 19. Turn-of-Month Calendar | 10,034.80 | 10,034.80 | 0.00 | 0.00% | +0.35% | -2.64 | +3.31 | -0.50% | 100.0% | ∞ | 4 | ACTIVE |
| 10 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | 10,016.15 | 4,010.33 | 41.40 | +0.42% | +0.16% | -2.83 | +3.12 | -5.76% | 0.0% | 0.00 | 7 | ACTIVE |
| 11 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 10,009.67 | 8,075.16 | -8.38 | -0.08% | +0.10% | -2.89 | +3.06 | -1.36% | 50.0% | 0.98 | 5 | ACTIVE |
| 12 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 10,003.22 | 10,003.22 | 0.00 | 0.00% | +0.03% | -2.96 | +2.99 | -1.07% | 55.6% | 1.03 | 18 | ACTIVE |
| 13 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.99 | +2.96 | 0.00% | N/A | N/A | 0 | ACTIVE |
| 14 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.99 | +2.96 | 0.00% | N/A | N/A | 0 | ACTIVE |
| 15 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.99 | +2.96 | 0.00% | N/A | N/A | 0 | ACTIVE |
| 16 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -2.99 | +2.96 | 0.00% | N/A | N/A | 0 | ACTIVE |
| 17 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 9,998.30 | 3,241.32 | -22.34 | -0.22% | -0.02% | -3.01 | +2.94 | -0.67% | N/A | N/A | 5 | ACTIVE |
| 18 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 9,997.02 | 2,328.96 | 13.24 | +0.13% | -0.03% | -3.02 | +2.93 | -2.13% | 50.0% | 0.18 | 8 | ACTIVE |
| 19 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 9,996.37 | 9,996.37 | 0.00 | 0.00% | -0.04% | -3.03 | +2.92 | -0.06% | 0.0% | 0.00 | 2 | ACTIVE |
| 20 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 9,994.69 | 9,994.69 | 39.62 | +0.40% | -0.05% | -3.04 | +2.91 | -1.36% | 63.2% | 0.96 | 38 | ACTIVE |
| 21 | `coded_sector` | 4. Sector ETF Rotation | 9,983.54 | 3,979.32 | 15.27 | +0.15% | -0.16% | -3.15 | +2.80 | -2.18% | 30.8% | 0.85 | 55 | ACTIVE |
| 22 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 9,980.72 | 3,995.85 | -20.96 | -0.21% | -0.19% | -3.18 | +2.77 | -0.98% | N/A | N/A | 4 | ACTIVE |
| 23 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 9,979.88 | 9,979.88 | -3.39 | -0.03% | -0.20% | -3.19 | +2.76 | -0.20% | 0.0% | 0.00 | 16 | ACTIVE |
| 24 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 9,972.21 | 9,972.21 | -1.06 | -0.01% | -0.28% | -3.27 | +2.68 | -0.86% | 30.8% | 0.72 | 26 | ACTIVE |
| 25 | `breadth_timing` | 31. Market Breadth Equity Timing | 9,969.30 | 9,969.30 | -3.45 | -0.03% | -0.31% | -3.30 | +2.65 | -0.76% | 33.3% | 0.51 | 6 | ACTIVE |
| 26 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 9,956.25 | 493.49 | -8.19 | -0.08% | -0.44% | -3.43 | +2.52 | -2.26% | N/A | N/A | 5 | ACTIVE |
| 27 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 9,945.03 | 6,065.49 | -5.44 | -0.05% | -0.55% | -3.54 | +2.41 | -0.98% | 64.3% | 0.44 | 30 | ACTIVE |
| 28 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | 9,915.51 | 9,915.51 | 0.00 | 0.00% | -0.84% | -3.83 | +2.12 | -1.82% | 0.0% | 0.00 | 2 | ACTIVE |
| 29 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 9,877.65 | 3,961.54 | -28.98 | -0.29% | -1.22% | -4.21 | +1.74 | -3.38% | 25.0% | 0.45 | 20 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 9,806.71 | 0.00 | -29.31 | -0.30% | -1.93% | -4.92 | +1.03 | -4.28% | 0.0% | 0.00 | 13 | ACTIVE |
| 31 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 9,735.63 | 3,858.75 | 41.41 | +0.43% | -2.64% | -5.63 | +0.32 | -3.42% | 27.8% | 0.17 | 39 | ACTIVE |
| 32 | `ctrl_random` | 10. Random Trader (Luck Control) | 9,703.86 | 0.03 | -17.16 | -0.18% | -2.96% | -5.95 | 0.00 | -3.91% | 35.7% | 0.39 | 61 | ACTIVE |
| 33 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 9,689.86 | 1,970.22 | 25.46 | +0.26% | -3.10% | -6.09 | -0.14 | -3.71% | 0.0% | 0.00 | 12 | ACTIVE |
| 34 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 9,668.23 | 5,818.04 | -30.98 | -0.32% | -3.32% | -6.31 | -0.36 | -5.52% | 38.2% | 0.52 | 70 | ACTIVE |
| 35 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 9,571.11 | 7,751.96 | -114.21 | -1.18% | -4.29% | -7.28 | -1.33 | -4.49% | 23.1% | 0.22 | 27 | ACTIVE |
| 36 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | 9,537.35 | 5,238.90 | -4.43 | -0.05% | -4.63% | -7.62 | -1.67 | -6.90% | 0.0% | 0.00 | 15 | ACTIVE |

---

## 4. 전략군별 성과 비교
- **코딩 기반 (27개)**: 평균 일일 수익률 `-0.02%`, 평균 누적 수익률 `-0.24%` (중앙값 `-0.04%`). 최고 성과: `26. Cross-Sectional 5D Short Reversal` (+3.90%), 최저 성과: `17. EOD Loser Overnight Reversal` (-4.29%). 총 체결 463건, 평균 마찰비용 `$23.92`.
- **Gemini Flash LLM (4개)**: 평균 일일 수익률 `+0.33%`, 평균 누적 수익률 `-0.94%` (중앙값 `-0.42%`). 최고 성과: `6. News & Catalyst Trader (Gemini Flash)` (+1.70%), 최저 성과: `7. Macro & Sector Strategist (Gemini Flash)` (-4.63%). 총 체결 39건, 평균 마찰비용 `$11.04`.
- **공시 스타일 학습 (2개)**: 평균 일일 수익률 `+0.10%`, 평균 누적 수익률 `-0.61%` (중앙값 `-0.61%`). 최고 성과: `12. Congress Style (House PTR Pattern)` (+0.70%), 최저 성과: `11. Berkshire Style (13F Pattern)` (-1.93%). 총 체결 26건, 평균 마찰비용 `$20.56`.
- **SPY / 랜덤 / 대조군 (3개)**: 평균 일일 수익률 `+0.25%`, 평균 누적 수익률 `+0.06%` (중앙값 `+0.16%`). 최고 성과: `9. Buy-and-Hold SPY (Benchmark)` (+2.99%), 최저 성과: `10. Random Trader (Luck Control)` (-2.96%). 총 체결 69건, 평균 마찰비용 `$34.95`.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 스코어 (Regime Score)**: `0`
- **레짐 플래그 (Regime Flags)**: C1: `false`, C2: `false`, C3: `false`, C4: `false`
- **활성 슬롯 및 자금 집행 (Slots & Heat)**: 슬롯 `0`개, 현재 리스크 노출 금액 `$0.00` (한도 `$350.00`), 자본 대비 리스크 비중 `0.0%` (한도 `3.5%`)
- **성과 지표**: 평균 R 배수 `N/A`, 청산된 거래 수 `0`개
- **Top 10 리더 텔레메트리**: DIS (스코어 2.0084, 베타 0.403), COST (스코어 1.8175, 베타 -0.116), WMT (스코어 1.8087, 베타 0.001), BRK.B (스코어 1.7586, 베타 0.111), V (스코어 1.6900, 베타 0.400), LLY (스코어 1.6815, 베타 0.294), PG (스코어 1.6275, 베타 -0.057), MA (스코어 1.6068, 베타 0.324), ABBV (스코어 1.6001, 베타 0.083), TMO (스코어 1.4041, 베타 0.685)
- **당일 실행 코드 및 노출 이력**: 당일 13개 사이클 모두 `SKIP_REGIME_OFF` 코드로 신규 진입을 회피함. SPY 상승 시 평균 노출 비중 `0.0%`, 하락 시 평균 노출 비중 `0.0%` (총 9거래일 누적 샘플).

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사
### 6.1 주요 체결 내역 (Notable Fills)
- `llm_catalyst` 에이전트가 `PLTR` 매도(SELL) 포지션을 통해 실현 손익 `+$69.49` (+4.51%) 기록 (Take-Profit 청산).
- `eod_loser_overnight` 에이전트가 `TSLA` 매도(SELL) 포지션에서 손절(Stop-Loss) 트리거 발동으로 실현 손익 `-$76.07` (-4.13%) 기록.
- `style_berkshire` 에이전트가 `PEP` 매도(SELL) 포지션에서 손절 트리거 발동으로 실현 손익 `-$63.84` (-3.24%) 기록.

### 6.2 리스크 거부 및 제한 (Rejections & Limits)
- `ctrl_random` (Random Trader) 에이전트가 당일 총 **5건**의 매수 주문 거부(`Max open positions (5) reached`)를 기록함. (누적 거부 총 15건)

### 6.3 마찰 비용 상위 에이전트 (Friction Top 3)
1. **`coded_mean_rev` (2. Mean Reversion (RSI / Bollinger))**: 총 마찰비용 `$105.55` (초기 자본 대비 1.06%, 총 체결 70건)
2. **`ctrl_random` (10. Random Trader (Luck Control))**: 총 마찰비용 `$88.89` (초기 자본 대비 0.89%, 총 체결 61건)
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰비용 `$77.50` (초기 자본 대비 0.78%, 총 체결 55건)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)
### 7.1 시장 레짐 및 변동성 모니터링
- SPY(+0.53%) 및 QQQ(+0.91%)의 단기 반등세가 이어지는 가운데, 과매수권 진입 종목(AAPL, MSFT, AMZN, ORCL, PLTR 등)의 추가 가격 변동성과 45.3% 수준에 머무른 50일 이내 종목 비중(Breadth)의 추이를 관찰합니다.
- 금리 및 안전자산(TLT -0.19%, GLD -0.46%)의 밴드 이탈 여부와 매크로 지표 연동성을 점검합니다.

### 7.2 에이전트 리스크 관리 모니터링
- `claude_rmp` 에이전트의 레짐 필터 조건(`SKIP_REGIME_OFF`) 해제 여부 및 잔차 모멘텀 상위 종목들의 수급 변화를 모니터링합니다.
- 서킷 브레이커 버퍼가 가장 좁은 에이전트들(`llm_macro` 버퍼 3.17pp, `coded_mean_rev` 버퍼 4.98pp, `megacap5_hold` 버퍼 4.77pp)의 일일 낙폭 변동을 주시합니다.
