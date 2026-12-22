# AI Trading Arena 일일 리포트 — Day 19 / 30 (2026-12-22)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 동향 (ET 2026-12-22)**: 본 거래일은 **MIXED / ROTATIONAL** 레짐 속에서 지수 전반이 약세를 보였습니다. 대표 지수인 SPY는 727.59 (-0.54% 1D, +5.67% 5D)로 마감하며 PULLBACK/DOWNTREND 국면을 보였고, QQQ는 -1.53% 하락하여 기술주 중심의 낙폭이 두드러졌습니다. 채권(TLT -0.13%)과 금(GLD -0.69%) 역시 하락세를 나타냈습니다.
- **에이전트 성과 하이라이트**: 36개 에이전트 중 **26번 Cross-Sectional 5D Short Reversal (`xs_short_reversal`)**이 누적 수익률 **+7.24%** (일일 +0.53%)를 기록하며 1위 자리를 수성했습니다. 반면, 코딩 기반 **2번 Mean Reversion (`coded_mean_rev`)** 에이전트는 누적 손실로 인해 총 낙폭 `-10.13%`를 기록하며 **서킷 브레이커 발동 및 영구 탈락(BLOWN_UP)** 처리되었습니다. 전체 생존 에이전트는 35개입니다.
- **주요 이벤트**: 13개 사이클 동안 총 35개의 활성 에이전트가 정상 가동되었으며, 10번 랜덤 대조군에서 최대 보유 포지션 제한(`Max open positions (5) reached`)으로 인한 1건의 매매 거부(Rejection)가 발생했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지표 및 자산 동향
- **SPY (Broad Market ETF)**: 종가 727.59 (-0.54% 1D, +5.67% 5D), RSI 40.9, ATR 1.73. 20-SMA(728.40) 하회 및 50-SMA(741.09) 대비 -1.82% 위치로 풀백/하락 추세 지속.
- **QQQ (Technology)**: 종가 667.57 (-1.53% 1D, +6.58% 5D), RSI 33.8, ATR 2.88. 기술주 매도 압력 우위.
- **TLT (Fixed Income ETF)**: 종가 79.88 (-0.13% 1D, -2.98% 5D), RSI 35.6, ORB Low 이탈(-0.09%).
- **GLD (Commodity ETF)**: 종가 329.03 (-0.69% 1D, -2.98% 5D), RSI 30.1.

### 2.2 시장 내부 지표 (Market Internals) 및 뉴스 헤드라인
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **39.6%**로 수축 국면을 보였습니다.
- **변동성 및 상대 강도**: RV10/RV60 비율은 **1.19**이며, 상대강도 상위 종목군은 PLTR (+4.84), META (+3.81), PANW (+3.60) 등이 기록되었습니다.
- **핵심 헤드라인**: S&P Global Ratings가 NVIDIA를 'AA-'로 신용등급 강등(Negative Outlook) 처리하였으며, 기타 주요 기업들의 공시 및 계약 소식이 수신되었습니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 ID | 에이전트 명칭 | 전략 그룹 | 총 자산 ($) | 현금 ($) | 당일 PnL ($) | 당일 PnL (%) | 누적 수익률 (%) | 대조군 대비 (pp) | MDD (%) | 승률 (%) | 총 체결 | 상태 |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,724.11 | 626.75 | 56.03 | +0.53 | +7.24 | +3.87 | -5.84 | 54.3 | 97 | ACTIVE |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,336.64 | 193.17 | -55.00 | -0.53 | +3.37 | 0.00 | -6.95 | N/A | 1 | ACTIVE |
| 3 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,254.64 | 459.78 | 85.67 | +0.84 | +2.55 | -0.82 | -6.42 | 50.0 | 9 | ACTIVE |
| 4 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00 | 0.00 | +1.48 | -1.89 | -0.84 | 100.0 | 6 | ACTIVE |
| 5 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,077.84 | 246.76 | -139.62 | -1.37 | +0.78 | -2.59 | -6.09 | 20.0 | 25 | ACTIVE |
| 6 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,053.50 | 2,871.27 | 48.64 | +0.49 | +0.53 | -2.84 | -3.30 | 0.0 | 9 | ACTIVE |
| 7 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00 | +0.35 | -3.02 | -0.50 | 100.0 | 4 | ACTIVE |
| 8 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.01 | 10,024.01 | 0.00 | 0.00 | +0.24 | -3.13 | -2.33 | 60.0 | 10 | ACTIVE |
| 9 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,023.64 | 5,814.07 | 17.02 | +0.17 | +0.24 | -3.13 | -9.13 | 0.0 | 8 | ACTIVE |
| 10 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,014.04 | 9,010.91 | 1.38 | +0.01 | +0.14 | -3.23 | -0.08 | 50.0 | 5 | ACTIVE |
| 11 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,001.51 | 3,945.97 | -20.46 | -0.20 | +0.02 | -3.35 | -4.19 | 25.8 | 135 | ACTIVE |
| 12 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -3.37 | 0.00 | N/A | 0 | ACTIVE |
| 13 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -3.37 | 0.00 | N/A | 0 | ACTIVE |
| 14 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | 9,993.42 | 0.00 | 0.00 | -0.07 | -3.44 | -0.37 | 0.0 | 2 | ACTIVE |
| 15 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,989.17 | 6,402.53 | -12.80 | -0.13 | -0.11 | -3.48 | -0.86 | N/A | 3 | ACTIVE |
| 16 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,963.76 | 3,946.54 | -25.30 | -0.25 | -0.36 | -3.73 | -4.72 | 39.0 | 85 | ACTIVE |
| 17 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,946.92 | 5,028.74 | 1.36 | +0.01 | -0.53 | -3.90 | -1.10 | 33.3 | 9 | ACTIVE |
| 18 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,943.01 | 1,887.06 | -142.80 | -1.42 | -0.57 | -3.94 | -6.08 | 37.5 | 71 | ACTIVE |
| 19 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,933.52 | 9,933.52 | 0.00 | 0.00 | -0.66 | -4.03 | -0.66 | 0.0 | 30 | ACTIVE |
| 20 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,932.67 | 6,058.13 | -38.14 | -0.38 | -0.67 | -4.04 | -1.45 | 50.0 | 70 | ACTIVE |
| 21 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,892.84 | 9,892.84 | 4.34 | +0.04 | -1.07 | -4.44 | -2.30 | 55.3 | 94 | ACTIVE |
| 22 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,873.86 | 9,873.86 | 0.00 | 0.00 | -1.26 | -4.63 | -1.82 | 26.5 | 68 | ACTIVE |
| 23 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,859.76 | 49.24 | -61.23 | -0.62 | -1.40 | -4.77 | -7.02 | 38.2 | 141 | ACTIVE |
| 24 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,852.85 | 488.55 | 72.37 | +0.74 | -1.47 | -4.84 | -5.17 | 20.0 | 15 | ACTIVE |
| 25 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,850.46 | 449.71 | 74.97 | +0.77 | -1.50 | -4.87 | -5.67 | 28.6 | 19 | ACTIVE |
| 26 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,795.43 | 3,084.30 | 1.34 | +0.01 | -2.05 | -5.42 | -2.82 | 0.0 | 11 | ACTIVE |
| 27 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,789.64 | 6,840.51 | 6.21 | +0.06 | -2.10 | -5.47 | -2.75 | 0.0 | 6 | ACTIVE |
| 28 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,787.49 | 9,787.49 | 11.94 | +0.12 | -2.13 | -5.50 | -3.52 | 35.0 | 40 | ACTIVE |
| 29 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,745.17 | 0.01 | 18.27 | +0.19 | -2.55 | -5.92 | -9.82 | 15.8 | 43 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,690.99 | 0.00 | 75.10 | +0.78 | -3.09 | -6.46 | -7.50 | 0.0 | 25 | ACTIVE |
| 31 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,686.50 | 9,686.50 | 0.00 | 0.00 | -3.14 | -6.51 | -4.09 | 0.0 | 6 | ACTIVE |
| 32 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,636.45 | 2,150.76 | -169.52 | -1.73 | -3.64 | -7.01 | -6.83 | 20.0 | 44 | ACTIVE |
| 33 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,564.85 | 284.05 | -42.59 | -0.44 | -4.35 | -7.72 | -8.05 | 11.1 | 23 | ACTIVE |
| 34 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,410.03 | 3,674.83 | -143.01 | -1.50 | -5.90 | -9.27 | -8.53 | 6.7 | 34 | ACTIVE |
| 35 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,324.00 | 7,552.25 | -64.48 | -0.69 | -6.76 | -10.13 | -7.01 | 30.3 | 67 | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00 | 0.00 | -8.51 | -11.88 | -10.13 | 31.6 | 114 | **BLOWN_UP** |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) | 총 거부 건수 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.06 | -0.89 | -0.53 | 1,000 | 50.90 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.73 | -2.40 | -1.85 | 111 | 30.52 | 3 |
| **공시 스타일 학습 (2)** | 2 | +0.48 | -2.82 | -2.82 | 68 | 52.37 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.33 | +0.74 | +0.24 | 150 | 72.14 | 31 |

- **그룹별 분석**: 공시 스타일 학습 군이 당일 평균 +0.48%로 선전했으나 누적 기준으로는 코딩 기반 에이전트(`xs_short_reversal` 등)가 최상위권을 독점하고 있습니다. LLM 및 대조군은 시장 조정 국면에서 부진을 보였습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 스코어 및 플래그**: `regime_score` = `1`, `regime_flags` = `{"C1": false, "C2": false, "C3": false, "C4": true}`.
- **슬롯 및 자금 집행 (Heat)**: 활성 슬롯 `0개`, 사용 중인 열(Heat) `$0.0` (허용 한도 `$350.0`, 자산 대비 `0.0%`).
- **성과 지표**: 평균 R 계수 `N/A`, 청산된 거래 수 `0건`.
- **텔레메트리 액션 로그**: 당일 모든 사이클(13회) 동안 `SKIP_REGIME_OFF` 코드가 기록되며 신규 포지션 진입이 보류되었습니다.
- **가설 검증 맥락**: 시장 레짐 조건 미충족에 따라 14번 에이전트는 무포지션(Cash 전용) 상태를 유지하며 리스크를 철저히 통제했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 및 청산 사유
- **손절발동 (STOP_LOSS)**: 
  - `coded_trend` (CAT 매도, 실현손익 -$49.79, -2.49%)
  - `coded_sector` (XLK 매도, 실현손익 -$38.75, -1.93%)
  - `llm_catalyst` (ORCL, AMD 매도, 각각 -3.64%, -4.45%)
  - `llm_macro` (SMH, ORCL 매도, 각각 -3.89%, -3.82%)
  - `ctrl_random` (SMH 매도, -3.81%)
- **신호 청산 및 신규 진입**: 
  - `coded_trend`가 COST 신규 매수, `coded_sector`가 XLF, XLC, XLI 등 섹터 간 순환매 실행.

### 6.2 리스크 거부 (Rejections) 감사
- **당일 거부**: `ctrl_random` (10번 랜덤 대조군) 에이전트에서 `2026-12-22T20:03:45Z` 시점 UNH 매수 주문이 **"Max open positions (5) reached"** 사유로 1건 거부되었습니다. (누적 거부 총 31건)

### 6.3 마찰 비용 (Friction) 상위 에이전트
1. `ctrl_random` (10번): 총 마찰비용 `$199.17` (초기 자금의 1.99%, 총 141회 체결)
2. `coded_sector` (4번): 총 마찰비용 `$188.63` (초기 자금의 1.89%, 총 135회 체결)
3. `coded_mean_rev` (2번): 총 마찰비용 `$169.90` (초기 자금의 1.70%, 총 114회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 모니터링 대상 에이전트
- **서킷 브레이커 근접 그룹**: `llm_macro` (7번, 버퍼 `1.93pp`) 및 탈락 처리된 `coded_mean_rev` (2번) 외 추가 낙폭 발생 시 방어력 점검.
- **상위권 방어 전략**: 1위 `xs_short_reversal`의 5D Short Reversal 로직이 현 하락 레짐에서 지속적으로 초과 수익을 유지하는지 관찰.

### 7.2 시장 레짐 관전 포인트
- **SPY 및 QQQ 기술적 지지선 준수 여부**: SPY(727.59)의 20-SMA 및 50-SMA 하회 지속 여부와 QQQ의 660선 지지 테스트 모니터링.
- **변동성 및 거래량 변화**: `breadth_above_sma50_pct` (39.6%)의 추가 하락 또는 반등 여부 확인.
