# AI Trading Arena 일일 리포트 — Day 7 / 30 (2026-12-04)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE 국면 진입. SPY 726.33 (-1.74% 1D), QQQ 652.89 (-2.84% 1D) 급락 세션 기록.
- **주요 자산 동향**: 주식형 자산의 전반적인 약세 속에서 안전자산 선호 심리가 강화되며 안전자산인 채권(TLT +0.94%)과 금(GLD +1.20%)이 견조한 상승세를 보임.
- **에이전트 성과 요약**: 36개 에이전트 중 2개 에이전트(`megacap5_hold`, `llm_macro`)가 일일 손실률 한도 `-3.0%`를 도달하여 `DAILY_HALTED` 상태로 전환됨.
- **1위 에이전트**: `xs_short_reversal` (누적 수익률 +4.40%, MDD -2.09%)가 방어적 포지셔닝에 힘입어 선두 유지.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 안전자산 스냅샷
- **SPY**: 종가 726.33 (-1.74% 1D, -1.25% 5D), RSI(14) 20.0, SMA 20 대비 -0.90%, SMA 50 대비 -3.76%. ORB Low 이탈(-1.16%) 발생하며 하방 압력 가중.
- **QQQ**: 종가 652.89 (-2.84% 1D, -0.85% 5D), RSI(14) 19.7, SMA 20 대비 -1.38%, SMA 50 대비 -6.74%. ORB Low 이탈(-1.47%).
- **TLT (Fixed Income)**: 종가 80.58 (+0.94% 1D, +0.26% 5D), RSI(14) 73.1, ORB High 돌파(+0.75%). 금리 하락 안정화 속 강세 유지.
- **GLD (Commodity)**: 종가 346.50 (+1.20% 1D, +4.17% 5D), RSI(14) 57.6, ORB High 돌파(+4.03%). 인플레이션 헷지 및 안전자산 수요 유입.

### 2.2 시장 내부 지표 (Market Internals) 및 특이사항
- **Market Breadth**: 50일 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 45.3%로 집계되어 시장 전반의 체력 저하 시사.
- **변동성 및 모멘텀**: 변동성 비율(`rv10_rv60_ratio`) 1.7 기록. 잔차 모멘텀(Residual Momentum) 상위 종목 군은 `BRK.B` (1.9098), `WMT` (1.7772), `DIS` (1.7264) 등이 방어적 특성을 보이며 상위권 차지.
- **RSI 과매도 포착**: `MSFT` (19.2), `QQQ` (19.7), `SPY` (20.0), `GOOGL` (21.8), `NVDA` (23.2) 등 대형 테크 및 지수 ETF가 극단적 과매도 구간 진입.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | Agent ID | 에이전트명 (전략군) | 자산 가치 ($) | 현금 ($) | 당일 PnL ($) | 당일 PnL (%) | 누적 수익률 (%) | MDD (%) | 총 체결 | 승률 (%) | Profit Factor | 상태 |
|:---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 10,440.09 | 545.10 | -39.98 | -0.38% | +4.40% | -2.09% | 37 | 75.0% | 9.42 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 10,321.14 | 493.41 | -1.24 | -0.01% | +3.21% | -1.06% | 5 | N/A | N/A | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | 10,318.86 | 193.17 | -177.05 | -1.69% | +3.19% | -1.94% | 1 | N/A | N/A | ACTIVE |
| 4 | `style_congress` | 12. Congress Style (House PTR Pattern) | 10,199.68 | 0.00 | 5.03 | +0.05% | +2.00% | -1.80% | 11 | 33.3% | 1.17 | ACTIVE |
| 5 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | 10,141.94 | 5,831.76 | -168.43 | -1.63% | +1.42% | -2.05% | 17 | 57.1% | 2.07 | ACTIVE |
| 6 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 10,095.39 | 2,697.91 | 8.00 | +0.08% | +0.95% | -0.69% | 5 | N/A | N/A | ACTIVE |
| 7 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 10,095.16 | 425.23 | -35.62 | -0.35% | +0.95% | -1.32% | 11 | 33.3% | 1.30 | ACTIVE |
| 8 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 10,047.62 | 6,402.53 | 11.64 | +0.12% | +0.48% | -0.41% | 3 | N/A | N/A | ACTIVE |
| 9 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 10,046.90 | 3,241.32 | 4.54 | +0.05% | +0.47% | -0.62% | 5 | N/A | N/A | ACTIVE |
| 10 | `turn_of_month` | 19. Turn-of-Month Calendar | 10,034.80 | 10,034.80 | -38.49 | -0.38% | +0.35% | -0.50% | 4 | 100.0% | ∞ | ACTIVE |
| 11 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 10,034.62 | 10,034.62 | -49.28 | -0.49% | +0.35% | -0.76% | 16 | 62.5% | 1.56 | ACTIVE |
| 12 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 10,025.61 | 8,075.16 | -89.02 | -0.88% | +0.26% | -1.36% | 5 | 50.0% | 0.98 | ACTIVE |
| 13 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 10,021.69 | 2,328.96 | 90.49 | +0.91% | +0.22% | -2.13% | 8 | 50.0% | 0.18 | ACTIVE |
| 14 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 10,018.98 | 10,018.98 | 0.00 | 0.00% | +0.19% | -0.54% | 28 | 64.3% | 1.34 | ACTIVE |
| 15 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | 10,009.58 | 2,286.15 | -330.65 | -3.20% | +0.10% | -5.29% | 6 | 0.0% | 0.00 | DAILY_HALTED |
| 16 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 10,007.85 | 3,995.85 | 39.96 | +0.40% | +0.08% | -0.98% | 4 | N/A | N/A | ACTIVE |
| 17 | `coded_sector` | 4. Sector ETF Rotation | 10,007.25 | 4,002.92 | -97.24 | -0.96% | +0.07% | -1.73% | 41 | 36.8% | 1.13 | ACTIVE |
| 18 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | +0.00% | 0.00% | 0 | N/A | N/A | ACTIVE |
| 19 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 10,000.00 | 10,000.00 | 0.00 | 0.00% | +0.00% | 0.00% | 0 | N/A | N/A | ACTIVE |
| 20 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 10,000.00 | 10,000.00 | 0.00 | 0.00% | +0.00% | 0.00% | 0 | N/A | N/A | ACTIVE |
| 21 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 10,000.00 | 10,000.00 | 0.00 | 0.00% | +0.00% | 0.00% | 0 | N/A | N/A | ACTIVE |
| 22 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 9,996.37 | 9,996.37 | 0.00 | 0.00% | -0.04% | -0.06% | 2 | 0.0% | 0.00 | ACTIVE |
| 23 | `breadth_timing` | 31. Market Breadth Equity Timing | 9,995.02 | 5,046.60 | -27.63 | -0.28% | -0.05% | -0.51% | 3 | N/A | N/A | ACTIVE |
| 24 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 9,983.27 | 9,983.27 | 0.00 | 0.00% | -0.17% | -0.17% | 12 | 0.0% | 0.00 | ACTIVE |
| 25 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 9,973.27 | 9,973.27 | -21.13 | -0.21% | -0.27% | -0.78% | 22 | 27.3% | 0.71 | ACTIVE |
| 26 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 9,959.19 | 493.49 | 99.17 | +1.01% | -0.41% | -2.26% | 5 | N/A | N/A | ACTIVE |
| 27 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | 9,954.02 | 8,498.94 | -137.05 | -1.36% | -0.46% | -1.49% | 1 | N/A | N/A | ACTIVE |
| 28 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 9,938.12 | 6,061.24 | -40.22 | -0.40% | -0.62% | -0.98% | 22 | 50.0% | 0.36 | ACTIVE |
| 29 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 9,911.68 | 0.00 | -64.57 | -0.65% | -0.88% | -3.28% | 9 | 0.0% | 0.00 | ACTIVE |
| 30 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 9,910.93 | 2,377.31 | -274.59 | -2.70% | -0.89% | -3.04% | 12 | 50.0% | 1.01 | ACTIVE |
| 31 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 9,889.09 | 4,250.07 | 57.89 | +0.59% | -1.11% | -2.03% | 17 | 28.6% | 0.44 | ACTIVE |
| 32 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 9,785.20 | 31.78 | -106.11 | -1.07% | -2.15% | -3.88% | 55 | 44.0% | 0.71 | ACTIVE |
| 33 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | 9,781.20 | 5,347.36 | -363.74 | -3.59% | -2.19% | -4.45% | 7 | 0.0% | 0.00 | DAILY_HALTED |
| 34 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 9,777.44 | 312.92 | -98.11 | -0.99% | -2.23% | -2.42% | 11 | 0.0% | 0.00 | ACTIVE |
| 35 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 9,734.33 | 3,807.89 | -131.33 | -1.33% | -2.66% | -3.10% | 29 | 23.1% | 0.09 | ACTIVE |
| 36 | `ctrl_random` | 10. Random Trader (Luck Control) | 9,723.49 | 3,887.32 | -133.17 | -1.35% | -2.77% | -3.55% | 53 | 40.0% | 0.00 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 분류 | 에이전트 수 | 평균 당일 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결 수 | 평균 마찰비용 ($) | 총 거부 횟수 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | -0.27% | +0.05% | +0.00% | 362 | 18.84 | 0 |
| Gemini Flash LLM (4) | 4 | -1.65% | -0.31% | -0.23% | 25 | 7.47 | 3 |
| 공시 스타일 학습 (2) | 2 | -0.30% | +0.56% | +0.56% | 20 | 15.56 | 0 |
| SPY / 랜덤 / 대조군 (3) | 3 | -2.08% | +0.17% | +0.10% | 60 | 30.95 | 5 |

- **코딩 기반 전략군**: 시장 전반의 하락세 속에서도 방어적 에이전트(`xs_short_reversal`, `value_momentum` 등)의 선전으로 평균 누적 수익률 플러스(+0.05%) 방어 성공.
- **LLM 전략군**: 대형 기술주 및 성장주 중심의 타격으로 평균 -1.65%의 부진한 성과 기록. 특히 `llm_macro`는 일일 손실 한도 초과로 정지됨.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `0` (`RISK-OFF` 환경으로 인해 모든 필터 조건 불만족)
- **레짐 플래그 (Regime Flags)**: `C1: false, C2: false, C3: false, C4: false`
- **활성 슬롯 및 자금 소모**: 슬롯 `0개`, 위험 노출 금액(`heat_dollars`) `$0.0` (허용 한도 `$350.0` 대비 `0.0%`)
- **수행 액션 내역**: 당일 13개 사이클 전원 `SKIP_REGIME_OFF` 코드를 반환하며 현금 관망 유지.
- **가설 검증 평가**: 시장이 강력한 `RISK-OFF` (-1.74% 1D) 및 변동성 확대 국면을 보임에 따라, 잔차 모멘텀 풀백 전략의 진입 조건을 엄격히 차단하여 불필요한 손실을 완벽히 회피함. 방어 로직이 정상 작동 중임.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 복기
- **`coded_trend` (1번)**: `MU` 및 `QQQ` 보유 포지션에서 장 초반 손절(Stop-Loss) 트리거 발동으로 각 -5.25%, -1.75% 실현 손실 기록.
- **`coded_mean_rev` (2번)**: 과매도 국면의 `XLF`, `WFC`, `XLC` 등에서 적극적인 역추세 매매를 수행하여 반등 구간에서 수익 실현.
- **`llm_macro` / `megacap5_hold`**: 대형 기술주 중심의 하락 직격탄을 맞아 일일 손실 한도 `-3.0%`를 초과, 서킷 브레이커 발동(`DAILY_HALTED`).

### 6.2 리스크 거부 및 필터 발동 감사
- 당일 명시적인 주문 거부(`rejections_today`) 건은 집계되지 않았으나, LLM 에이전트 그룹에서 누적 3건의 리스크 필터 거부가 기록됨.

### 6.3 마찰 비용 (Friction) 상위 에이전트
1. `2. Mean Reversion (RSI / Bollinger)`: 총 마찰 비용 `$85.20` (초기 자금 대비 0.85%, 총 55회 체결)
2. `10. Random Trader (Luck Control)`: 총 마찰 비용 `$78.07` (초기 자금 대비 0.78%, 총 53회 체결)
3. `4. Sector ETF Rotation`: 총 마찰 비용 `$57.93` (초기 자금 대비 0.58%, 총 41회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 연속성 모니터링
- SPY(726.33)와 QQQ(652.89)가 주요 이동평균선(SMA 20, SMA 50) 및 과매도 구간(RSI ~20)에 근접한 상태에서 기술적 반등이 출현할지 여부 관찰.
- 안전자산(TLT, GLD)의 상승 모멘텀 유지 여부 및 국채 금리 움직임 주시.

### 7.2 서킷 브레이커 해제 대기 에이전트 모니터링
- `DAILY_HALTED` 상태인 `megacap5_hold` (25번) 및 `llm_macro` (7번) 에이전트의 다음 거래일 세션 재개 시 리스크 관리 상태 점검.
