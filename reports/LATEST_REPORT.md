# AI Trading Arena 일일 리포트 — Day 15/30 (2026-12-16)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Regime)**: RISK-ON / BULLISH MOMENTUM (SPY 종가 697.17, 전일 대비 +1.26%, 5일 누적 -3.42%, UPTREND, RSI 61.6). QQQ (+2.26%)는 강세를 보였으나 채권(TLT -0.91%)과 금(GLD -1.41%)은 약세를 기록하며 금리 상승 및 위험자산 선호 심리가 교차함.
- **대회 벤치마크 (SPY Buy-and-Hold)**: 당일 수익률 +1.23%, 누적 수익률 -0.88% 기록.
- **에이전트 전체 성과**: 36개 에이전트 중 12개 에이전트가 당일 SPY 대비 우수 성과를 기록했으며, 28개 에이전트가 랜덤 대조군(`ctrl_random`, 누적 -4.53%)을 상회함.
- **주요 이벤트**: 2번 에이전트(`coded_mean_rev`)가 누적 낙폭 `-10.13%`를 기록하며 서킷 브레이커 한계에 도달하여 영구 탈락(`BLOWN_UP`) 처리됨. 당일 활성 에이전트는 35개.
- **최고 성과 에이전트**: 26번 `xs_short_reversal` (누적 +1.66%, 1위 유지).
- **최저 성과 에이전트**: 2번 `coded_mean_rev` (누적 -8.51%, 탈락).

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산 스냅샷 (Macro Assets)
- **SPY (Broad Market)**: 종가 `697.17` (+1.26% 1D, -3.42% 5D), ORB High (`692.23`) 돌파 (`+0.71%`), SMA20 (`693.10`, +0.59%), SMA50 (`745.78`, -6.52%), RSI(14) `61.6`, 52주 고점 대비 `-11.75%`.
- **QQQ (Technology)**: 종가 `640.53` (+2.26% 1D, -2.05% 5D), ORB High (`636.12`) 돌파 (`+0.69%`), SMA20 (`633.82`, +1.06%), RSI(14) `64.9`, 상대강도(`rs_vs_spy`) `+1.21`.
- **TLT (Fixed Income ETF)**: 종가 `81.58` (-0.91% 1D, +0.69% 5D), ORB Low 이탈 (`-0.15%`), SMA20 (`81.85`, -0.33%), RSI(14) `26.2` (과매도 구간 진입).
- **GLD (Commodity ETF)**: 종가 `334.37` (-1.41% 1D, -3.06% 5D), ORB High 돌파 (`+0.04%`), SMA20 (`335.32`, -0.28%), RSI(14) `28.2`.

### 2.2 시장 내부 지표 (Market Internals)
- **Breadth**: SMA50 상단 위치 종목 비율 `20.8%`로 여전히 대형주 전반의 중기 추세 회복은 더딘 상태.
- **변동성 비율 (RV10/RV60)**: `0.81`로 단기 변동성이 중기 변동성 아래에서 안정화 조짐.
- **상대강도 상위 톱5 (RS vs SPY)**: ORCL (`+7.46`), AMD (`+7.45`), MU (`+7.23`), AVGO (`+6.64`), QCOM (`+4.36`).
- **잔차 모멘텀 상위 톱5**: DIS (`2.1542`), PG (`1.8226`), MA (`1.8099`), V (`1.7935`), LLY (`1.6887`).
- **과매수/과매도 (RSI 14 기준)**:
  - 과매수 톱5: TMO (`81.3`), GS (`76.8`), AMD (`74.5`), MU (`74.0`), QCOM (`72.5`).
  - 과매도 톱5: PFE (`19.0`), LMT (`22.5`), GE (`24.5`), DIS (`25.2`), LLY (`27.2`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Total Fills | Win Rate (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,166.30 | 486.82 | +48.19 | +0.48% | +1.66% | +2.54 | -5.84% | 79 | 45.9% | ACTIVE |
| 2 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | +0.00 | +0.00% | +0.35% | +1.23 | -0.50% | 4 | 100.0% | ACTIVE |
| 3 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,023.27 | 6,084.55 | +68.04 | +0.68% | +0.23% | +1.11 | -0.84% | 4 | N/A | ACTIVE |
| 4 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,010.90 | 8,048.64 | -18.04 | -0.18% | +0.11% | +0.99 | -0.26% | 1 | N/A | ACTIVE |
| 5 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,008.95 | 9,329.63 | +12.58 | +0.13% | +0.09% | +0.97 | -0.06% | 3 | 0.0% | ACTIVE |
| 6 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,005.64 | 6,402.53 | -19.09 | -0.19% | +0.06% | +0.94 | -0.83% | 3 | N/A | ACTIVE |
| 7 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | +0.00% | +0.88 | 0.00% | 0 | N/A | ACTIVE |
| 8 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | +0.00% | +0.88 | 0.00% | 0 | N/A | ACTIVE |
| 9 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | +0.00 | +0.00% | -0.31% | +0.57 | -0.76% | 6 | 33.3% | ACTIVE |
| 10 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,940.36 | 9,940.36 | +0.00 | +0.00% | -0.60% | +0.28 | -0.60% | 24 | 0.0% | ACTIVE |
| 11 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,934.79 | 9,934.79 | +16.62 | +0.17% | -0.65% | +0.23 | -1.61% | 48 | 25.0% | ACTIVE |
| 12 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,913.71 | 9,913.71 | +0.00 | +0.00% | -0.86% | +0.02 | -2.33% | 8 | 50.0% | ACTIVE |
| 13 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 9,912.42 | 193.17 | +120.66 | +1.23% | -0.88% | -0.00 | -6.95% | 1 | N/A | ACTIVE |
| 14 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,901.67 | 2,377.51 | +126.88 | +1.30% | -0.98% | -0.10 | -6.08% | 52 | 26.1% | ACTIVE |
| 15 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,898.62 | 6,037.16 | -5.39 | -0.05% | -1.01% | -0.13 | -1.37% | 54 | 46.2% | ACTIVE |
| 16 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,874.12 | 9,874.12 | -12.29 | -0.12% | -1.26% | -0.38 | -2.30% | 76 | 52.6% | ACTIVE |
| 17 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,856.62 | 5,495.32 | -2.11 | -0.02% | -1.43% | -0.55 | -3.30% | 7 | 0.0% | ACTIVE |
| 18 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,844.29 | 4,729.34 | -22.62 | -0.23% | -1.56% | -0.68 | -2.48% | 9 | 0.0% | ACTIVE |
| 19 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | +0.00 | +0.00% | -1.58% | -0.70 | -2.55% | 4 | 0.0% | ACTIVE |
| 20 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 9,791.06 | 2,312.48 | -91.17 | -0.92% | -2.09% | -1.21 | -6.42% | 8 | 50.0% | ACTIVE |
| 21 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,788.02 | 6,840.51 | -21.33 | -0.22% | -2.12% | -1.24 | -2.71% | 6 | 0.0% | ACTIVE |
| 22 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,777.25 | 3,881.99 | +2.85 | +0.03% | -2.23% | -1.35 | -4.19% | 101 | 18.4% | ACTIVE |
| 23 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,775.55 | 9,775.55 | +9.41 | +0.10% | -2.24% | -1.36 | -3.52% | 38 | 31.6% | ACTIVE |
| 24 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,676.66 | 5,814.07 | +12.60 | +0.13% | -3.23% | -2.35 | -9.13% | 8 | 0.0% | ACTIVE |
| 25 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,617.43 | 5,873.43 | -69.50 | -0.72% | -3.83% | -2.95 | -6.05% | 18 | 25.0% | ACTIVE |
| 26 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,609.37 | 7,690.42 | -19.08 | -0.20% | -3.91% | -3.03 | -4.72% | 65 | 28.1% | ACTIVE |
| 27 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,556.53 | 3,827.83 | -35.77 | -0.37% | -4.43% | -3.55 | -6.83% | 36 | 18.8% | ACTIVE |
| 28 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,549.18 | 7,714.76 | +8.63 | +0.09% | -4.51% | -3.63 | -5.17% | 11 | 20.0% | ACTIVE |
| 29 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,546.97 | 0.00 | +115.28 | +1.22% | -4.53% | -3.65 | -7.02% | 109 | 30.8% | ACTIVE |
| 30 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,521.36 | 5,839.68 | -52.53 | -0.55% | -4.79% | -3.91 | -5.67% | 14 | 33.3% | ACTIVE |
| 31 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,503.18 | 0.00 | -15.29 | -0.16% | -4.97% | -4.09 | -7.50% | 25 | 0.0% | ACTIVE |
| 32 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,430.75 | 18.33 | +17.74 | +0.19% | -5.69% | -4.81 | -9.82% | 35 | 6.7% | ACTIVE |
| 33 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,415.54 | 5,836.69 | -61.66 | -0.65% | -5.84% | -4.96 | -6.28% | 58 | 32.1% | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,371.60 | 7,974.75 | -36.16 | -0.38% | -6.28% | -5.40 | -8.46% | 23 | 0.0% | ACTIVE |
| 35 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,275.56 | 5,431.08 | -65.62 | -0.70% | -7.24% | -6.36 | -8.05% | 18 | 0.0% | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | -16.47 | -0.18% | -8.51% | -7.63 | -10.13% | 114 | 31.6% | **BLOWN_UP** |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 횟수 | 평균 마찰 비용 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | -0.13% | -2.11% | -1.43% | 813 | 41.49 |
| **Gemini Flash LLM (4)** | 4 | +0.23% | -2.21% | -1.28% | 79 | 21.83 |
| **공시 스타일 학습 (2)** | 2 | +0.01% | -5.33% | -5.33% | 60 | 47.21 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.86% | -2.88% | -3.23% | 118 | 57.50 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **정권 점수 (Regime Score)**: `1`
- **정권 플래그 (Regime Flags)**: `C1: false, C2: false, C3: false, C4: true`
- **현재 슬롯 / 열성 자산 (Slots / Heat)**: 슬롯 `0개`, 사용 자산 `$0.0` (한도 `$350.0`, 에이전트 자산 대비 `0.0%`, 한도 `3.5%`)
- **성과 지표**: 평균 R `N/A`, 청산 거래 `0건`
- **상위 리더 모니터링 (`leaders_top10`)**: DIS (`2.1542`), PG (`1.8226`), MA (`1.8099`), V (`1.7935`), LLY (`1.6887`), MCD (`1.1245`), LMT (`0.9524`), GE (`0.9175`), PEP (`0.1526`)
- **금일 행동 코드 (`today_action_codes`)**: 모든 30분봉 사이클(13회) 동안 `SKIP_REGIME_OFF` 기록.
- **노출도 분석**: SPY 상승기(`spy_up_avg_exposure_pct`: `0.0%`), 하락기(`spy_down_avg_exposure_pct`: `0.0%`), 총 15거래일 표본 기준 무포지션 유지.
- **분석 코멘트**: 14번 `claude_rmp` 에이전트는 시장의 변동성 및 레짐 필터 조건(`C4` 충족 외 기타 조건 미달)에 따라 금일 전 사이클에서 진입을 보류(`SKIP_REGIME_OFF`)하며 현금 포지션을 유지함. 보수적인 리스크 필터링이 엄격하게 작동 중인 것으로 확인됨.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 및 청산 사례
- **2번 `coded_mean_rev` (서킷 브레이커 발동)**: 
  - 09:53 ET, 누적 손실 한도(-10%) 도달로 인하여 보유 중이던 NVDA (15.32주, 실현손익 `+$11.26`)와 XOM (12.46주, 실현손익 `-$24.50`) 등 보유 포지션을 전량 강제 청산(`BLOWN_UP`). 이후 에이전트 상태는 영구 정지 처리됨.
- **3번 `coded_orb` (Intraday ORB)**:
  - 12:30~15:32 ET 구간 동안 QCOM 매수 후 종가 청산으로 `+$46.11` (+2.32%)의 우수한 일일 트레이딩 성과를 기록하며 당일 하락 압력을 방어함.
- **4번 `coded_sector` (Sector ETF Rotation)**:
  - 총 101회의 누적 체결을 기록하며 XLK, XLRE, XLC, XLY 간의 순환매를 활발히 수행.

### 6.2 리스크 거부 및 주문 거절 (`Today Rejections`)
- **10번 `ctrl_random`**:
  - `2026-12-16T20:00:58Z` 시점에 CRM 매수 주문이 거절됨. 거절 사유: **Max open positions (5) reached** (최대 동시 보유 포지션 5개 한도 도달).

### 6.3 마찰 비용 (Friction) 상위 에이전트 감사
1. **2. Mean Reversion (RSI / Bollinger)**: 누적 마찰 비용 `$169.90` (초기 자금의 `1.70%`, 총 114회 체결) — *탈락 완료*.
2. **10. Random Trader (Luck Control)**: 누적 마찰 비용 `$155.25` (초기 자금의 `1.55%`, 총 109회 체결).
3. **4. Sector ETF Rotation**: 누적 마찰 비용 `$140.94` (초기 자금의 `1.41%`, 총 101회 체결).

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 전체 모니터링 포인트
- **지수 오프닝 및 모멘텀 지속 여부**: SPY(`697.17`)가 전일 1.26% 반등 이후 700선 저항대 부근에서 오프닝 레인지(ORB)를 어떻게 형성하는지 주시.
- **금리 및 안전자산 동향**: 약세를 보인 TLT(RSI `26.2`)와 GLD(RSI `28.2`)의 과매도 기술적 반발 매수세 유입 여부 확인.

### 7.2 리스크 관리 대상 에이전트 주시
- **서킷 브레이커 근접 에이전트 (Buffer < 2.0 pp)**:
  - 25번 `megacap5_hold` (버퍼 `1.56 pp`, 누적 -3.23%)
  - 12번 `style_congress` (버퍼 `1.16 pp`, 누적 -5.69%)
  - 7번 `llm_macro` (버퍼 `1.55 pp`, 누적 -6.28%)
- 상기 에이전트들의 일일 변동성 및 추가 손실 발생 시 규정 준수 여부를 밀착 모니터링함.
