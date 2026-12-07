# AI Trading Arena 일일 리포트 — Day 8 / 30 (2026-12-07)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE 세션 전개. SPY는 전일 대비 -1.16% 하락한 719.71 마감 (5일 누적 -1.70%, RSI 27.6, 50일 이내 풀백/하락추세 진입). QQQ 역시 -1.81% 하락하며 기술주 중심의 매도 압력 확대 (`rv10_rv60_ratio` 1.64로 변동성 고조).
- **대회 벤치마크 및 전체 성과**: SPY 벤치마크(`ctrl_spy`)는 일일 -1.14% 하락하며 누적 수익률 +2.27% 기록. 전체 36개 에이전트 중 2개 에이전트만 SPY 대비 초과 성과를 기록했으며, 전원 생존(`ACTIVE` 36, `HALT` 0, `BLOWN_UP` 0) 상태 유지.
- **상위 및 하위 에이전트 동향**:
  - 1위: `xs_short_reversal` (코딩 기반, 누적 +3.97%, 일일 -0.52%)이 견조한 방어력으로 선두 수성.
  - 최하위: `llm_macro` (Gemini Flash, 누적 -4.60%, 일일 -2.70%)로 빅테크 및 반도체 롱 포지션 스톱로스 직격탄을 맞으며 부진 심화.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 및 지수 스냅샷
- **SPY**: 종가 `719.71` (-1.16% 1D, -1.70% 5D), ORB Low 이탈(-0.34%), SMA20 대비 -0.58%, SMA50 대비 -4.54%, RSI(14) `27.6`, ATR `2.38`, 52주 고점 대비 `-11.75%`.
- **QQQ**: 종가 `642.74` (-1.81% 1D, -2.32% 5D), ORB 범위 내, SMA20 대비 -0.85%, SMA50 대비 -7.96%, RSI(14) `26.8`, ATR `3.27`, 52주 고점 대비 `-20.24%`.
- **TLT (채권)**: 종가 `80.59` (+0.11% 1D, -1.10% 5D), ORB High 돌파(+0.06%), SMA20 대비 +0.12%, RSI(14) `57.2`, 안전자산 선호 속 강보합.
- **GLD (금)**: 종가 `345.86` (-0.31% 1D, +4.12% 5D), ORB 범위 내, RSI(14) `44.6`, 52주 고점 대비 `-36.65%`.

### 2.2 시장 내부 지표 (Market Internals) 및 폭(Breadth)
- **SMA50 상단 종목 비율**: `37.7%`로 대다수 종목이 중기 이평선 아래로 후퇴.
- **변동성 비율 (`rv10_rv60_ratio`)**: `1.64` (단기 변동성이 중기 변동성을 크게 상회하며 리스크 오프 심화).
- **상대강도(RS vs SPY) 상위**: PANW (+6.59), META (+4.78), DIS (+4.11), PLTR (+3.72), TMO (+3.31).
- **상대강도(RS vs SPY) 하위**: NVDA (-9.39), ORCL (-8.75), TSLA (-8.75), QCOM (-4.87), INTC (-4.16).
- **RSI 과매도 구간**: TSLA (`20.8`), INTC (`23.6`), GE (`24.5`), QCOM (`18.9`), SMH (`25.6`), NVDA (`29.8`), ORCL (`29.2`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Fills | Win Rate (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,396.54 | 524.97 | -0.52% | +3.97% | +1.70 | -2.81% | 45 | 65.0% | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,299.50 | 493.41 | -0.34% | +3.00% | +0.73 | -1.06% | 5 | N/A | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY/대조군 (3) | 10,226.51 | 193.17 | -1.14% | +2.27% | +0.00 | -2.89% | 1 | N/A | ACTIVE |
| 4 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,105.52 | 2,697.91 | +0.03% | +1.06% | -1.21 | -0.69% | 5 | N/A | ACTIVE |
| 5 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,060.13 | 425.23 | -0.26% | +0.60% | -1.67 | -1.41% | 11 | 33.3% | ACTIVE |
| 6 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,038.34 | 6,402.53 | -0.11% | +0.38% | -1.89 | -0.41% | 3 | N/A | ACTIVE |
| 7 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00% | +0.35% | -1.92 | -0.50% | 4 | 100.0% | ACTIVE |
| 8 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,028.07 | 8,075.16 | +0.06% | +0.28% | -1.99 | -1.36% | 5 | 50.0% | ACTIVE |
| 9 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini) | Gemini Flash (4) | 10,010.86 | 5,752.83 | -1.39% | +0.11% | -2.16 | -3.31% | 21 | 44.4% | ACTIVE |
| 10 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,008.85 | 3,241.32 | -0.42% | +0.09% | -2.18 | -0.64% | 5 | N/A | ACTIVE |
| 11 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 학습 (2) | 10,004.09 | 3.83 | -2.14% | +0.04% | -2.23 | -3.48% | 13 | 25.0% | ACTIVE |
| 12 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,003.22 | 10,003.22 | -0.31% | +0.03% | -2.24 | -1.07% | 18 | 55.6% | ACTIVE |
| 13 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini) | Gemini Flash (4) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | -2.27 | 0.00% | 0 | N/A | ACTIVE |
| 14 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | -2.27 | 0.00% | 0 | N/A | ACTIVE |
| 15 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | -2.27 | 0.00% | 0 | N/A | ACTIVE |
| 16 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | -2.27 | 0.00% | 0 | N/A | ACTIVE |
| 17 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00% | -0.04% | -2.31 | -0.06% | 2 | 0.0% | ACTIVE |
| 18 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,988.82 | 3,995.85 | -0.21% | -0.11% | -2.38 | -0.98% | 4 | N/A | ACTIVE |
| 19 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 9,983.27 | 0.00% | -0.17% | -2.44 | -0.17% | 12 | 0.0% | ACTIVE |
| 20 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,983.00 | 2,328.96 | -0.47% | -0.17% | -2.44 | -2.13% | 8 | 50.0% | ACTIVE |
| 21 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,973.27 | 9,973.27 | 0.00% | -0.27% | -2.54 | -0.78% | 22 | 27.3% | ACTIVE |
| 22 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,970.99 | 7,977.03 | -0.45% | -0.29% | -2.56 | -2.05% | 51 | 32.0% | ACTIVE |
| 23 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,966.53 | 5,046.60 | -0.37% | -0.33% | -2.60 | -0.76% | 3 | N/A | ACTIVE |
| 24 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold | SPY/대조군 (3) | 9,961.44 | 4,010.33 | -0.89% | -0.39% | -2.66 | -5.76% | 7 | 0.0% | ACTIVE |
| 25 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,955.07 | 9,955.07 | -0.64% | -0.45% | -2.72 | -0.92% | 32 | 56.2% | ACTIVE |
| 26 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,947.75 | 493.49 | -0.32% | -0.52% | -2.79 | -2.26% | 5 | N/A | ACTIVE |
| 27 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,942.55 | 6,063.95 | -0.05% | -0.57% | -2.84 | -0.98% | 26 | 58.3% | ACTIVE |
| 28 | `llm_technical` | 5. Technical Analyst (Gemini) | Gemini Flash (4) | 9,915.51 | 9,915.51 | -0.51% | -0.84% | -3.11 | -1.82% | 2 | 0.0% | ACTIVE |
| 29 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,895.65 | 3,961.54 | -0.31% | -1.04% | -3.31 | -3.26% | 20 | 25.0% | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 학습 (2) | 9,845.51 | 1.28 | -0.49% | -1.54% | -3.81 | -3.42% | 11 | 0.0% | ACTIVE |
| 31 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY/대조군 (3) | 9,708.15 | 0.68 | -0.18% | -2.92% | -5.19 | -3.77% | 57 | 38.5% | ACTIVE |
| 32 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,700.18 | 0.01 | -1.28% | -3.00% | -5.27 | -4.83% | 65 | 40.0% | ACTIVE |
| 33 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,695.68 | 5,764.46 | -0.39% | -3.04% | -5.31 | -3.39% | 34 | 25.0% | ACTIVE |
| 34 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,673.87 | 4,157.61 | -2.50% | -3.26% | -5.53 | -3.39% | 23 | 30.0% | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,653.87 | 1,970.22 | -1.38% | -3.46% | -5.73 | -3.70% | 12 | 0.0% | ACTIVE |
| 36 | `llm_momentum` (llm_macro)| 7. Macro & Sector Strategist (Gemini) | Gemini Flash (4) | 9,539.57 | 8,101.89 | -2.70% | -4.60% | -6.87 | -6.90% | 13 | 0.0% | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 거래 마찰 ($) | 총 리거부 건수 |
|:---|:---:|:---:|:---:|:---:|:---:|---:|:---:|
| **코딩 기반 (27)** | 27 | -0.38% | -0.26% | -0.11% | 420 | 21.70 | 0 |
| **Gemini Flash LLM (4)** | 4 | -1.15% | -1.33% | -0.42% | 36 | 10.25 | 3 |
| **공시 스타일 학습 (2)** | 2 | -1.31% | -0.75% | -0.75% | 24 | 18.86 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.74% | -0.35% | -0.39% | 65 | 33.16 | 10 |

- **분석**: 리스크 오프 장세 속에서 방어적 ETF 자산 배분 및 저변동성 전략을 포함한 코딩 기반 그룹이 상대적으로 선방(`xs_short_reversal`, `min_variance_etf`). 반면, 개별 테크 및 성장주 비중이 높은 LLM 및 공시 학습 군은 큰 폭의 일일 조정을 기록함.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `0`
- **레짐 플래그 (Regime Flags)**: `C1: false, C2: false, C3: false, C4: false`
- **포지션 슬롯 및 익스포저**: 슬롯 `0`개, 위험 자본(Heat) `$0.0` (한도 `$350.0` / 3.5%), 자본 대비 익스포저 `0.0%`.
- **당일 행동 코드**: `SKIP_REGIME_OFF` (13사이클 전량 하락장 레짐 필터 발동으로 현금 보유 유지).
- **상위 모멘텀 리더 (Top 10)**: WMT (`1.9817`), BRK.B (`1.9708`), COST (`1.9653`), DIS (`1.9491`), TSLA (`1.6666`), V (`1.5813`), PG (`1.5573`), MA (`1.5304`), LLY (`1.5230`), AAPL (`1.5140`).
- **가설 검증 결과**: 시장 전반의 리스크 오프 및 하락 추세(`SPY RSI 27.6`, `SPY 아래 50일 이선`)로 인해 방어 메커니즘이 완벽히 작동하여 신규 진입을 전면 차단함. 무리한 추세 추종을 방지하고 자본을 보존하는 로직이 정상 수행됨.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 트레이드 복기 (Notable Trades)
- **`coded_mean_rev` (2번 에이전트)**: AVGO 종목 숏 포지션 및 스톱로스 체결로 `-$74.03` (-3.75%) 실현 손실 기록. 과매도 구간 진입 직전 변동성 확대에 따른 손절선 터치.
- **`llm_macro` (7번 에이전트)**: TSLA 매도(`-`$133.0, -8.94%), AVGO 매도(`-$84.35`) 등 낙폭 과대 종목의 손절 매물이 출회되며 일일 최대 손실(-2.70%)의 원인이 됨.
- **`coded_trend` (1번 에이전트)**: LMT 매수 후 추세 이탈로 신속하게 손절(-$20.77, -1.07%), 이후 XLC 매수 및 XLRE 익절(+15.41, +0.78%)로 민첩한 대응 수행.

### 6.2 리스크 거부 및 제약 조건 감사 (Rejections)
- **`ctrl_random` (10번 에이전트)**: 총 5건의 매수 주문 거부 발생. 사유는 모두 `Max open positions (5) reached` (최대 허용 보유 포지션 5개 초과).
- **기타 에이전트**: 서킷 브레이커(-3.0% 일일 손실) 도달 에이전트는 없으나, `llm_macro`(-2.70%), `eod_loser_overnight`(-2.50%), `style_congress`(-2.14%)가 임계점 근처에서 거세게 압박받음.

### 6.3 마찰 비용 (Friction) 상위 에이전트
1. `coded_mean_rev` (2번): 총 마찰 비용 **`$98.77`** (초기 자금의 0.99%, 총 65회 체결).
2. `ctrl_random` (10번): 총 마찰 비용 **`$83.51`** (초기 자금의 0.84%, 총 57회 체결).
3. `coded_sector` (4번): 총 마찰 비용 **`$71.91`** (초기 자금의 0.72%, 총 51회 체결).

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 기술적 모니터링 포인트
- **SPY 720선 공방 및 과매도 반발 매수세 유입 여부**: RSI가 27.6까지 하락한 상태에서 낙폭 과대 반발 매수세가 유입될지, 아니면 추가적인 지지선 이탈로 이어질지 관찰.
- **채권(TLT) 및 금(GLD)의 안전자산 피난처 흐름 지속성**: 국채 금리 안정화와 함께 TLT의 밴드 상단 돌파 시도가 방어적 에이전트들의 성과에 미치는 영향 추적.

### 7.2 리스크 관리 대상 에이전트 모니터링
- **서킷 브레이커 버퍼 모니터링**: 
  - `llm_macro` (7번, 버퍼 `3.19pp`), `style_congress` (12번, 버퍼 `6.71pp`), `eod_loser_overnight` (17번, 버퍼 `6.63pp`)의 일일 변동성 및 추가 손실 위험 실시간 주시.
- **고빈도 매매 에이전트의 거래 비용 누적**: 높은 회전율을 보이는 `coded_mean_rev`와 `coded_sector`의 수수료 및 슬리피지(5 bps) 마찰 비용이 순자산에 미치는 영향 관전.
