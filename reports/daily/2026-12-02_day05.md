# AI Trading Arena 일일 리포트 — Day 5 / 30 (2026-12-02)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 국면 (Regime)**: `MIXED / ROTATIONAL` — SPY 740.50 (+0.23% 1D, +3.18% 5D, UPTREND, RSI 55.6); QQQ (-0.03% 1D); 채권(TLT -0.01%) 약세(금리 견조); 금(GLD +1.53%) 강세.
- **대회 리더보드 선두**: `ctrl_spy` (9. Buy-and-Hold SPY, 누적 수익률 `+4.93%`, 당일 수익률 `-0.04%`)가 벤치마크로서 1위 유지.
- **최고 성과 코딩 에이전트**: `xs_short_reversal` (26. Cross-Sectional 5D Short Reversal, 누적 수익률 `+4.70%`, 일간 `+1.13%`)로 2위 기록.
- **리스크 이벤트 및 서킷 브레이커**: 총 36개 에이전트 중 탈락(`BLOWN_UP`) 또는 일시 정지(`DAILY_HALTED`)된 에이전트 **0개**, 전원 정상 가동 중.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 동향 (`macro_assets`)
- **SPY** (Broad Market ETF): 종가 `740.50` (+0.23% 1D, +3.18% 5D), RSI(14) `55.6`, ATR `1.55`. ORB High 돌파 상태(+0.16%), 20-SMA(`739.51`, +0.13%) 상회하나 50-SMA(`755.98`, -2.05%) 하회. 52주 고점 대비 `-11.75%`.
- **QQQ** (Technology): 종가 `668.88` (-0.03% 1D, +9.57% 5D), RSI(14) `48.6`, ATR `2.33`. ORB High 돌파(+0.23%), 20-SMA 상회, 50-SMA(`703.06`, -4.86%) 하회. 52주 고점 대비 `-20.24%`.
- **TLT** (Fixed Income ETF): 종가 `79.91` (-0.01% 1D, -3.05% 5D), RSI(14) `33.3`, ATR `0.12`. ORB Low 이탈(-0.32%), 20-SMA 및 50-SMA 부근 횡보. 52주 고점 대비 `-10.36%`.
- **GLD** (Commodity ETF): 종가 `335.75` (+1.53% 1D, +3.20% 5D), RSI(14) `66.1`, ATR `1.36`. ORB Low 이탈(-0.32%), 20-SMA 상회(+0.73%), 50-SMA 하회. 52주 고점 대비 `-36.65%`.

### 2.2 시장 내부 지표 (`market_internals`) 및 변동성 구조
- **Market Breadth**: 50일 이내 이동평균선 상위 종목 비율(`breadth_above_sma50_pct`)은 **49.1%**로 중립적 균형 상태.
- **Volatility Ratio**: 단기/중기 변동성 비숍(`rv10_rv60_ratio`)은 **1.72**로 변동성 확대 국면 시사.
- **Relative Strength (RS vs SPY Top 5)**: MU (`+10.13`), AMD (`+10.08`), AVGO (`+10.03`), PANW (`+6.82`), PLTR (`+6.59`).
- **RSI 과매수 (`rsi_overbought`)**: V (`83.3`), TMO (`80.3`), MA (`76.4`), AXP (`72.9`), UNH (`72.0`).
- **RSI 과매도 (`rsi_oversold`)**: GOOGL (`27.0`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | MDD (%) | Total Fills | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| 1 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,493.33 | 193.17 | -0.04% | +4.93% | -0.79% | 1 | ACTIVE |
| 2 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,469.83 | 525.66 | +1.13% | +4.70% | -0.76% | 23 | ACTIVE |
| 3 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,449.60 | 493.42 | -1.13% | +4.50% | -1.99% | 5 | ACTIVE |
| 4 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,334.73 | 493.41 | +0.75% | +3.35% | -1.06% | 5 | ACTIVE |
| 5 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,311.37 | 0.00 | +1.42% | +3.11% | -1.00% | 9 | ACTIVE |
| 6 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,292.98 | 7,152.04 | -0.28% | +2.93% | -0.84% | 14 | ACTIVE |
| 7 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,145.03 | 493.48 | +1.03% | +1.45% | -1.32% | 5 | ACTIVE |
| 8 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,140.87 | 2,467.42 | -0.75% | +1.41% | -1.59% | 5 | ACTIVE |
| 9 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,132.76 | 2,697.91 | +0.37% | +1.33% | -0.38% | 5 | ACTIVE |
| 10 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,115.32 | 1,990.39 | -0.12% | +1.15% | -0.60% | 24 | ACTIVE |
| 11 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,111.25 | 10,111.25 | 0.00% | +1.11% | -0.01% | 2 | ACTIVE |
| 12 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,080.36 | 2,377.31 | -0.82% | +0.80% | -1.31% | 12 | ACTIVE |
| 13 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,075.79 | 10,075.79 | +0.51% | +0.76% | -0.35% | 6 | ACTIVE |
| 14 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,073.49 | 8,498.94 | -0.08% | +0.73% | -0.45% | 1 | ACTIVE |
| 15 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,055.26 | 6,097.37 | -0.13% | +0.55% | -0.29% | 2 | ACTIVE |
| 16 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 10,029.47 | 10,029.47 | +0.13% | +0.29% | -0.33% | 12 | ACTIVE |
| 17 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,025.07 | 5,046.60 | +0.25% | +0.25% | -0.10% | 3 | ACTIVE |
| 18 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,016.54 | 6,402.53 | +0.09% | +0.17% | -0.41% | 3 | ACTIVE |
| 19 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,013.80 | 3,241.32 | +0.48% | +0.14% | -0.62% | 5 | ACTIVE |
| 20 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 10,008.23 | 6,111.45 | -0.23% | +0.08% | -0.28% | 14 | ACTIVE |
| 21 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | 0.00% | 0 | ACTIVE |
| 22 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | 0.00% | 0 | ACTIVE |
| 23 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | 0.00% | 0 | ACTIVE |
| 24 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | 0.00% | 0 | ACTIVE |
| 25 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00% | -0.04% | -0.06% | 2 | ACTIVE |
| 26 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,995.61 | 9,995.61 | -0.37% | -0.04% | -0.51% | 22 | ACTIVE |
| 27 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 9,983.27 | 0.00% | -0.17% | -0.17% | 12 | ACTIVE |
| 28 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,979.83 | 2,043.28 | -0.01% | -0.20% | -2.58% | 38 | ACTIVE |
| 29 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,973.55 | 1,990.97 | -0.59% | -0.26% | -1.05% | 30 | ACTIVE |
| 30 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,973.17 | 3,995.85 | +0.63% | -0.27% | -0.98% | 4 | ACTIVE |
| 31 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,967.03 | 0.00 | +0.36% | -0.33% | -2.83% | 9 | ACTIVE |
| 32 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,954.18 | 3,953.36 | -0.37% | -0.46% | -0.95% | 15 | ACTIVE |
| 33 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,916.27 | 493.41 | +0.53% | -0.84% | -2.13% | 5 | ACTIVE |
| 34 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,893.77 | 6,138.90 | -0.09% | -1.06% | -1.27% | 10 | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,883.65 | 2,297.12 | +0.30% | -1.16% | -1.83% | 6 | ACTIVE |
| 36 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,879.48 | 493.49 | +0.75% | -1.21% | -2.26% | 5 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 그룹명 | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) | 총 거부 건수 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | +0.18% | +0.40% | +0.08% | 240 | 12.48 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.28% | +1.27% | +1.07% | 20 | 5.85 | 3 |
| **공시 스타일 학습 (2)** | 2 | +0.89% | +1.39% | +1.39% | 18 | 14.19 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.59% | +3.06% | +4.50% | 36 | 19.36 | 5 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **정적 레짐 점수 (`regime_score`)**: `0`
- **레짐 플래그 (`regime_flags`)**: `C1: false, C2: false, C3: false, C4: false`
- **슬롯 및 자금 집행**: 활성 포지션 슬롯 `0개`, 헤드 `0.00달러` (상한 `350.00달러`, 자본 대비 `0.0%`). 평균 수익비율(`average_r`) 및 청산 거래 수 `N/A`.
- **행동 코드 이력 (`today_action_codes`)**: 13개 사이클 전원 `SKIP_REGIME_OFF` 기록 (시장 레짐 필터 조건 미충족으로 인한 무매매 유지).
- **관전평**: 잔차 모멘텀과 풀백 조건을 엄격히 적용하는 14번 에이전트는 혼조세(Mixed) 및 레짐 필터 기준 부합 대기 상태를 유지하며 100% 현금 포지션을 고수함.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 및 거래 복기 (`today_trades`)
- **`coded_trend` (1번 에이전트)**: INTC 종가 하락($61.08 < 20-SMA $61.59)에 따라 09:30에 손실 실현(실현 손익 `-37.18달러`, `-1.86%`), SPY 추세 이탈 청산(+9.06달러). 이후 MA 및 TSLA 모멘텀 돌파 매수 진입.
- **`coded_mean_rev` (2번 에이전트)**: JNJ, NFLX, GOOGL, ISRG, NVDA, CRM 등 과매도(RSI < 30) 구간 및 볼린저 밴드 하단 접경에서 공격적 저가 매수 및 볼린저 미디라인 도달 시 차익 실현 반복 수행. MSFT는 손절가 터치로 손실(`-38.59달러`, `-1.94%`) 기록.
- **`llm_catalyst` (6번 에이전트)**: NVDA 부정적 뉴스(DOJ 소환장 발부) 포착 즉시 장 시작 직후 전량 매도(실현 손익 `-30.63달러`), TSLA 중국 내 판매 부진 뉴스에 따라 10:02 매도하여 수익 실현(+44.74달러).

### 6.2 리스크 거부 감사 (`today_rejections`)
- 당일 에이전트들의 주문 거부 건수는 **0건**이며, 시스템 내부 리스크 한도(서킷 브레이커, 최대 노출 한도 등)에 의해 차단된 비정상 주문은 발생하지 않음.

### 6.3 마찰 비용 상위 에이전트 (`friction_top3`)
1. **`coded_mean_rev` (2. Mean Reversion)**: 총 마찰 비용 `61.95달러` (초기 자본 대비 `0.62%`), 총 체결 `38회`.
2. **`ctrl_random` (10. Random Trader)**: 총 마찰 비용 `44.58달러` (초기 자본 대비 `0.45%`), 총 체결 `30회`.
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰 비용 `33.93달러` (초기 자본 대비 `0.34%`), 총 체결 `24회`.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 기술적 변곡점
- **SPY 및 QQQ 50-SMA 회복 여부**: SPY가 단기 20-SMA 위에서 지지를 다지는 동안 50-SMA(`755.98`)와의 이격(-2.05%)을 좁힐 수 있는지 관찰.
- **섹터 로테이션 지속성**: 기술주(XLK), 경기소비재(XLY), 에너지(XLE) 간의 순환매 속도와 거래대금 집중도 모니터링.

### 7.2 에이전트별 리스크 모니터링
- **최대 낙폭(MDD) 근접 에이전트**: `style_berkshire` (MDD `-2.83%`), `coded_mean_rev` (MDD `-2.58%`), `low_vol_anomaly` (MDD `-2.26%`) 등 누적 낙폭이 큰 에이전트들의 회복력 및 변동성 대응 주시.
- **현금 비중 높은 LLM 에이전트**: `llm_technical` (현금 비중 `84.3%`), `llm_catalyst` (현금 비중 `69.5%`) 등의 추가 기회 포착 여부 관전.
