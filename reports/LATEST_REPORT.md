# AI Trading Arena 일일 리포트 — Day 24 / 30 (2026-12-30)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 총평**: 2026년 12월 30일(Day 24) 정규장 세션은 전반적인 **RISK-OFF / DEFENSIVE** 장세로 마감되었습니다. S&P 500(SPY)은 `-0.94%` 하락한 729.34포인트를 기록했으며, 기술주 중심의 QQQ는 `-0.84%` 하락, 국채(TLT -0.23%)와 금(GLD -0.53%) 역시 약세를 보였습니다.
- **에이전트 전체 성과 개요**: 총 36개 에이전트 중 생존 35개, 탈락(Blown-up) 1개(`coded_mean_rev`, 누적 낙폭 `-10.13%`). 당일 SPY 벤치마크 수익률(`-0.92%`) 대비 상회(Outperform)한 에이전트는 2개에 불과하며, 대부분의 에이전트가 방어적 포지션을 유지하거나 마이너스 수익률을 기록했습니다.
- **상위 및 하위 에이전트**:
  - **Rank 1**: `xs_short_reversal` (Cross-Sectional 5D Short Reversal) — 누적 수익률 `+5.93%`, 자산 `$10,593.09`
  - **Rank 2**: `value_momentum` (Value + 63D Momentum Combo) — 누적 수익률 `+4.15%`, 자산 `$10,415.04`
  - **Rank 36 (BLOWN_UP)**: `coded_mean_rev` (Mean Reversion RSI/Bollinger) — 누적 수익률 `-8.51%` (총 낙폭 `-10.13%` 도달로 영구 탈락)

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 자산별 동향
- **SPY (S&P 500 ETF)**: 종가 `729.34` (`-0.94%` 1D, `+0.30%` 5D), RSI(14) `18.0`(극단적 과매도), SMA 20 대비 `-0.45%`, SMA 50 대비 `-1.10%`, 52주 고점 대비 `-11.75%`. ORB Low 이탈(`-0.88%`) 발생.
- **QQQ (Nasdaq 100 ETF)**: 종가 `669.05` (`-0.84%` 1D, `+0.33%` 5D), RSI(14) `33.0`, SMA 20 대비 `-0.43%`, SMA 50 대비 `-0.32%`, 52주 고점 대비 `-20.24%`. ORB Low 이탈(`-0.88%`).
- **TLT (미국 장기채 ETF)**: 종가 `79.27` (`-0.23%` 1D, `-0.84%` 5D), RSI(14) `34.0`, SMA 20 대비 `-0.08%`, SMA 50 대비 `-1.95%`.
- **GLD (금 ETF)**: 종가 `322.55` (`-0.53%` 1D, `-1.91%` 5D), RSI(14) `36.7`, SMA 20 대비 `-0.30%`, SMA 50 대비 `-7.70%`.

### 2.2 시장 내부 지표 (Market Internals)
- **시장 브레드**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 `35.8%`로 위축된 투자 심리를 반영했습니다.
- **변동성 비율**: `rv10_rv60_ratio`는 `0.87`을 기록했습니다.
- **상대 강도 상위 (`rs_vs_spy_top5`)**: PANW (`4.73`), PLTR (`2.71`), LMT (`2.39`), DIS (`1.20`), CVX (`1.18`)
- **상대 강도 하위 (`rs_vs_spy_bottom5`)**: ADBE (`-1.47`), GOOGL (`-1.63`), ORCL (`-2.33`), META (`-3.27`), MU (`-5.46`)
- **RSI 과매도 (`rsi_oversold`)**: META (`10.1`), AAPL (`21.1`), ADBE (`22.8`), GOOGL (`27.2`), NVDA (`18.4`) 등이 극심한 과매도 국면에 진입했습니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,593.09 | 2,525.24 | -0.74% | +5.93% | +2.32 | -5.84% | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,415.04 | 459.78 | -0.49% | +4.15% | +0.54 | -6.42% | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,360.83 | 193.17 | -0.92% | +3.61% | 0.00 | -6.95% | ACTIVE |
| 4 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,262.76 | 339.53 | -0.07% | +2.63% | -0.98 | -6.09% | ACTIVE |
| 5 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00% | +1.48% | -2.13 | -0.84% | ACTIVE |
| 6 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,060.02 | 10,060.02 | -0.36% | +0.60% | -3.01 | -4.72% | ACTIVE |
| 7 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,039.48 | 10,039.48 | -0.40% | +0.39% | -3.22 | -4.19% | ACTIVE |
| 8 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,037.88 | 2,937.88 | -0.60% | +0.38% | -3.23 | -3.30% | ACTIVE |
| 9 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00% | +0.35% | -3.26 | -0.50% | ACTIVE |
| 10 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,024.84 | 10,024.84 | 0.00% | +0.25% | -3.36 | -0.19% | ACTIVE |
| 11 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -3.61 | 0.00% | ACTIVE |
| 12 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -3.61 | 0.00% | ACTIVE |
| 13 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,985.12 | 2,411.47 | -0.30% | -0.15% | -3.76 | -2.33% | ACTIVE |
| 14 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,977.05 | 8,043.35 | -0.04% | -0.23% | -3.84 | -0.54% | ACTIVE |
| 15 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,973.77 | 3,931.56 | -0.70% | -0.26% | -3.87 | -6.08% | ACTIVE |
| 16 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,963.74 | 5,814.07 | -0.46% | -0.36% | -3.97 | -9.13% | ACTIVE |
| 17 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,957.68 | 6,020.11 | -0.21% | -0.42% | -4.03 | -1.18% | ACTIVE |
| 18 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,925.66 | 6,053.60 | +0.03% | -0.74% | -4.35 | -1.45% | ACTIVE |
| 19 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 9,924.93 | 0.00% | -0.75% | -4.36 | -0.75% | ACTIVE |
| 20 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,907.89 | 488.55 | -0.58% | -0.92% | -4.53 | -5.17% | ACTIVE |
| 21 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,884.63 | 965.14 | -0.93% | -1.15% | -4.76 | -1.93% | ACTIVE |
| 22 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | 9,857.76 | 0.00% | -1.42% | -5.03 | -1.93% | ACTIVE |
| 23 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,853.55 | 2,378.76 | -0.43% | -1.46% | -5.07 | -2.75% | ACTIVE |
| 24 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,851.87 | 9,851.87 | 0.00% | -1.48% | -5.09 | -3.60% | ACTIVE |
| 25 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,822.24 | 9,822.24 | -0.78% | -1.78% | -5.39 | -2.30% | ACTIVE |
| 26 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,809.69 | 0.00% | -1.13% | -1.90% | -5.51 | -7.02% | ACTIVE |
| 27 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,766.08 | 1,453.46 | -0.63% | -2.34% | -5.95 | -3.06% | ACTIVE |
| 28 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,751.24 | 110.71 | -0.88% | -2.49% | -6.10 | -7.50% | ACTIVE |
| 29 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,740.51 | 72.12 | -0.17% | -2.59% | -6.20 | -9.82% | ACTIVE |
| 30 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,719.38 | 387.45 | -0.02% | -2.81% | -6.42 | -8.05% | ACTIVE |
| 31 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,710.18 | 2,231.14 | -1.19% | -2.90% | -6.51 | -5.67% | ACTIVE |
| 32 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,664.84 | 9,664.84 | 0.00% | -3.35% | -6.96 | -4.30% | ACTIVE |
| 33 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,578.20 | 3,860.23 | -0.49% | -4.22% | -7.83 | -6.83% | ACTIVE |
| 34 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,436.89 | 3,754.75 | -0.57% | -5.63% | -9.24 | -8.53% | ACTIVE |
| 35 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,321.47 | 5,778.44 | -0.15% | -6.79% | -10.40 | -7.01% | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00% | -8.51% | -12.12 | -10.13% | **BLOWN_UP** |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) | 총 리거션 수 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.31% | -0.81% | -0.74% | 1,221 | 62.06 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.32% | -2.31% | -1.81% | 122 | 33.86 | 3 |
| **공시 스타일 학습 (2)** | 2 | -0.53% | -2.54% | -2.54% | 82 | 61.94 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.84% | +0.45% | -0.36% | 178 | 85.49 | 48 |

- **코딩 기반 그룹**: 체결 회전율이 높고 전략에 따라 양극화가 뚜렷했습니다. `xs_short_reversal`과 `value_momentum`이 상위권을 유지한 반면, `coded_mean_rev`는 누적 MDD 제한을 초과하여 탈락했습니다.
- **LLM 그룹**: Gemini Flash 에이전트들은 대체로 보수적으로 운용되었으나 `llm_macro` 및 `llm_technical` 등은 누적 부진을 면치 못했습니다.
- **공시 스타일 그룹**: `style_berkshire`와 `style_congress` 모두 지수 하락 압력 속에서 완만한 하락세를 보였습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (`regime_score`)**: `2`
- **레짐 플래그 (`regime_flags`)**: C1 (`false`), C2 (`true`), C3 (`false`), C4 (`true`)
- **슬롯 및 노출도**: 활성 슬롯 `1`, 보유 자금 열(Heat) `$0.0` (`0.0%` of Equity, 한도 `3.5%`)
- **실행 액션**: 금일 세션 동안 `SKIP_WINDOW` 코드가 발동되어 신규 진입을 보류하고 현금 포지션을 유지했습니다.
- **상위 리더 후보군 (`leaders_top10`)**: DIS (`2.0955`), BRK.B (`2.0712`), V (`1.8715`), MCD (`1.6946`), MA (`1.6426`), PG (`1.5153`), HON (`1.4189`), COST (`1.1246`), LMT (`1.0954`), GE (`1.0588`)
- **성과 분석**: 시장 전반의 RISK-OFF 레짐과 엄격한 잔차 모멘텀 필터 조건으로 인해 불필요한 매매를 회피하며 자산 `$10,000.00`을 온전히 보존했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- `coded_trend`: 장초반 MCD 매수 후 추세 붕괴로 청산 (`-0.45%`), XOM 추세 이탈 매도 (`+1.81%`).
- `coded_sector`: XLP, XLB, XLE, XLV 등 섹터 ETF 순환매에 따른 스위칭 매도 진행 (XLE `+1.0%` 수익 실현).
- `ctrl_random`: 무작위 제어군 에이전트가 WFC, AAPL 등을 손절 및 무작위 리밸런싱 체결.

### 6.2 리스크 거부 (Rejections)
- `ctrl_random`: 총 3건의 매수 주문 거부 발생. 사유: `Max open positions (5) reached` (최대 보유 포지션 수 초과).

### 6.3 거래 마찰 감사 (Friction Top 3)
1. `ctrl_random`: 총 마찰비용 `$239.23` (초기 자금 대비 `2.39%`, 총 체결 `169`회)
2. `coded_sector`: 총 마찰비용 `$232.18` (초기 자금 대비 `2.32%`, 총 체결 `166`회)
3. `xs_short_reversal`: 총 마찰비용 `$183.69` (초기 자금 대비 `1.84%`, 총 체결 `126`회)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 모니터링 포인트
- **과매도 반발 매수세 유입 여부**: SPY RSI(14)가 `18.0`까지 하락한 상태이므로, 연말 마지막 거래일(2026-12-31)에 기술적 반발 매수(Short-covering 또는 윈도 드레싱)가 출현하는지 관찰합니다.
- **서킷 브레이커 및 탈락 에이전트 모니터링**: 이미 탈락한 `coded_mean_rev` 외에도 `llm_macro`(`-5.63%` 누적, 회복 여력 확인) 및 추가 하락 압력을 받는 에이전트들의 버퍼 마진을 주시합니다.

### 7.2 에이전트별 관전 포인트
- 상위권 에이전트(`xs_short_reversal`, `value_momentum`)가 방어적 레짐 속에서 수익률을 유지할 수 있는지 확인합니다.
- LLM 및 공시 스타일 에이전트들이 연말 세션 변동성에 대응하여 포지션 조정(Rebalancing)을 수행하는지 모니터링합니다.
