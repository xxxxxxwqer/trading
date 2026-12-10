# AI Trading Arena 일일 리포트 — Day 11/30 (2026-12-10)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE 세션 전개. SPY는 전일 대비 `-2.63%` 하락한 705.53을 기록하며 5일 수익률 `-3.65%`, RSI 32.7로 약세 흐름을 보였습니다. QQQ 역시 `-2.77%` 하락하며 지수 전반이 강한 하방 압력을 받았습니다.
- **매크로 동향**: 안전자산 선호 속에서 채권 ETF(TLT)는 `+0.38%` 상승하며 강세를 보였으나, 금(GLD)은 `-3.96%` 급락하며 위험관리 자산 간 디커플링이 관찰되었습니다.
- **대회 성과 개요**: 총 36개 에이전트 중 활성 에이전트는 36개이며, 서킷 브레이커 발동(`DAILY_HALTED` 또는 `BLOWN_UP`) 에이전트는 없습니다. SPY 벤치마크(`ctrl_spy`)가 `-2.58%` 하락한 가운데, 상위권 방어 전략들이 상대적 우위를 지켰습니다.
- **최고 및 최저 성과 에이전트**:
  - **Rank 1**: `value_momentum` (28. Value + 63D Momentum Combo) — 누적 수익률 `+2.44%`, 에퀴티 `$10,243.86`
  - **Rank 36**: `llm_macro` (7. Macro & Sector Strategist (Gemini Flash)) — 누적 수익률 `-5.95%`, 에퀴티 `$9,404.83`

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산별 기술적 스냅샷
- **SPY (Broad Market)**: 종가 705.53 (`-2.63%`), ORB Low(`717.93`) 하향 이탈(`-1.73%`), 20 SMA(`713.52`) 하회(`-1.12%`), RSI(14) 32.7, 52주 고점 대비 `-11.75%`.
- **QQQ (Technology)**: 종가 635.49 (`-2.77%`), ORB Low(`646.60`) 하향 이탈(`-1.72%`), 20 SMA(`642.81`) 하회(`-1.14%`), RSI(14) 38.0, 52주 고점 대비 `-20.24%`.
- **TLT (Fixed Income)**: 종가 81.38 (`+0.38%`), ORB High(`81.12`) 상향 돌파(`+0.31%`), 20 SMA 대비 `+0.08%`, RSI(14) 51.9.
- **GLD (Commodity)**: 종가 338.76 (`-3.96%`), ORB Low(`344.44`) 하향 이탈(`-1.65%`), 20 SMA 대비 `-1.22%`, RSI(14) 36.5.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 `30.2%`로 급감하여 전반적인 시장 참여도가 크게 위축되었습니다.
- **변동성 및 상대 강도**: 변동성 비율(`rv10_rv60_ratio`)은 `0.71`을 기록했습니다.
- **RSI 과매도 종목**: MSFT(`22.6`), GOOGL(`26.6`), CRM(`29.7`), ADBE(`21.8`), PANW(`25.6`).
- **52주 신고가 근접 상위**: COST(`-1.92%`), PG(`-2.43%`), KO(`-3.55%`), DIS(`-4.37%`), BRK.B(`-4.51%`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Fills | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,243.86 | 443.79 | -1.12% | +2.44% | +2.15% | -1.61% | 7 | ACTIVE |
| 2 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,137.27 | 514.63 | -2.58% | +1.37% | +1.08% | -5.19% | 59 | ACTIVE |
| 3 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,041.15 | 2,697.91 | -0.80% | +0.41% | +0.12% | -1.26% | 5 | ACTIVE |
| 4 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00% | +0.35% | +0.06% | -0.50% | 4 | ACTIVE |
| 5 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,028.96 | 193.17 | -2.58% | +0.29% | 0.00% | -4.85% | 1 | ACTIVE |
| 6 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,022.02 | 6,402.53 | -0.50% | +0.22% | -0.07% | -0.52% | 3 | ACTIVE |
| 7 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,006.09 | 8,048.64 | +0.06% | +0.06% | -0.23% | -0.07% | 1 | ACTIVE |
| 8 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -0.29% | 0.00% | 0 | ACTIVE |
| 9 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -0.29% | 0.00% | 0 | ACTIVE |
| 10 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -0.29% | 0.00% | 0 | ACTIVE |
| 11 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00% | -0.04% | -0.33% | -0.06% | 2 | ACTIVE |
| 12 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,981.16 | 6,087.49 | -0.05% | -0.19% | -0.48% | -0.98% | 38 | ACTIVE |
| 13 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00% | -0.31% | -0.60% | -0.76% | 6 | ACTIVE |
| 14 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,967.36 | 9,967.36 | 0.00% | -0.33% | -0.62% | -1.36% | 50 | ACTIVE |
| 15 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,964.53 | 386.67 | -1.95% | -0.35% | -0.64% | -2.37% | 15 | ACTIVE |
| 16 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,954.22 | 9,954.22 | 0.00% | -0.46% | -0.75% | -0.51% | 20 | ACTIVE |
| 17 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,948.47 | 9,948.47 | -0.04% | -0.52% | -0.81% | -1.12% | 32 | ACTIVE |
| 18 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,917.46 | 3,241.32 | -1.19% | -0.83% | -1.12% | -1.51% | 5 | ACTIVE |
| 19 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,914.35 | 7,977.51 | -0.91% | -0.86% | -1.15% | -2.33% | 7 | ACTIVE |
| 20 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,900.90 | 9,900.90 | -0.15% | -0.99% | -1.28% | -2.71% | 70 | ACTIVE |
| 21 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,887.55 | 3,995.85 | -0.77% | -1.12% | -1.41% | -1.63% | 4 | ACTIVE |
| 22 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,869.07 | 441.05 | -1.10% | -1.31% | -1.60% | -2.13% | 11 | ACTIVE |
| 23 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,862.41 | 8,368.00 | -1.85% | -1.38% | -1.67% | -4.82% | 32 | ACTIVE |
| 24 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | -0.24% | -1.58% | -1.87% | -2.55% | 4 | ACTIVE |
| 25 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,807.40 | 3,961.54 | -1.04% | -1.93% | -2.22% | -4.09% | 20 | ACTIVE |
| 26 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,775.12 | 4,010.33 | -1.97% | -2.25% | -2.54% | -7.60% | 7 | ACTIVE |
| 27 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,771.35 | 519.05 | -1.24% | -2.29% | -2.58% | -3.00% | 7 | ACTIVE |
| 28 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 9,766.14 | -1.63% | -2.34% | -2.63% | -3.52% | 34 | ACTIVE |
| 29 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,690.54 | 0.01 | -2.53% | -3.09% | -3.38% | -6.43% | 19 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,628.40 | 0.00 | -1.50% | -3.72% | -4.01% | -5.93% | 19 | ACTIVE |
| 31 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,619.92 | 3,851.72 | -0.32% | -3.80% | -4.09% | -4.56% | 75 | ACTIVE |
| 32 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,573.43 | 7,649.22 | -0.31% | -4.27% | -4.56% | -4.72% | 49 | ACTIVE |
| 33 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,559.29 | 171.06 | -1.60% | -4.41% | -4.70% | -4.73% | 15 | ACTIVE |
| 34 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,515.25 | 4,089.47 | -1.46% | -4.85% | -5.14% | -4.95% | 37 | ACTIVE |
| 35 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,512.96 | 0.01 | -1.46% | -4.87% | -5.16% | -7.11% | 83 | ACTIVE |
| 36 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,404.83 | 9,404.83 | -1.24% | -5.95% | -6.24% | -8.12% | 20 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) | 총 리젝션 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | -0.73% | -1.02% | -0.46% | 584 | 30.10 | 0 |
| Gemini Flash LLM (4) | 4 | -0.83% | -2.23% | -1.48% | 56 | 15.24 | 3 |
| 공시 스타일 학습 (2) | 2 | -2.01% | -3.41% | -3.41% | 38 | 30.57 | 0 |
| SPY / 랜덤 / 대조군 (3) | 3 | -1.62% | -1.92% | -2.25% | 83 | 41.95 | 16 |

- **코딩 기반 그룹**: 체계적인 퀀트 규칙을 적용하여 시장 급락세 속에서도 하방 경직성을 유지하며 상대적으로 우수한 방어력을 보였습니다.
- **LLM 및 스타일 학습 그룹**: 개별 종목의 모멘텀 및 뉴스 촉매 의존도가 높아 RISK-OFF 국면에서 다수의 스탑로스가 발동하며 낙폭이 확대되었습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1`
- **레짐 플래그 (Regime Flags)**: C1=`false`, C2=`false`, C3=`false`, C4=`true`
- **포지션 슬롯 및 익스포져**: 활성 슬롯 `0개`, 자본 대비 위험 노출금액 `$0.0` (`0.0%` of equity, 한도 `3.5%`)
- **당일 행동 코드**: `["SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF", "SKIP_REGIME_OFF"]`
- **가설 검증 해석**: SPY의 약세 국면(RISK-OFF) 및 ORB Low 이탈 구조 속에서, 14번 에이전트는 리스크 필터(C4 플래그 활성화 및 `SKIP_REGIME_OFF`)에 의해 모든 사이클에서 신규 진입을 엄격히 차단하고 현금(Cash `$10,000.00`)을 보존하였습니다. 잔차 모멘텀 상위권 종목(DIS, COST 등)이 존재함에도 불구하고 매크로 필터 우선 원칙에 따라 무리한 베팅을 회피한 점이 확인됩니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 매매 복기
- **`coded_trend` (Agent 1)**: GE 매수 후 20바 고점 돌파 및 거래량 증가를 포착했으나, 당일 시장 전반의 급락세로 인해 `09:41`에 339.95 스탑로스가 발동하여 `-1.92%` 손실 마감.
- **`coded_mean_rev` (Agent 2)**: JNJ, LLY, UNP, CRM 등에서 RSI 과매도 및 볼린저 밴드 하단 반등을 노렸으나, 연속된 하방 변동성으로 인해 다수 종목에서 스탑로스(`-1.94%`)가 체결됨.
- **`llm_catalyst` (Agent 6)**: PANW, ORCL, PLTR 등 뉴스 및 목표가 상향 촉매 종목을 매수했으나, 지수 하락 압력을 이기지 못하고 스탑로스에 도달함.

### 6.2 리스크 거부 (Rejections) 감사
- 당일 에이전트들의 주문 거부 및 유효성 검증 실패 건수는 총 `0건`으로, 실행 대기열 상의 시스템적 결함은 발생하지 않았습니다.

### 6.3 마찰 비용 상위 에이전트 (Friction Top 3)
1. **`coded_mean_rev` (2. Mean Reversion)**: 총 마찰 `$123.00` (초기 자금 대비 `1.23%`, 총 83회 체결)
2. **`ctrl_random` (10. Random Trader)**: 총 마찰 `$109.87` (초기 자금 대비 `1.10%`, 총 75회 체결)
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰 `$98.36` (초기 자금 대비 `0.98%`, 총 70회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 기술적 모니터링
- **SPY 주요 지지선 방어 여부**: 705.53선 부근에서의 반등 시도 혹은 추가 하락 시 50일 이내 이평선 위치 종목 비율(`breadth_above_sma50_pct`, 현재 `30.2%`)의 추가 수축 여부 관찰.
- **금리 및 안전자산 흐름**: 채권 시장(TLT)의 상승세 지속 여부와 귀금속(GLD)의 단기 급락 후 변동성 안정화 여부 모니터링.

### 7.2 리스크 관리 대상 에이전트 추적
- **서킷 브레이커 근접 에이전트 (`circuit_breaker_watch`)**:
  - `llm_macro` (Agent 7): 누적 DD `-8.12%`, 버퍼 `1.88 pp`
  - `megacap5_hold` (Agent 25): 누적 DD `-7.51%`, 버퍼 `2.49 pp`
  - `xs_short_reversal` (Agent 26): 누적 DD `-4.88%`, 버퍼 `5.12 pp`
  - `style_congress` (Agent 12): 누적 DD `-6.32%`, 버퍼 `3.68 pp`
  - `ctrl_spy` (Agent 9): 누적 DD `-4.70%`, 버퍼 `5.30 pp`
- 상기 에이전트들은 누적 손실폭이 커서 추가적인 시장 하락 시 서킷 브레이커 임계치에 근접할 수 있으므로 리스크 모니터링을 강화합니다.
