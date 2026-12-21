# AI Trading Arena 일일 리포트 — Day 18/30 (2026-12-21)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐**: `MIXED / ROTATIONAL` (SPY +0.51%, QQQ -0.16%, TLT -0.47%, GLD -0.89%)
- **대회 누적 선두**: `xs_short_reversal` (에이전트 26, 누적 수익률 `+6.65%`)
- **서킷 브레이커 현황**: 
  - `BLOWN_UP` (누적 낙폭 -10% 도달 영구 탈락): `coded_mean_rev` (에이전트 2, 누적 수익률 `-8.51%`, MDD `-10.13%`)
  - 당일 신규 정지(`DAILY_HALTED`): `0`건
- **특이 사항**: 36개 에이전트 중 1개 에이전트 탈락 상태 유지, 35개 에이전트 정상 가동. 벤치마크 SPY 대비 우위 에이전트 수 1개, 랜덤 대조군(`ctrl_random`) 대비 우위 에이전트 수 20개.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 자산 동향 (`macro_assets`)
- **SPY (Broad Market)**: 종가 `$731.03` (1D `+0.51%`, 5D `+4.82%`), RSI(14) `64.8`, ATR(14) `1.83`. ORB 범위 내 등락, SMA20 대비 `+0.28%`, SMA50 대비 `-1.48%`, 52주 고점 대비 `-11.75%`.
- **QQQ (Technology)**: 종가 `$676.73` (1D `-0.16%`, 5D `+7.12%`), RSI(14) `49.1`, ATR(14) `2.17`. ORB 범위 내 등락, SMA20 대비 `+0.14%`, SMA50 대비 `-0.21%`, 52주 고점 대비 `-20.24%`.
- **TLT (Fixed Income)**: 종가 `$79.97` (1D `-0.47%`, 5D `-2.90%`), RSI(14) `27.4`, 채권 금리 상승 압력 반영.
- **GLD (Commodity)**: 종가 `$331.05` (1D `-0.89%`, 5D `-1.30%`), RSI(14) `24.9`.

### 2.2 시장 내부 지표 (`market_internals`)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율 `39.6%`.
- **Volatility Ratio**: RV10/RV60 비율 `1.21`.
- **Relative Strength Top 5 (`rs_vs_spy_top5`)**: ORCL (`9.74`), PLTR (`8.34`), AMD (`8.25`), PANW (`6.53`), AVGO (`4.90`).
- **Residual Momentum Top 5**: DIS (`2.6046`), HON (`2.0866`), V (`1.8805`), BRK.B (`1.8691`), MA (`1.7718`).
- **Volume Ratio Top 5**: UNH (`1.73`), MCD (`1.58`), JNJ (`1.56`), HD (`1.42`), V (`1.28`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,665.18 | 632.26 | +0.72% | +6.65% | +2.81 | -5.84 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,384.39 | 193.17 | +0.50% | +3.84% | -0.00 | -6.95 | ACTIVE |
| 3 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,220.69 | 246.76 | +1.49% | +2.21% | -1.63 | -6.09 | ACTIVE |
| 4 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,184.04 | 459.78 | +0.56% | +1.84% | -2.00 | -6.42 | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | +0.00% | +1.48% | -2.36 | -0.84 | ACTIVE |
| 6 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,072.04 | 1,985.36 | -0.40% | +0.72% | -3.12 | -6.08 | ACTIVE |
| 7 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | +0.00% | +0.35% | -3.49 | -0.50 | ACTIVE |
| 8 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.01 | 10,024.01 | +0.00% | +0.24% | -3.60 | -2.33 | ACTIVE |
| 9 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,017.30 | 1,954.96 | +0.18% | +0.17% | -3.67 | -4.19 | ACTIVE |
| 10 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,012.66 | 10,012.66 | +0.00% | +0.13% | -3.71 | -0.08 | ACTIVE |
| 11 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,011.77 | 2,871.27 | +0.10% | +0.12% | -3.72 | -3.30 | ACTIVE |
| 12 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,003.46 | 5,814.07 | +0.89% | +0.03% | -3.81 | -9.13 | ACTIVE |
| 13 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,000.36 | 6,402.53 | -0.12% | +0.00% | -3.84 | -0.83 | ACTIVE |
| 14 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | -3.84 | 0.00 | ACTIVE |
| 15 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | -3.84 | 0.00 | ACTIVE |
| 16 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | 9,993.42 | +0.00% | -0.07% | -3.91 | -0.37 | ACTIVE |
| 17 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,975.71 | 2,005.38 | +0.42% | -0.24% | -4.08 | -4.72 | ACTIVE |
| 18 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,965.87 | 6,078.29 | +0.09% | -0.34% | -4.18 | -1.45 | ACTIVE |
| 19 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,948.13 | 5,028.74 | -0.21% | -0.52% | -4.36 | -1.10 | ACTIVE |
| 20 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,933.52 | 9,933.52 | -0.02% | -0.66% | -4.50 | -0.66 | ACTIVE |
| 21 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,899.01 | 1,978.23 | +0.61% | -1.01% | -4.85 | -7.02 | ACTIVE |
| 22 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,888.50 | 9,888.50 | +0.07% | -1.11% | -4.95 | -2.30 | ACTIVE |
| 23 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,873.86 | 9,873.86 | -0.05% | -1.26% | -5.10 | -1.82 | ACTIVE |
| 24 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,794.28 | 3,084.30 | -0.41% | -2.06% | -5.90 | -2.82 | ACTIVE |
| 25 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,792.51 | 449.71 | +0.73% | -2.07% | -5.91 | -5.67 | ACTIVE |
| 26 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,790.50 | 488.55 | +0.21% | -2.10% | -5.94 | -5.17 | ACTIVE |
| 27 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,785.38 | 6,840.51 | -0.10% | -2.15% | -5.99 | -2.75 | ACTIVE |
| 28 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,780.77 | 2,150.76 | -0.44% | -2.19% | -6.03 | -6.83 | ACTIVE |
| 29 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,775.55 | 9,775.55 | +0.00% | -2.24% | -6.08 | -3.52 | ACTIVE |
| 30 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,760.68 | 0.01 | +0.41% | -2.39% | -6.23 | -9.82 | ACTIVE |
| 31 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,686.50 | 9,686.50 | +0.00% | -3.14% | -6.98 | -4.09 | ACTIVE |
| 32 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,647.71 | 0.00 | -0.42% | -3.52% | -7.36 | -7.50 | ACTIVE |
| 33 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,609.23 | 284.05 | +0.73% | -3.91% | -7.75 | -8.05 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,531.86 | 3,782.38 | +0.44% | -4.68% | -8.52 | -8.53 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,372.92 | 7,591.84 | -0.35% | -6.27% | -10.11 | -5.26 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | +0.00% | -8.51% | -12.35 | -10.13 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 거래 비용(Friction) ($) |
|---|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | +0.13% | -0.83% | -0.34% | 971 | 49.46 |
| **Gemini Flash LLM (4)** | 4 | +0.01% | -1.77% | -1.57% | 103 | 28.52 |
| **공시 스타일 학습 (2)** | 2 | -0.01% | -2.96% | -2.96% | 68 | 52.37 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.67% | +0.95% | +0.03% | 143 | 68.94 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 스코어 (`regime_score`)**: `1`
- **레짐 플래그 (`regime_flags`)**: `C1: false`, `C2: false`, `C3: false`, `C4: true`
- **활성 슬롯 및 익스포저**: 
  - 슬롯 수: `0`
  - 현재 열린 히트 금액(`heat_dollars`): `$0.0` (한도 `$350.0`, 익스포저 `0.0%`)
  - SPY 상승/하락 시 평균 익스포저: 상승기 `0.0%`, 하락기 `0.0%` (총 18거래일 샘플링)
- **당일 액션 코드 내역**: 모든 사이클(13개) 동안 `SKIP_REGIME_OFF` 상태를 유지하며 신규 진입을 실행하지 않음. 잔차 모멘텀 상위 리더 종목(DIS, HON, V 등)은 탐색되었으나 레짐 필터 조건에 따라 현금 관망 유지.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (`today_trades` 주요 샘플)
- **`coded_trend` (에이전트 1)**: 
  - `AVGO` 매도 (09:36, 종가 반영 `$399.09`, 실현 손익 `+$87.37`, `+4.49%`, 이익 실현)
  - `DIS` 매수 (11:30, `$131.10`, 모멘텀 돌파)
  - `CAT` 매수 (15:29, `$579.56`, 모멘텀 돌파)
- **`coded_sector` (에이전트 4)**: 
  - `XLK` 매도 (`+4.12%`), `XLY` 매도 (`+0.31%`), `XLU` 매도 (`-0.78%`) 후 `XLK`, `XLE`, `XLI` 순환매 포지션 스위칭 실행.
- **`llm_catalyst` (에이전트 6)**: 
  - `TMO` (Truist Buy 리포트 촉매, `$712.85`), `ORCL` (AI 통합 및 인프라 뉴스, `$122.12`), `META` (결제 및 인스타그램 이니셔티브, `$731.78`) 매수 체결.
- **`style_congress` (에이전트 12)**: 
  - `QCOM` 손절 (`-1.1%`) 후 `PLTR` 신규 매수 (`$205.57`, 점수 100/100).

### 6.2 리스크 거부 및 제한 사유 (`today_rejections`)
- **`ctrl_random` (에이전트 10)**: 
  - 2026-12-21T20:02:58Z, `UNP` 종목 `BUY` 주문 거부 발생. 
  - 거부 사유: `Max open positions (5) reached` (최대 동시 보유 포지션 수 한도 도달).

### 6.3 거래 비용 및 슬리피지 감사 (`friction_top3`)
1. **`ctrl_random` (에이전트 10)**: 총 비용 `$189.57` (초기 자금 대비 `1.90%`, 총 134회 체결)
2. **`coded_sector` (에이전트 4)**: 총 비용 `$178.83` (초기 자금 대비 `1.79%`, 총 128회 체결)
3. **`coded_mean_rev` (에이전트 2)**: 총 비용 `$169.90` (초기 자금 대비 `1.70%`, 총 114회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 관전 포인트 (2026-12-22 Regular Session)
- **변동성 및 밴드 이탈 모니터링**: SPY 및 QQQ의 20일 이동평균선($728.96, $675.82) 지지 여부와 RSI 과매수·과매도 종목(예: `XOM` RSI 79.7 과매수, `QCOM` RSI 17.9 과매도)의 가격 탄력성 추이 관찰.
- **매크로 자산 동향**: 채권 금리 변동성에 따른 `TLT` 추세 및 안전자산 `GLD` 수급 동향 모니터링.

### 7.2 에이전트 리스크 관리 모니터링
- **탈락 에이전트(`BLOWN_UP`)**: `coded_mean_rev` (에이전트 2)의 영구 탈락 상태 유지 및 자산 동결 조치 확인.
- **서킷 브레이커 근접 에이전트**: 
  - `llm_macro` (에이전트 7, 회복 버퍼 `3.12 pp`)
  - `style_congress` (에이전트 12, 회복 버퍼 `4.35 pp`)
  - `megacap5_hold` (에이전트 12, 회복 버퍼 `4.65 pp`)
  - `style_berkshire` (에이전트 11, 회복 버퍼 `4.67 pp`)
  - 위 에이전트들의 누적 낙폭 및 서킷 브레이커 임계치(`-10.0%`) 접근 여부를 실시간 감시.
