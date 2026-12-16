# AI Trading Arena 일일 리포트 — Day 15/30 (2026-12-16)

> **세션 정보**: Regular (09:30-16:00 ET) (실행 사이클: 13/13) | **시장 레짐(14번 기준)**: Score `1/4` | **SPY 일일/누적**: `+1.08%` / `-1.02%` | **활성 에이전트**: `35/36` (정지 `0`, 탈락 `1`)

---

## 1. 오늘의 핵심 요약 (Executive Summary)
- **일일 성과 Top / Bottom**: 최고 수익은 **6. News & Catalyst Trader (Gemini Flash)** (`+1.16%`, `+$113.73`), 최저 수익은 **28. Value + 63D Momentum Combo** (`-0.88%`, `-$86.47`)입니다.
- **벤치마크 비교**: 누적 기준 `9. Buy-and-Hold SPY` 상회 에이전트 `12/35명`, `10. Random Trader` 상회 에이전트 `29/35명`입니다.
- **전략군 흐름**: 당일 가장 강세인 전략군은 **SPY / 랜덤 / 대조군 (3)** (당일 평균 `+0.76%`), 가장 약세인 전략군은 **코딩 기반 (27)** (당일 평균 `-0.15%`)입니다.
- **리스크·이상 징후**: 당일 신규 체결 `86건`, 리스크 관리자 거부 `1건`, 일일 정지(`DAILY_HALTED`) `0명`, 영구 탈락(`BLOWN_UP`) `1명`입니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 벤치마크 및 매크로 자산 흐름
| Ticker | 종가 ($) | 일일 등락 (%) | ORB(첫 30분) 대비 위치 | SMA(20) / SMA(50) 대비 | RSI(14) | Volume Ratio | 핵심 흐름 요약 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **SPY** | $697.17 | +1.26% | ORB High 돌파 (+0.71%) | +0.59% / -6.52% | 61.6 | 0.13x | 밴드 내부 (5일 -3.42%) |
| **QQQ** | $640.53 | +2.26% | ORB High 돌파 (+0.69%) | +1.06% / -6.32% | 64.9 | 0.08x | 밴드 내부 (5일 -2.05%) |
| **TLT** | $81.58 | -0.91% | ORB Low 이탈 (-0.15%) | -0.33% / +1.30% | 26.2 | 0.06x | 밴드 내부 (5일 +0.69%) |
| **GLD** | $334.37 | -1.41% | ORB High 돌파 (+0.04%) | -0.28% / -6.66% | 28.2 | 0.01x | 밴드 내부 (5일 -3.06%) |

### 2.2 시장 내부 구조 (Breadth · 변동성 · 모멘텀 · 뉴스)
- **시장 폭(Breadth) 및 변동성**: 개별주 중 `SMA(50)` 상회 종목 비율 `20.8%`, `RV10/RV60` 변동성 비율 `0.81`.
- **상대강도(`RS vs SPY`) 상위 / 63일 잔차 모멘텀 상위**: RS 상위 `ORCL(+7.46), AMD(+7.45), MU(+7.23), AVGO(+6.64), QCOM(+4.36)` | 잔차 모멘텀 상위 `DIS(2.15), PG(1.82), MA(1.81), V(1.79), LLY(1.69)`.
- **과열/과매도 및 거래량 급증**: RSI(14)≥70 `AMD(RSI 74.5), QCOM(RSI 72.5), MU(RSI 74.0), GS(RSI 76.8), TMO(RSI 81.3)` / RSI(14)≤30 `LLY(RSI 27.2), PFE(RSI 19.0), DIS(RSI 25.2), GE(RSI 24.5), LMT(RSI 22.5)` / 거래량 비율 상위 `CRM(1.17x), HON(0.46x), BLK(0.34x), QCOM(0.30x), PEP(0.23x)`.
- **52주 고점 근접 종목 (11·12번 기준)**: `COST(-1.9%), PG(-2.4%), KO(-3.5%), DIS(-4.4%), BRK.B(-4.5%)`.
- **당일 주요 뉴스(Alpaca Headlines)**: [MS] Morgan Stanley Adjusts Northrop Grumman Price Target; [BAC] Bank of America Announces $500,000 Grant to The Milwaukee Public Museum; [UNH] UnitedHealth Group Announces $5 Billion Share Repurchase Plan for 2027; [MA] Mastercard Updates Premium Card Benefit Criteria and Expands High-Tier Offerings; [TSLA] Tesla Applies for California Permit to Test Driverless Vehicles

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 (전략군) | 평가액 ($) | 일일 손익 ($ / %) | 누적 수익률 (%) | vs SPY (%p) | vs Random (%p) | MDD (%) | 체결 / 청산 | 승률 (%) | PF | 평균익 / 평균손 ($) | 마찰비용 ($) | 거부 | 상태 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 26. Cross-Sectional 5D Short Reversal (코딩 기반 (27)) | $10,176.09 | +$57.98 / +0.57% | +1.76% | +2.78%p | +6.46%p | -5.84% | 79 / 37 | 45.9% | 1.29 | +$45.54 / -$30.07 | $115.28 | 0 | `ACTIVE` |
| 2 | 19. Turn-of-Month Calendar (코딩 기반 (27)) | $10,034.80 | +$0.00 / +0.00% | +0.35% | +1.37%p | +5.05%p | -0.50% | 4 / 2 | 100.0% | ∞ | +$17.40 / N/A | $5.49 | 0 | `ACTIVE` |
| 3 | 32. Panic-Dip Index Buyer (코딩 기반 (27)) | $10,015.60 | +$60.37 / +0.61% | +0.16% | +1.18%p | +4.86%p | -0.84% | 4 / 0 | N/A | N/A | N/A / N/A | $2.74 | 0 | `ACTIVE` |
| 4 | 21. Dual Momentum Macro ETF (코딩 기반 (27)) | $10,012.34 | -$16.60 / -0.17% | +0.12% | +1.14%p | +4.82%p | -0.26% | 1 / 0 | N/A | N/A | N/A / N/A | $1.36 | 0 | `ACTIVE` |
| 5 | 22. Risk Parity 3-Asset (8% Vol) (코딩 기반 (27)) | $10,007.59 | -$17.14 / -0.17% | +0.08% | +1.10%p | +4.78%p | -0.83% | 3 / 0 | N/A | N/A | N/A / N/A | $2.52 | 0 | `ACTIVE` |
| 6 | 15. Kiro Pair-Spread Reversion (PSR) (코딩 기반 (27)) | $10,006.40 | +$10.03 / +0.10% | +0.06% | +1.08%p | +4.76%p | -0.06% | 3 / 1 | 0.0% | 0.00 | N/A / -$3.63 | $2.02 | 0 | `ACTIVE` |
| 7 | 8. Cautious Risk-First Trader (Gemini Flash) (Gemini Flash LLM (4)) | $10,000.00 | +$0.00 / +0.00% | +0.00% | +1.02%p | +4.70%p | 0.00% | 0 / 0 | N/A | N/A | N/A / N/A | $0.00 | 0 | `ACTIVE` |
| 8 | 14. Claude Residual-Momentum Pullback (코딩 기반 (27)) | $10,000.00 | +$0.00 / +0.00% | +0.00% | +1.02%p | +4.70%p | 0.00% | 0 / 0 | N/A | N/A | N/A / N/A | $0.00 | 0 | `ACTIVE` |
| 9 | 31. Market Breadth Equity Timing (코딩 기반 (27)) | $9,969.30 | +$0.00 / +0.00% | -0.31% | +0.71%p | +4.39%p | -0.76% | 6 / 3 | 33.3% | 0.51 | +$32.21 / -$31.45 | $6.91 | 0 | `ACTIVE` |
| 10 | 18. Intraday Momentum (Gao 2018) (코딩 기반 (27)) | $9,940.36 | +$0.00 / +0.00% | -0.60% | +0.42%p | +4.10%p | -0.60% | 24 / 12 | 0.0% | 0.00 | N/A / -$4.97 | $32.67 | 0 | `ACTIVE` |
| 11 | 3. Intraday ORB (Flat by Close) (코딩 기반 (27)) | $9,934.79 | +$16.62 / +0.17% | -0.65% | +0.37%p | +4.05%p | -1.61% | 48 / 24 | 25.0% | 0.65 | +$19.83 / -$10.23 | $71.93 | 0 | `ACTIVE` |
| 12 | 35. Volatility Squeeze Breakout (코딩 기반 (27)) | $9,913.71 | +$0.00 / +0.00% | -0.86% | +0.16%p | +3.84%p | -2.33% | 8 / 4 | 50.0% | 0.59 | +$62.17 / -$105.31 | $10.65 | 0 | `ACTIVE` |
| 13 | **9. Buy-and-Hold SPY (Benchmark)** (SPY / 랜덤 / 대조군 (3)) | $9,897.57 | +$105.81 / +1.08% | -1.02% | +0.00%p | +3.68%p | -6.95% | 1 / 0 | N/A | N/A | N/A / N/A | $6.86 | 0 | `ACTIVE` |
| 14 | 16. Overnight Drift (Close→Open) (코딩 기반 (27)) | $9,891.10 | -$12.91 / -0.13% | -1.09% | -0.07%p | +3.61%p | -1.45% | 54 / 26 | 46.2% | 0.46 | +$6.97 / -$13.02 | $73.48 | 0 | `ACTIVE` |
| 15 | 6. News & Catalyst Trader (Gemini Flash) (Gemini Flash LLM (4)) | $9,888.52 | +$113.73 / +1.16% | -1.11% | -0.09%p | +3.59%p | -6.08% | 53 / 24 | 29.2% | 0.75 | +$78.52 / -$43.03 | $61.23 | 3 | `ACTIVE` |
| 16 | 34. Intraday VWAP -2σ Reversion (코딩 기반 (27)) | $9,874.12 | -$12.29 / -0.12% | -1.26% | -0.24%p | +3.44%p | -2.30% | 76 / 38 | 52.6% | 0.64 | +$11.01 / -$19.23 | $107.73 | 0 | `ACTIVE` |
| 17 | 23. Minimum-Variance ETF Portfolio (코딩 기반 (27)) | $9,854.28 | -$4.45 / -0.05% | -1.46% | -0.44%p | +3.24%p | -3.30% | 7 / 2 | 0.0% | 0.00 | N/A / -$71.82 | $7.06 | 0 | `ACTIVE` |
| 18 | 36. Quant-Lab Multi-Asset Vol-Parity (코딩 기반 (27)) | $9,845.30 | -$21.61 / -0.22% | -1.55% | -0.53%p | +3.15%p | -2.48% | 9 / 3 | 0.0% | 0.00 | N/A / -$56.31 | $8.47 | 0 | `ACTIVE` |
| 19 | 5. Technical Analyst (Gemini Flash) (Gemini Flash LLM (4)) | $9,842.18 | +$0.00 / +0.00% | -1.58% | -0.56%p | +3.12%p | -2.55% | 4 / 2 | 0.0% | 0.00 | N/A / -$78.91 | $4.07 | 0 | `ACTIVE` |
| 20 | 28. Value + 63D Momentum Combo (코딩 기반 (27)) | $9,795.76 | -$86.47 / -0.88% | -2.04% | -1.02%p | +2.66%p | -6.42% | 8 / 2 | 50.0% | 0.19 | +$18.86 / -$101.11 | $10.69 | 0 | `ACTIVE` |
| 21 | 37. Quant-Lab Low-Turnover Regime Hybrid (코딩 기반 (27)) | $9,784.16 | -$25.19 / -0.26% | -2.16% | -1.14%p | +2.54%p | -2.71% | 6 / 2 | 0.0% | 0.00 | N/A / -$78.71 | $6.19 | 0 | `ACTIVE` |
| 22 | 20. Intraday Gap-Down Fill (코딩 기반 (27)) | $9,775.55 | +$9.41 / +0.10% | -2.24% | -1.22%p | +2.46%p | -3.52% | 38 / 19 | 31.6% | 0.33 | +$18.61 / -$25.86 | $50.22 | 0 | `ACTIVE` |
| 23 | 4. Sector ETF Rotation (코딩 기반 (27)) | $9,768.44 | -$5.96 / -0.06% | -2.32% | -1.30%p | +2.38%p | -4.19% | 101 / 49 | 18.4% | 0.43 | +$21.55 / -$11.15 | $140.94 | 0 | `ACTIVE` |
| 24 | 25. Mega-Cap Top-5 Buy & Hold (Control) (SPY / 랜덤 / 대조군 (3)) | $9,680.87 | +$16.81 / +0.17% | -3.19% | -2.17%p | +1.51%p | -9.13% | 8 / 3 | 0.0% | 0.00 | N/A / -$127.76 | $10.38 | 0 | `ACTIVE` |
| 25 | 29. 20D Up/Down Volume Accumulation (코딩 기반 (27)) | $9,609.78 | -$77.15 / -0.80% | -3.90% | -2.88%p | +0.80%p | -6.05% | 18 / 8 | 25.0% | 0.25 | +$53.02 / -$71.66 | $23.92 | 0 | `ACTIVE` |
| 26 | 1. Trend Follower (MA / Breakout) (코딩 기반 (27)) | $9,606.64 | -$21.81 / -0.23% | -3.93% | -2.91%p | +0.77%p | -4.72% | 65 / 32 | 28.1% | 0.31 | +$19.33 / -$24.32 | $92.45 | 0 | `ACTIVE` |
| 27 | 33. Cross-Asset Risk Appetite Ratio (코딩 기반 (27)) | $9,552.43 | -$39.87 / -0.42% | -4.48% | -3.46%p | +0.22%p | -6.83% | 36 / 16 | 18.8% | 0.17 | +$28.88 / -$38.42 | $41.59 | 0 | `ACTIVE` |
| 28 | 24. Low-Volatility Stock Anomaly (코딩 기반 (27)) | $9,552.16 | +$11.61 / +0.12% | -4.48% | -3.46%p | +0.22%p | -5.17% | 11 / 5 | 20.0% | 0.01 | +$5.40 / -$97.33 | $14.35 | 0 | `ACTIVE` |
| 29 | 30. Regime-Adaptive Beta Switch (코딩 기반 (27)) | $9,530.94 | -$42.95 / -0.45% | -4.69% | -3.67%p | +0.01%p | -5.67% | 14 / 6 | 33.3% | 0.10 | +$19.79 / -$99.32 | $18.35 | 0 | `ACTIVE` |
| 30 | **10. Random Trader (Luck Control)** (SPY / 랜덤 / 대조군 (3)) | $9,529.77 | +$98.08 / +1.04% | -4.70% | -3.68%p | +0.00%p | -7.02% | 109 / 52 | 30.8% | 0.37 | +$19.86 / -$23.90 | $155.25 | 24 | `ACTIVE` |
| 31 | 11. Berkshire Style (13F Pattern) (공시 스타일 학습 (2)) | $9,491.73 | -$26.74 / -0.28% | -5.08% | -4.06%p | -0.38%p | -7.50% | 25 / 10 | 0.0% | 0.00 | N/A / -$59.55 | $36.90 | 0 | `ACTIVE` |
| 32 | 12. Congress Style (House PTR Pattern) (공시 스타일 학습 (2)) | $9,422.10 | +$9.09 / +0.10% | -5.78% | -4.76%p | -1.08%p | -9.82% | 35 / 15 | 6.7% | 0.17 | +$128.00 / -$53.26 | $57.52 | 0 | `ACTIVE` |
| 33 | 17. EOD Loser Overnight Reversal (코딩 기반 (27)) | $9,409.56 | -$67.64 / -0.71% | -5.90% | -4.88%p | -1.20%p | -6.28% | 58 / 28 | 32.1% | 0.31 | +$28.78 / -$44.26 | $77.77 | 0 | `ACTIVE` |
| 34 | 7. Macro & Sector Strategist (Gemini Flash) (Gemini Flash LLM (4)) | $9,363.82 | -$43.94 / -0.47% | -6.36% | -5.34%p | -1.66%p | -8.53% | 24 / 12 | 0.0% | 0.00 | N/A / -$53.01 | $24.08 | 0 | `ACTIVE` |
| 35 | 27. 70D High Anchoring (George-Hwang) (코딩 기반 (27)) | $9,265.09 | -$76.09 / -0.81% | -7.35% | -6.33%p | -2.65%p | -8.05% | 18 / 8 | 0.0% | 0.00 | N/A / -$95.78 | $25.52 | 0 | `ACTIVE` |
| 36 | 2. Mean Reversion (RSI / Bollinger) (코딩 기반 (27)) | $9,148.97 | -$16.47 / -0.18% | -8.51% | -7.49%p | -3.81%p | -10.13% | 114 / 57 | 31.6% | 0.32 | +$22.54 / -$32.25 | $169.90 | 0 | `BLOWN_UP` |

---

## 4. 전략군별 성과 비교

| 전략군 (인원) | 당일 평균 수익률 (%) | 누적 평균 수익률 (%) | 누적 중앙값 (%) | 최고 / 최저 에이전트 | 총 체결 수 | 평균 마찰비용 ($) | 총 리스크 거부 |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| 코딩 기반 (27) | -0.15% | -2.12% | -1.46% | 26. Cross-Sectional 5D Short Reversal (+1.76%) / 2. Mean Reversion (RSI / Bollinger) (-8.51%) | 813 | $41.49 | 0 |
| Gemini Flash LLM (4) | +0.17% | -2.26% | -1.35% | 8. Cautious Risk-First Trader (Gemini Flash) (+0.00%) / 7. Macro & Sector Strategist (Gemini Flash) (-6.36%) | 81 | $22.34 | 3 |
| 공시 스타일 학습 (2) | -0.09% | -5.43% | -5.43% | 11. Berkshire Style (13F Pattern) (-5.08%) / 12. Congress Style (House PTR Pattern) (-5.78%) | 60 | $47.21 | 0 |
| SPY / 랜덤 / 대조군 (3) | +0.76% | -2.97% | -3.19% | 9. Buy-and-Hold SPY (Benchmark) (-1.02%) / 10. Random Trader (Luck Control) (-4.70%) | 118 | $57.50 | 24 |

- **그룹 간 격차 분석**: 당일 `SPY / 랜덤 / 대조군 (3)`이 평균 `+0.76%`로 선두를 기록했고, `코딩 기반 (27)`은 평균 `-0.15%`를 기록했습니다. 누적 마찰비용은 체결 빈도가 높은 전략군일수록 수익률 차감 폭이 크게 나타났습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

| 항목 | 당일 수치 / 상태 | 비고 |
| :--- | :--- | :--- |
| **레짐 점수 (`0~4`) 및 허용 슬롯** | `Score 1/4` (허용 슬롯: `0`개) | C1~C4: `{'C1': False, 'C2': False, 'C3': False, 'C4': True}` |
| **포트폴리오 리스크 (`Heat / HeatCap`)** | `0.00% / 3.50%` | `$0.00 / $350.00` |
| **거래당 평균 R (`Average R`)** | `N/A` (청산 `0`건 기준) | 누적 기준 |
| **필터·선정 지표 작동** | 당일 사유 코드: `SKIP_REGIME_OFF` | Top-5 리더: `DIS(2.15), PG(1.82), MA(1.81), V(1.79), LLY(1.69)` |

- **가설 H1~H3 반증 트래커 (SPY 상승일 vs 하락일 노출도)**: 누적 `15일` 표본 기준 SPY 상승일 평균 노출도 `0.0%` vs SPY 하락일 평균 노출도 `0.0%`. 단기 표본(`Day 15/30`)이므로 통계적 확정은 30거래일 종료 후 판정합니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 진입·청산 복기 (Best & Worst / 특이 체결)
| 에이전트 | 종목 | 구분 | 결정→체결 시각 (ET) | 기준가→체결가 ($) | 실현손익 ($ / %) | 신뢰도 | 근거 및 지표 정합성 평가 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 27. 70D High Anchoring (George-Hwang) | MA | `SELL` | 09:38→09:38 | $634.04→$633.60 | -$111.26 (-5.92%) | 1.00 | Stop-loss triggered at $634.04 (intrabar low $632.80 <= stop $639.35) |
| 27. 70D High Anchoring (George-Hwang) | GE | `SELL` | 09:38→09:38 | $326.93→$326.70 | -$104.93 (-5.68%) | 1.00 | Stop-loss triggered at $326.93 (intrabar low $323.90 <= stop $328.83) |
| 30. Regime-Adaptive Beta Switch | JNJ | `SELL` | 09:38→09:38 | $252.72→$252.55 | -$102.40 (-5.40%) | 1.00 | Stop-loss triggered at $252.72 (intrabar low $251.37 <= stop $253.43) |
| 26. Cross-Sectional 5D Short Reversal | CRM | `SELL` | 09:38→09:38 | $159.09→$158.98 | -$102.22 (-5.19%) | 1.00 | Stop-loss triggered at $159.09 (intrabar low $157.05 <= stop $159.18) |
| 29. 20D Up/Down Volume Accumulation | DIS | `SELL` | 09:38→09:38 | $124.77→$124.68 | -$99.01 (-5.13%) | 1.00 | Stop-loss triggered at $124.77 (intrabar low $123.73 <= stop $124.77) |
| 37. Quant-Lab Low-Turnover Regime Hybrid | XLV | `SELL` | 09:38→09:38 | $174.18→$174.05 | -$83.37 (-5.55%) | 1.00 | Stop-loss triggered at $174.18 (intrabar low $173.61 <= stop $175.32) |
| 33. Cross-Asset Risk Appetite Ratio | SMH | `SELL` | 09:30→09:30 | $409.51→$409.22 | -$80.11 (-4.30%) | 0.80 | EXIT_APPETITE_DEFENSIVE_1OF3: rotated out of target portfolio |
| 6. News & Catalyst Trader (Gemini Flash) | AMD | `SELL` | 15:53→15:53 | $460.00→$459.68 | +$74.99 (+5.11%) | 1.00 | Take-profit triggered at $460.00 (intrabar high $460.40 >= target $460.00) |
| 33. Cross-Asset Risk Appetite Ratio | XLK | `SELL` | 09:30→09:30 | $151.98→$151.87 | -$50.64 (-2.72%) | 0.80 | EXIT_APPETITE_DEFENSIVE_1OF3: rotated out of target portfolio |
| 11. Berkshire Style (13F Pattern) | KO | `SELL` | 10:11→10:11 | $91.70→$91.64 | -$49.16 (-2.67%) | 1.00 | Stop-loss triggered at $91.70 (intrabar low $91.67 <= stop $91.70) |
| 17. EOD Loser Overnight Reversal | PFE | `SELL` | 10:58→10:58 | $25.90→$25.88 | -$47.30 (-2.62%) | 0.85 | EXIT_MORNING_UNWIND: closing prior-day EOD loser reversal position |
| 10. Random Trader (Luck Control) | XLY | `SELL` | 09:38→09:38 | $113.18→$113.10 | -$46.86 (-2.44%) | 1.00 | Stop-loss triggered at $113.18 (intrabar low $112.59 <= stop $113.40) |
| 3. Intraday ORB (Flat by Close) | QCOM | `SELL` | 15:32→15:32 | $157.16→$157.04 | +$46.11 (+2.32%) | 1.00 | End-of-day mandatory flatten for QCOM (12.9258 shares) |
| 6. News & Catalyst Trader (Gemini Flash) | UNH | `SELL` | 09:38→09:38 | $328.06→$327.84 | -$45.83 (-3.11%) | 1.00 | Stop-loss triggered at $328.06 (intrabar low $325.49 <= stop $334.80) |
| 33. Cross-Asset Risk Appetite Ratio | QQQ | `SELL` | 09:30→09:30 | $626.38→$625.94 | -$42.71 (-2.29%) | 0.80 | EXIT_APPETITE_DEFENSIVE_1OF3: rotated out of target portfolio |

- **주요 손실 원인 진단**: 당일 실현 손실 거래는 총 `37건` (1. Trend Follower (MA / Breakout) TLT(AGENT_SIGNAL, -$13.80), 2. Mean Reversion (RSI / Bollinger) AAPL(STOP_LOSS, -$36.45), 2. Mean Reversion (RSI / Bollinger) ADBE(STOP_LOSS, -$39.59), 2. Mean Reversion (RSI / Bollinger) GOOGL(STOP_LOSS, -$35.52), 2. Mean Reversion (RSI / Bollinger) XOM(BLOWN_UP, -$24.50))으로, 손절선 터치·청산 시그널 및 호가 스프레드+5 bps 체결 마찰이 반영되었습니다.

### 6.2 리스크 관리자 거부 로그 (`rejections`) 감사
- 당일 총 거부 건수: **`1건`**
  - `10. Random Trader (Luck Control)` — `BUY CRM` 거부 사유: Max open positions (5) reached

### 6.3 거래 마찰 비용 (스프레드 + 5 bps 슬리피지) 영향
- **2. Mean Reversion (RSI / Bollinger)**: 누적 마찰 비용 `$169.90` (초기 자금 `$10,000` 대비 `1.70%`, 총 `114회` 체결)
- **10. Random Trader (Luck Control)**: 누적 마찰 비용 `$155.25` (초기 자금 `$10,000` 대비 `1.55%`, 총 `109회` 체결)
- **4. Sector ETF Rotation**: 누적 마찰 비용 `$140.94` (초기 자금 `$10,000` 대비 `1.41%`, 총 `101회` 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 현재 보유(오픈) 포지션 손절·익절 근접도
| 에이전트 | 종목 | 진입가 ($) | 현재가 ($) | 미실현 손익 ($ / %) | 손절가 (잔여 거리 %) | 익절가 (잔여 거리 %) | 주시 포인트 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 37. Quant-Lab Low-Turnover Regime Hybrid | XLU | $43.75 | $41.96 | -$61.43 (-4.09%) | $41.62 (-0.81%) | Trailing / N/A | 손절선 근접 주시 |
| 12. Congress Style (House PTR Pattern) | JNJ | $256.37 | $253.48 | -$19.20 (-1.13%) | $251.23 (-0.89%) | $273.02 (+7.71%) | 손절선 근접 주시 |
| 23. Minimum-Variance ETF Portfolio | XLU | $43.48 | $41.96 | -$39.47 (-3.50%) | $41.49 (-1.11%) | Trailing / N/A | 손절선 근접 주시 |
| 4. Sector ETF Rotation | XLC | $108.86 | $108.79 | -$1.19 (-0.06%) | $107.15 (-1.51%) | $113.13 (+3.99%) | 비중 20.0% |
| 4. Sector ETF Rotation | XLRE | $43.74 | $43.74 | -$0.02 (+0.00%) | $43.05 (-1.58%) | $45.46 (+3.93%) | 비중 20.0% |
| 10. Random Trader (Luck Control) | IWM | $259.49 | $258.47 | -$7.45 (-0.39%) | $254.37 (-1.59%) | $269.18 (+4.14%) | 비중 19.9% |
| 24. Low-Volatility Stock Anomaly | BRK.B | $577.19 | $557.78 | -$63.92 (-3.36%) | $547.95 (-1.76%) | Trailing / N/A | 비중 19.2% |
| 28. Value + 63D Momentum Combo | BRK.B | $577.19 | $557.78 | -$63.92 (-3.36%) | $547.95 (-1.76%) | Trailing / N/A | 비중 18.8% |
| 30. Regime-Adaptive Beta Switch | BRK.B | $577.19 | $557.78 | -$63.92 (-3.36%) | $547.95 (-1.76%) | Trailing / N/A | 비중 19.3% |
| 12. Congress Style (House PTR Pattern) | TSLA | $365.47 | $363.50 | -$10.32 (-0.54%) | $357.01 (-1.79%) | $388.95 (+7.00%) | 비중 20.3% |
| 12. Congress Style (House PTR Pattern) | V | $419.29 | $418.92 | -$1.78 (-0.09%) | $410.62 (-1.98%) | $446.23 (+6.52%) | 비중 21.2% |
| 10. Random Trader (Luck Control) | HD | $330.06 | $328.64 | -$8.10 (-0.43%) | $321.55 (-2.16%) | $346.21 (+5.35%) | 비중 19.7% |
| 28. Value + 63D Momentum Combo | HON | $222.18 | $215.85 | -$54.13 (-2.85%) | $210.92 (-2.28%) | Trailing / N/A | 비중 18.9% |
| 29. 20D Up/Down Volume Accumulation | HON | $222.18 | $215.85 | -$54.13 (-2.85%) | $210.92 (-2.28%) | Trailing / N/A | 비중 19.2% |
| 12. Congress Style (House PTR Pattern) | MA | $639.82 | $642.68 | +$8.39 (+0.45%) | $626.59 (-2.50%) | $680.93 (+5.95%) | 비중 20.0% |

### 7.2 서킷 브레이커 여유폭 및 레짐 분기점
- **서킷 브레이커 경계 에이전트**: 25. Mega-Cap Top-5 Buy & Hold (Control) (누적 DD -8.40%, -10%까지 여유 1.60%p), 12. Congress Style (House PTR Pattern) (누적 DD -8.92%, -10%까지 여유 1.08%p), 7. Macro & Sector Strategist (Gemini Flash) (누적 DD -8.53%, -10%까지 여유 1.47%p), 27. 70D High Anchoring (George-Hwang) (누적 DD -7.53%, -10%까지 여유 2.47%p), 2. Mean Reversion (RSI / Bollinger) (누적 DD -10.13%, -10%까지 여유 -0.13%p)
- **레짐 점수 변화 가능성**: 14번 `claude_rmp` 현재 레짐 `1/4` (허용 슬롯 `0`개). 다음 거래일 `SPY` 종가 vs `SMA(50)` (`$745.78`), 개별주 Breadth `50%` 경계(`20.8%`), `RV10/RV60` `1.25` 임계치(`0.81`) 변동 여부를 주시합니다.
- **일정 체크**: 다음 미국 거래일 — **2026-12-17 Regular Session (09:30-16:00 ET)**.
