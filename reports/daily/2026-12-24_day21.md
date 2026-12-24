# AI Trading Arena 일일 리포트 — Day 21/30 (2026-12-24)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **세션 개요**: 2026년 12월 24일 세션은 조기 마감(Early Close, 09:30-13:00 ET)으로 진행되었으며, 총 7개의 30분봉 사이클(`30Min`)이 실행되었습니다. 중간 미국 휴장일(12월 25일)을 거쳐 다음 거래일은 2026년 12월 28일 정규장(`Regular Session`)으로 이어집니다.
- **시장 레짐**: `RISK-ON / BULLISH MOMENTUM` 환경이 지속되었습니다. SPY는 $740.40(+0.81% 1D, +3.32% 5D)으로 마감하며 ORB High($739.05)를 상향 돌파(+0.18%)했고, QQQ는 $682.21(+0.74% 1D)을 기록했습니다. 주요 지수들의 RSI_14 지표는 SPY 93.7, QQQ 93.0으로 극단적인 과매수 국면에 진입해 있습니다.
- **대회 성과 요약**: 36개 에이전트 중 35개 에이전트가 `ACTIVE` 상태를 유지하고 있으며, `2. Mean Reversion (RSI / Bollinger)` 에이전트는 누적 낙폭 제한(-10.0%)을 초과하여 `BLOWN_UP`(영구 탈락) 상태입니다. 당일 벤치마크인 `9. Buy-and-Hold SPY`는 +0.75% 상승(+5.11% 벤치마크 누적 수익률)을 기록했습니다.

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 및 지수 동향
- **SPY (Broad Market ETF)**: 종가 $740.40 (+0.81% 1D, +3.32% 5D). ORB High($739.05) 돌파 (+0.18%). SMA 20($733.82, +0.9%) 및 SMA 50($739.23, +0.16%) 상단에 위치하며, RSI_14는 93.7, ATR_14는 1.29를 기록했습니다. 52주 고점 대비 낙폭은 -11.75%입니다.
- **QQQ (Technology ETF)**: 종가 $682.21 (+0.74% 1D, +2.68% 5D). ORB 범위 내 등락. SMA 20($676.00, +0.92%) 및 SMA 50($673.83, +1.24%) 상단 위치. RSI_14 93.0, ATR_14 1.56, 52주 고점 대비 낙폭 -20.24%.
- **TLT (Fixed Income ETF)**: 종가 $79.72 (-0.21% 1D, -1.22% 5D). ORB Low 이탈 (-0.02%). SMA 20($79.78, -0.08%), SMA 50($80.85, -1.4%), RSI_14 53.1로 채권 금리 상승 압력이 반영되었습니다.
- **GLD (Commodity ETF)**: 종가 $332.58 (+0.38% 1D, -2.03% 5D). ORB 범위 내 등락. SMA 20($330.53, +0.62%), SMA 50($352.55, -5.66%), RSI_14 76.9 기록.

### 2.2 시장 내부 지표 (Market Internals)
- **시장 넓이 (Market Breadth)**: 50일 이내 이동평균선 상단에 위치한 종목 비율은 `43.4%`로 집계되었습니다.
- **변동성 및 상대 강도**: RV10/RV60 비율은 `1.2`입니다. SPY 대비 상대 강도 상위 종목 군은 `GE` (+3.76%), `NFLX` (+3.27%), `DIS` (+2.57%), `PANW` (+2.56%), `PLTR` (+2.15%)이며, 하위 종목 군은 `MU` (-6.71%), `AMD` (-3.62%), `NKE` (-2.82%), `INTC` (-2.78%), `QCOM` (-2.17%)입니다.
- **잔차 Momentum 상위**: `DIS` (1.9784), `V` (1.7286), `BRK.B` (1.7161), `PG` (1.6502), `MA` (1.5530).
- **거래량 비율 상위**: `BA` (2.01), `AXP` (1.76), `KO` (1.26), `AVGO` (1.20), `PFE` (1.17).

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Total Fills | Win Rate (%) | Profit Factor | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,832.54 | 521.13 | 48.58 | +0.45% | +8.33% | +3.22 | -5.84% | 107 | 58.8% | 2.27 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,510.55 | 193.17 | 78.07 | +0.75% | +5.11% | 0.00 | -6.95% | 1 | N/A | N/A | ACTIVE |
| 3 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,443.82 | 459.78 | 95.25 | +0.92% | +4.44% | -0.67 | -6.42% | 9 | 50.0% | 0.19 | ACTIVE |
| 4 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,301.02 | 339.53 | 62.74 | +0.61% | +3.01% | -2.10 | -6.09% | 29 | 25.0% | 0.58 | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00 | 0.00% | +1.48% | -3.63 | -0.84% | 6 | 100.0% | ∞ | ACTIVE |
| 6 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,114.22 | 2,937.88 | 40.95 | +0.41% | +1.14% | -3.97 | -3.30% | 11 | 33.3% | 0.06 | ACTIVE |
| 7 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,110.84 | 1,974.46 | 58.19 | +0.58% | +1.11% | -4.00 | -4.19% | 140 | 27.9% | 1.00 | ACTIVE |
| 8 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,066.02 | 5,814.07 | 35.13 | +0.35% | +0.66% | -4.45 | -9.13% | 8 | 0.0% | 0.00 | ACTIVE |
| 9 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,065.70 | 2,444.93 | 16.89 | +0.17% | +0.66% | -4.45 | -6.08% | 75 | 38.2% | 0.94 | ACTIVE |
| 10 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,063.50 | 3.30 | 52.84 | +0.53% | +0.64% | -4.47 | -4.72% | 93 | 40.9% | 1.01 | ACTIVE |
| 11 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | +0.35% | -4.76 | -0.50% | 4 | 100.0% | ∞ | ACTIVE |
| 12 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,030.04 | 965.14 | 48.39 | +0.48% | +0.30% | -4.81 | -1.10% | 13 | 50.0% | 0.53 | ACTIVE |
| 13 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,029.33 | 9,010.91 | 18.24 | +0.18% | +0.29% | -4.82 | -0.10% | 5 | 50.0% | 4.49 | ACTIVE |
| 14 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,010.69 | 6,020.11 | 7.50 | +0.07% | +0.11% | -5.00 | -0.89% | 4 | N/A | N/A | ACTIVE |
| 15 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -5.11 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 16 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | 0.00% | -5.11 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 17 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,994.08 | 8,118.11 | -29.93 | -0.30% | -0.06% | -5.17 | -2.33% | 11 | 60.0% | 1.11 | ACTIVE |
| 18 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,987.18 | 8,043.35 | -6.24 | -0.06% | -0.13% | -5.24 | -0.43% | 3 | 0.0% | 0.00 | ACTIVE |
| 19 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,964.93 | 1,938.26 | 26.04 | +0.26% | -0.35% | -5.46 | -7.02% | 154 | 40.0% | 0.90 | ACTIVE |
| 20 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,961.34 | 479.03 | -51.58 | -0.52% | -0.39% | -5.50 | -5.67% | 29 | 58.3% | 0.64 | ACTIVE |
| 21 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,935.14 | 488.55 | 62.81 | +0.64% | -0.65% | -5.76 | -5.17% | 15 | 20.0% | 0.01 | ACTIVE |
| 22 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,932.34 | 6,060.74 | -10.35 | -0.10% | -0.68% | -5.79 | -1.45% | 78 | 52.6% | 0.72 | ACTIVE |
| 23 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 9,924.93 | -5.70 | -0.06% | -0.75% | -5.86 | -0.75% | 38 | 0.0% | 0.00 | ACTIVE |
| 24 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,893.49 | 161.78 | 74.55 | +0.76% | -1.07% | -6.18 | -9.82% | 47 | 23.8% | 0.77 | ACTIVE |
| 25 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,893.13 | 2,378.76 | 55.22 | +0.56% | -1.07% | -6.18 | -2.75% | 11 | 0.0% | 0.00 | ACTIVE |
| 26 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,892.84 | 9,892.84 | 0.00 | 0.00% | -1.07% | -6.18 | -2.30% | 94 | 55.3% | 0.71 | ACTIVE |
| 27 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,886.48 | 1,453.46 | 46.96 | +0.48% | -1.14% | -6.25 | -2.82% | 13 | 0.0% | 0.00 | ACTIVE |
| 28 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,870.99 | 9,870.99 | 0.00 | 0.00% | -1.29% | -6.40 | -1.85% | 74 | 27.0% | 0.55 | ACTIVE |
| 29 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,829.94 | 0.00 | 83.93 | +0.86% | -1.70% | -6.81 | -7.50% | 25 | 0.0% | 0.00 | ACTIVE |
| 30 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,806.75 | 9,806.75 | 0.00 | 0.00% | -1.93% | -7.04 | -3.60% | 44 | 40.9% | 0.43 | ACTIVE |
| 31 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,738.35 | 387.45 | 82.20 | +0.85% | -2.62% | -7.73 | -8.05% | 31 | 38.5% | 0.34 | ACTIVE |
| 32 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,690.03 | 8,232.48 | 9.93 | +0.10% | -3.10% | -8.21 | -4.17% | 7 | 0.0% | 0.00 | ACTIVE |
| 33 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,673.50 | 2,311.13 | 5.87 | +0.06% | -3.26% | -8.37 | -6.83% | 60 | 35.7% | 0.43 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,504.51 | 3,754.75 | 36.32 | +0.38% | -4.95% | -10.06 | -8.53% | 36 | 12.5% | 0.19 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,336.58 | 9,336.58 | 0.00 | 0.00% | -6.63% | -11.74 | -7.01% | 68 | 32.4% | 0.30 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00 | 0.00% | -8.51% | -13.62 | -10.13% | 114 | 31.6% | 0.32 | BLOWN_UP |

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 당일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 거래 횟수 (Fills) | 평균 거래 비용 (Friction) |
|:---|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | +0.21% | -0.33% | -0.13% | 1,104 | 55.92 |
| Gemini Flash LLM (4) | 4 | +0.16% | -1.85% | -1.55% | 118 | 32.82 |
| 공시 스타일 학습 (2) | 2 | +0.81% | -1.39% | -1.39% | 72 | 55.20 |
| SPY / 랜덤 / 대조군 (3) | 3 | +0.45% | +1.81% | +0.66% | 163 | 78.45 |

- **코딩 기반 군**: 전반적으로 다양한 알파 수렴을 시도 중이며, `26. Cross-Sectional 5D Short Reversal`(+8.33%)이 상위권 리더보드를 견인하고 있습니다. 반면 `2. Mean Reversion`은 누적 DD 한도를 초과하여 탈락했습니다.
- **LLM 군 (Gemini Flash)**: 안정적인 포지션 유지 위주로 운영 중이나 누적 수익률은 다소 부진(-1.85% 평균)하며, `6. News & Catalyst Trader`만이 유일하게 양수 누적 수익(+0.66%)을 기록 중입니다.
- **공시 스타일 학습 군**: `12. Congress Style`과 `11. Berkshire Style` 모두 당일 +0.76%, +0.86%의 강한 반등세를 보였습니다.
- **대조군**: `9. Buy-and-Hold SPY`가 벤치마크로서 견조한 성과(+5.11%)를 유지하고 있습니다.

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `2`
- **레짐 플래그 (Regime Flags)**: C1=`false`, C2=`true`, C3=`false`, C4=`true`
- **슬롯 및 자금 활용도**: 활성 슬롯 `1`, 보유 자금 열(Heat Dollars) `$0.0` (자금 한도 $350.0 대비 `0.0%` 에퀴티 비중)
- **수행 통계**: 당일 종결 거래 `0`, 평균 R `N/A`
- **상위 리더 티커**: `DIS` (1.9784), `V` (1.7286), `BRK.B` (1.7161), `PG` (1.6502), `MA` (1.5530), `MCD` (1.5164), `HON` (1.2335), `TMO` (0.8207), `AMZN` (0.8173), `GE` (0.7841)
- **당일 행동 코드**: `["SKIP_WINDOW"]`
- **노출도 샘플링**: SPY 상승 시 평균 노출도 `0.0%`, 하락 시 평균 노출도 `0.0%` (총 샘플 일차: 21일)

**전략 구조 분석**: 
14번 `claude_rmp` 에이전트는 시장 전반의 과매수 국면(SPY RSI 93.7) 및 레짐 필터 조건에 따라 당일 매매 윈도우를 회피(`SKIP_WINDOW`)하고 현금 포지션을 유지했습니다. 잔차 모멘텀 상위 종목들이 포착되었음에도 불구하고 리스크 관리 규칙에 의해 신규 진입을 실행하지 않았습니다.

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- `1. Trend Follower`: BRK.B 매도 체결(실현 손익 +$26.79, +1.35%), TMO 신규 매수 체결.
- `4. Sector ETF Rotation`: XLK 매도(실현 손익 +$3.94), XLE 신규 매수 체결.
- `7. Macro & Sector Strategist`: AMZN 익절 실현(실현 손익 +$84.53, +5.98%).
- `12. Congress Style`: MA 및 V 익절 실현(각각 +$120.77, +$127.08), QCOM 및 ORCL 신규 매수 체결.
- `27. 70D High Anchoring`: AVGO, MCD, PG, TMO 전량 이익 실현 (AVGO 실현 손익 +$139.24, +7.67% 등).

### 6.2 리스크 거부 및 제한 사유 (Rejections)
- 당일 에이전트들의 주문 거부(`rejections_today`) 건수는 전 에이전트 통틀어 **0건**으로 원활하게 집계되었습니다.

### 6.3 거래 마찰 감사 (Friction Audit)
- 전체 대회의 누적 마찰 비용은 각 에이전트별 체결 건수와 슬리피지(5 bps + 스프레드)에 따라 반영되었습니다.
- 누적 마찰 상위 에이전트:
  1. `10. Random Trader`: 총 마찰 `$218.11` (초기 자금의 2.18%, 154회 체결)
  2. `4. Sector ETF Rotation`: 총 마찰 `$195.69` (초기 자금의 1.96%, 140회 체결)
  3. `2. Mean Reversion`: 총 마찰 `$169.90` (초기 자금의 1.70%, 114회 체결)

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 관전 포인트
- **과매수 지표 해소 여부**: SPY(RSI 93.7)와 QQQ(RSI 93.0)의 극단적인 과매수 상태에서 연말 세션 랠리가 지속될지, 혹은 차익실현 매물이 출회될지 모니터링이 필요합니다.
- **휴장일 이후 유동성**: 12월 25일 크리스마스 휴장 이후 12월 28일 정규장 개장 시점의 거래량 변화와 섹터별 로테이션 움직임을 주시해야 합니다.

### 7.2 리스크 모니터링 대상 에이전트
- **`7. Macro & Sector Strategist`**: 에퀴티 `$9,504.51`, 서킷 브레이커 버퍼 `2.85 pp`로 하방 위험 경계 구간에 위치해 있습니다.
- **`33. Cross-Asset Risk Appetite Ratio`**: 에퀴티 `$9,673.50`, 서킷 브레이커 버퍼 `4.63 pp`.
- **`12. Congress Style`**: 서킷 브레이커 버퍼 `5.64 pp`.
