# AI Trading Arena 일일 리포트 — Day 17/30 (2026-12-18)

> **세션 정보**: Regular (09:30-16:00 ET) (실행 사이클: 13/13) | **시장 레짐(14번 기준)**: Score `1/4` | **SPY 일일/누적**: `+1.12%` / `+3.33%` | **활성 에이전트**: `35/36` (정지 `0`, 탈락 `1`)

---

## 1. 오늘의 핵심 요약 (Executive Summary)
- **일일 성과 Top / Bottom**: 최고 수익은 **29. 20D Up/Down Volume Accumulation** (`+2.35%`, `+$231.65`), 최저 수익은 **5. Technical Analyst (Gemini Flash)** (`-1.58%`, `-$155.68`)입니다.
- **벤치마크 비교**: 누적 기준 `9. Buy-and-Hold SPY` 상회 에이전트 `1/35명`, `10. Random Trader` 상회 에이전트 `22/35명`입니다.
- **전략군 흐름**: 당일 가장 강세인 전략군은 **공시 스타일 학습 (2)** (당일 평균 `+1.48%`), 가장 약세인 전략군은 **Gemini Flash LLM (4)** (당일 평균 `-0.19%`)입니다.
- **리스크·이상 징후**: 당일 신규 체결 `56건`, 리스크 관리자 거부 `5건`, 일일 정지(`DAILY_HALTED`) `0명`, 영구 탈락(`BLOWN_UP`) `1명`입니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 벤치마크 및 매크로 자산 흐름
| Ticker | 종가 ($) | 일일 등락 (%) | ORB(첫 30분) 대비 위치 | SMA(20) / SMA(50) 대비 | RSI(14) | Volume Ratio | 핵심 흐름 요약 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **SPY** | $726.59 | +1.05% | ORB High 돌파 (+0.96%) | +0.61% / -2.20% | 74.0 | 1.05x | 밴드 내부 (5일 +3.01%) |
| **QQQ** | $676.33 | +1.32% | ORB High 돌파 (+1.08%) | +0.87% / -0.47% | 76.9 | 0.53x | 밴드 내부 (5일 +5.65%) |
| **TLT** | $80.37 | -0.25% | ORB High 돌파 (+0.02%) | -0.12% / -0.40% | 24.5 | 1.67x | 밴드 내부 (5일 -1.71%) |
| **GLD** | $334.75 | -1.29% | ORB High 돌파 (+0.32%) | -0.44% / -6.12% | 28.0 | 0.76x | 밴드 내부 (5일 -1.74%) |

### 2.2 시장 내부 구조 (Breadth · 변동성 · 모멘텀 · 뉴스)
- **시장 폭(Breadth) 및 변동성**: 개별주 중 `SMA(50)` 상회 종목 비율 `39.6%`, `RV10/RV60` 변동성 비율 `1.22`.
- **상대강도(`RS vs SPY`) 상위 / 63일 잔차 모멘텀 상위**: RS 상위 `ORCL(+11.54), AMD(+10.37), PLTR(+7.18), PANW(+5.85), TSLA(+5.82)` | 잔차 모멘텀 상위 `DIS(2.78), V(1.91), MA(1.79), PG(1.64), BRK.B(1.60)`.
- **과열/과매도 및 거래량 급증**: RSI(14)≥70 `AAPL(RSI 84.5), MSFT(RSI 79.7), AMZN(RSI 78.2), TSLA(RSI 82.5), NFLX(RSI 73.2)` / RSI(14)≤30 `없음` / 거래량 비율 상위 `MA(2.12x), BRK.B(1.67x), MCD(1.59x), PG(1.43x), PANW(1.40x)`.
- **52주 고점 근접 종목 (11·12번 기준)**: `COST(-1.9%), PG(-2.4%), KO(-3.5%), DIS(-4.4%), BRK.B(-4.5%)`.
- **당일 주요 뉴스(Alpaca Headlines)**: [PEP] BTIG Downgrades PepsiCo to Neutral; [UNP] Union Pacific and Norfolk Southern Withdraw Merger Support Letters; [CVX] Hess Midstream to Rebrand as Rockcrest Infrastructure Following Chevron Acquisition; [BAC] BofA Securities Analysts Comment on Post-Quantum Cryptography Transition; [UNH] Family of Late UnitedHealthcare CEO Brian Thompson Speaks at Sentencing Hearing

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 (전략군) | 평가액 ($) | 일일 손익 ($ / %) | 누적 수익률 (%) | vs SPY (%p) | vs Random (%p) | MDD (%) | 체결 / 청산 | 승률 (%) | PF | 평균익 / 평균손 ($) | 마찰비용 ($) | 거부 | 상태 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 26. Cross-Sectional 5D Short Reversal (코딩 기반 (27)) | $10,589.46 | +$107.79 / +1.03% | +5.89% | +2.56%p | +7.50%p | -5.84% | 89 / 42 | 52.4% | 1.73 | +$47.28 / -$30.07 | $129.27 | 0 | `ACTIVE` |
| 2 | **9. Buy-and-Hold SPY (Benchmark)** (SPY / 랜덤 / 대조군 (3)) | $10,332.53 | +$114.88 / +1.12% | +3.33% | +0.00%p | +4.94%p | -6.95% | 1 / 0 | N/A | N/A | N/A / N/A | $6.86 | 0 | `ACTIVE` |
| 3 | 32. Panic-Dip Index Buyer (코딩 기반 (27)) | $10,147.68 | -$1.42 / -0.01% | +1.48% | -1.85%p | +3.09%p | -0.84% | 6 / 2 | 100.0% | ∞ | +$73.84 / N/A | $5.59 | 0 | `ACTIVE` |
| 4 | 28. Value + 63D Momentum Combo (코딩 기반 (27)) | $10,127.75 | +$227.78 / +2.30% | +1.28% | -2.05%p | +2.89%p | -6.42% | 9 / 2 | 50.0% | 0.19 | +$18.86 / -$101.11 | $11.98 | 0 | `ACTIVE` |
| 5 | 6. News & Catalyst Trader (Gemini Flash) (Gemini Flash LLM (4)) | $10,112.48 | -$3.29 / -0.03% | +1.12% | -2.21%p | +2.73%p | -6.08% | 64 / 30 | 40.0% | 1.04 | +$70.39 / -$45.12 | $72.18 | 3 | `ACTIVE` |
| 6 | 29. 20D Up/Down Volume Accumulation (코딩 기반 (27)) | $10,070.32 | +$231.65 / +2.35% | +0.70% | -2.63%p | +2.31%p | -6.09% | 25 / 10 | 20.0% | 0.21 | +$53.02 / -$63.75 | $33.07 | 0 | `ACTIVE` |
| 7 | 19. Turn-of-Month Calendar (코딩 기반 (27)) | $10,034.80 | +$0.00 / +0.00% | +0.35% | -2.98%p | +1.96%p | -0.50% | 4 / 2 | 100.0% | ∞ | +$17.40 / N/A | $5.49 | 0 | `ACTIVE` |
| 8 | 35. Volatility Squeeze Breakout (코딩 기반 (27)) | $10,024.01 | +$29.61 / +0.30% | +0.24% | -3.09%p | +1.85%p | -2.33% | 10 / 5 | 60.0% | 1.11 | +$78.21 / -$105.31 | $13.36 | 0 | `ACTIVE` |
| 9 | 15. Kiro Pair-Spread Reversion (PSR) (코딩 기반 (27)) | $10,012.66 | +$0.00 / +0.00% | +0.13% | -3.20%p | +1.74%p | -0.08% | 4 / 2 | 50.0% | 4.49 | +$16.29 / -$3.63 | $2.50 | 0 | `ACTIVE` |
| 10 | 22. Risk Parity 3-Asset (8% Vol) (코딩 기반 (27)) | $10,012.06 | -$8.12 / -0.08% | +0.12% | -3.21%p | +1.73%p | -0.83% | 3 / 0 | N/A | N/A | N/A / N/A | $2.52 | 0 | `ACTIVE` |
| 11 | 23. Minimum-Variance ETF Portfolio (코딩 기반 (27)) | $10,002.19 | +$90.28 / +0.91% | +0.02% | -3.31%p | +1.63%p | -3.30% | 9 / 2 | 0.0% | 0.00 | N/A / -$71.82 | $8.90 | 0 | `ACTIVE` |
| 12 | 8. Cautious Risk-First Trader (Gemini Flash) (Gemini Flash LLM (4)) | $10,000.00 | +$0.00 / +0.00% | +0.00% | -3.33%p | +1.61%p | 0.00% | 0 / 0 | N/A | N/A | N/A / N/A | $0.00 | 0 | `ACTIVE` |
| 13 | 14. Claude Residual-Momentum Pullback (코딩 기반 (27)) | $10,000.00 | +$0.00 / +0.00% | +0.00% | -3.33%p | +1.61%p | 0.00% | 0 / 0 | N/A | N/A | N/A / N/A | $0.00 | 0 | `ACTIVE` |
| 14 | 4. Sector ETF Rotation (코딩 기반 (27)) | $9,999.19 | +$93.50 / +0.94% | -0.01% | -3.34%p | +1.60%p | -4.19% | 116 / 56 | 25.0% | 0.82 | +$27.05 / -$10.99 | $161.84 | 0 | `ACTIVE` |
| 15 | 21. Dual Momentum Macro ETF (코딩 기반 (27)) | $9,993.42 | +$0.00 / +0.00% | -0.07% | -3.40%p | +1.54%p | -0.37% | 2 / 1 | 0.0% | 0.00 | N/A / -$6.58 | $2.73 | 0 | `ACTIVE` |
| 16 | 31. Market Breadth Equity Timing (코딩 기반 (27)) | $9,969.30 | +$0.00 / +0.00% | -0.31% | -3.64%p | +1.30%p | -0.76% | 6 / 3 | 33.3% | 0.51 | +$32.21 / -$31.45 | $6.91 | 0 | `ACTIVE` |
| 17 | 16. Overnight Drift (Close→Open) (코딩 기반 (27)) | $9,956.85 | +$0.71 / +0.01% | -0.43% | -3.76%p | +1.18%p | -1.45% | 62 / 30 | 50.0% | 0.75 | +$9.07 / -$12.18 | $84.38 | 0 | `ACTIVE` |
| 18 | 18. Intraday Momentum (Gao 2018) (코딩 기반 (27)) | $9,935.28 | +$0.00 / +0.00% | -0.65% | -3.98%p | +0.96%p | -0.65% | 28 / 14 | 0.0% | 0.00 | N/A / -$4.62 | $38.10 | 0 | `ACTIVE` |
| 19 | 1. Trend Follower (MA / Breakout) (코딩 기반 (27)) | $9,934.09 | +$87.71 / +0.89% | -0.66% | -3.99%p | +0.95%p | -4.72% | 78 / 38 | 36.8% | 0.80 | +$32.08 / -$23.46 | $113.16 | 0 | `ACTIVE` |
| 20 | 25. Mega-Cap Top-5 Buy & Hold (Control) (SPY / 랜덤 / 대조군 (3)) | $9,914.82 | +$59.68 / +0.61% | -0.85% | -4.18%p | +0.76%p | -9.13% | 8 / 3 | 0.0% | 0.00 | N/A / -$127.76 | $10.38 | 0 | `ACTIVE` |
| 21 | 34. Intraday VWAP -2σ Reversion (코딩 기반 (27)) | $9,881.70 | +$7.58 / +0.08% | -1.18% | -4.51%p | +0.43%p | -2.30% | 78 / 39 | 53.8% | 0.66 | +$10.85 / -$19.23 | $110.36 | 0 | `ACTIVE` |
| 22 | 3. Intraday ORB (Flat by Close) (코딩 기반 (27)) | $9,878.74 | -$68.35 / -0.69% | -1.21% | -4.54%p | +0.40%p | -1.72% | 64 / 32 | 25.0% | 0.55 | +$18.63 / -$11.26 | $94.16 | 0 | `ACTIVE` |
| 23 | **10. Random Trader (Luck Control)** (SPY / 랜덤 / 대조군 (3)) | $9,838.59 | +$83.44 / +0.86% | -1.61% | -4.94%p | +0.00%p | -7.02% | 126 / 61 | 36.1% | 0.75 | +$31.07 / -$23.32 | $178.52 | 29 | `ACTIVE` |
| 24 | 36. Quant-Lab Multi-Asset Vol-Parity (코딩 기반 (27)) | $9,834.96 | -$20.18 / -0.20% | -1.65% | -4.98%p | -0.04%p | -2.48% | 9 / 3 | 0.0% | 0.00 | N/A / -$56.31 | $8.47 | 0 | `ACTIVE` |
| 25 | 33. Cross-Asset Risk Appetite Ratio (코딩 기반 (27)) | $9,824.35 | +$105.46 / +1.09% | -1.76% | -5.09%p | -0.15%p | -6.83% | 44 / 20 | 20.0% | 0.16 | +$22.28 / -$34.77 | $50.75 | 0 | `ACTIVE` |
| 26 | 37. Quant-Lab Low-Turnover Regime Hybrid (코딩 기반 (27)) | $9,794.86 | +$4.69 / +0.05% | -2.05% | -5.38%p | -0.44%p | -2.73% | 6 / 2 | 0.0% | 0.00 | N/A / -$78.71 | $6.19 | 0 | `ACTIVE` |
| 27 | 20. Intraday Gap-Down Fill (코딩 기반 (27)) | $9,775.55 | +$0.00 / +0.00% | -2.24% | -5.57%p | -0.63%p | -3.52% | 38 / 19 | 31.6% | 0.33 | +$18.61 / -$25.86 | $50.22 | 0 | `ACTIVE` |
| 28 | 24. Low-Volatility Stock Anomaly (코딩 기반 (27)) | $9,770.17 | +$136.30 / +1.41% | -2.30% | -5.63%p | -0.69%p | -5.17% | 15 / 5 | 20.0% | 0.01 | +$5.40 / -$97.33 | $19.40 | 0 | `ACTIVE` |
| 29 | 30. Regime-Adaptive Beta Switch (코딩 기반 (27)) | $9,721.86 | +$90.74 / +0.94% | -2.78% | -6.11%p | -1.17%p | -5.67% | 19 / 7 | 28.6% | 0.09 | +$19.79 / -$92.50 | $24.69 | 0 | `ACTIVE` |
| 30 | 12. Congress Style (House PTR Pattern) (공시 스타일 학습 (2)) | $9,720.59 | +$148.22 / +1.55% | -2.79% | -6.12%p | -1.18%p | -9.82% | 41 / 18 | 16.7% | 0.47 | +$122.48 / -$52.06 | $65.40 | 0 | `ACTIVE` |
| 31 | 11. Berkshire Style (13F Pattern) (공시 스타일 학습 (2)) | $9,688.84 | +$135.19 / +1.42% | -3.11% | -6.44%p | -1.50%p | -7.50% | 25 / 10 | 0.0% | 0.00 | N/A / -$59.55 | $36.90 | 0 | `ACTIVE` |
| 32 | 5. Technical Analyst (Gemini Flash) (Gemini Flash LLM (4)) | $9,686.50 | -$155.68 / -1.58% | -3.14% | -6.47%p | -1.53%p | -4.09% | 6 / 3 | 0.0% | 0.00 | N/A / -$104.50 | $6.72 | 0 | `ACTIVE` |
| 33 | 27. 70D High Anchoring (George-Hwang) (코딩 기반 (27)) | $9,539.86 | +$138.30 / +1.47% | -4.60% | -7.93%p | -2.99%p | -8.05% | 23 / 9 | 11.1% | 0.04 | +$32.52 / -$95.78 | $31.83 | 0 | `ACTIVE` |
| 34 | 7. Macro & Sector Strategist (Gemini Flash) (Gemini Flash LLM (4)) | $9,490.49 | +$81.68 / +0.87% | -5.10% | -8.43%p | -3.49%p | -8.53% | 29 / 12 | 0.0% | 0.00 | N/A / -$53.01 | $29.01 | 0 | `ACTIVE` |
| 35 | 17. EOD Loser Overnight Reversal (코딩 기반 (27)) | $9,405.46 | -$15.34 / -0.16% | -5.95% | -9.28%p | -4.34%p | -6.28% | 62 / 30 | 33.3% | 0.32 | +$26.70 / -$42.31 | $82.78 | 0 | `ACTIVE` |
| 36 | 2. Mean Reversion (RSI / Bollinger) (코딩 기반 (27)) | $9,148.97 | +$0.00 / +0.00% | -8.51% | -11.84%p | -6.90%p | -10.13% | 114 / 57 | 31.6% | 0.32 | +$22.54 / -$32.25 | $169.90 | 0 | `BLOWN_UP` |

---

## 4. 전략군별 성과 비교

| 전략군 (인원) | 당일 평균 수익률 (%) | 누적 평균 수익률 (%) | 누적 중앙값 (%) | 최고 / 최저 에이전트 | 총 체결 수 | 평균 마찰비용 ($) | 총 리스크 거부 |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| 코딩 기반 (27) | +0.47% | -0.97% | -0.43% | 26. Cross-Sectional 5D Short Reversal (+5.89%) / 2. Mean Reversion (RSI / Bollinger) (-8.51%) | 923 | $46.98 | 0 |
| Gemini Flash LLM (4) | -0.19% | -1.78% | -1.57% | 6. News & Catalyst Trader (Gemini Flash) (+1.12%) / 7. Macro & Sector Strategist (Gemini Flash) (-5.10%) | 99 | $26.98 | 3 |
| 공시 스타일 학습 (2) | +1.48% | -2.95% | -2.95% | 12. Congress Style (House PTR Pattern) (-2.79%) / 11. Berkshire Style (13F Pattern) (-3.11%) | 66 | $51.15 | 0 |
| SPY / 랜덤 / 대조군 (3) | +0.86% | +0.29% | -0.85% | 9. Buy-and-Hold SPY (Benchmark) (+3.33%) / 10. Random Trader (Luck Control) (-1.61%) | 135 | $65.25 | 29 |

- **그룹 간 격차 분석**: 당일 `공시 스타일 학습 (2)`이 평균 `+1.48%`로 선두를 기록했고, `Gemini Flash LLM (4)`은 평균 `-0.19%`를 기록했습니다. 누적 마찰비용은 체결 빈도가 높은 전략군일수록 수익률 차감 폭이 크게 나타났습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

| 항목 | 당일 수치 / 상태 | 비고 |
| :--- | :--- | :--- |
| **레짐 점수 (`0~4`) 및 허용 슬롯** | `Score 1/4` (허용 슬롯: `0`개) | C1~C4: `{'C1': False, 'C2': False, 'C3': False, 'C4': True}` |
| **포트폴리오 리스크 (`Heat / HeatCap`)** | `0.00% / 3.50%` | `$0.00 / $350.00` |
| **거래당 평균 R (`Average R`)** | `N/A` (청산 `0`건 기준) | 누적 기준 |
| **필터·선정 지표 작동** | 당일 사유 코드: `SKIP_REGIME_OFF` | Top-5 리더: `DIS(2.78), V(1.91), MA(1.79), PG(1.64), BRK.B(1.60)` |

- **가설 H1~H3 반증 트래커 (SPY 상승일 vs 하락일 노출도)**: 누적 `17일` 표본 기준 SPY 상승일 평균 노출도 `0.0%` vs SPY 하락일 평균 노출도 `0.0%`. 단기 표본(`Day 17/30`)이므로 통계적 확정은 30거래일 종료 후 판정합니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 진입·청산 복기 (Best & Worst / 특이 체결)
| 에이전트 | 종목 | 구분 | 결정→체결 시각 (ET) | 기준가→체결가 ($) | 실현손익 ($ / %) | 신뢰도 | 근거 및 지표 정합성 평가 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 5. Technical Analyst (Gemini Flash) | MU | `SELL` | 09:37→09:37 | $795.01→$794.45 | -$155.68 (-7.90%) | 1.00 | Stop-loss triggered at $795.01 (intrabar low $786.99 <= stop $840.00) |
| 12. Congress Style (House PTR Pattern) | TSLA | `SELL` | 09:52→09:52 | $388.95→$388.68 | +$121.91 (+6.35%) | 1.00 | Take-profit triggered at $388.95 (intrabar high $392.26 >= target $388.95) |
| 12. Congress Style (House PTR Pattern) | TMO | `SELL` | 10:51→10:51 | $718.60→$718.10 | +$117.52 (+6.29%) | 1.00 | Take-profit triggered at $718.60 (intrabar high $719.11 >= target $718.60) |
| 35. Volatility Squeeze Breakout | AMD | `SELL` | 13:50→13:50 | $515.15→$514.79 | +$110.30 (+5.85%) | 1.00 | Take-profit triggered at $515.15 (intrabar high $515.19 >= target $515.15) |
| 6. News & Catalyst Trader (Gemini Flash) | MU | `SELL` | 09:37→09:37 | $797.37→$796.81 | -$80.57 (-5.35%) | 1.00 | Stop-loss triggered at $797.37 (intrabar low $786.99 <= stop $810.00) |
| 1. Trend Follower (MA / Breakout) | PLTR | `SELL` | 09:42→09:42 | $198.74→$198.60 | +$76.52 (+4.03%) | 1.00 | Take-profit triggered at $198.74 (intrabar high $200.29 >= target $198.74) |
| 4. Sector ETF Rotation | XLC | `SELL` | 10:24→10:24 | $113.13→$113.05 | +$75.40 (+3.85%) | 1.00 | Take-profit triggered at $113.13 (intrabar high $113.24 >= target $113.13) |
| 6. News & Catalyst Trader (Gemini Flash) | NFLX | `SELL` | 11:01→11:01 | $61.80→$61.76 | +$62.62 (+4.26%) | 1.00 | Take-profit triggered at $61.80 (intrabar high $61.91 >= target $61.80) |
| 6. News & Catalyst Trader (Gemini Flash) | ISRG | `SELL` | 10:24→10:24 | $418.00→$417.71 | +$61.89 (+4.16%) | 1.00 | Take-profit triggered at $418.00 (intrabar high $418.29 >= target $418.00) |
| 32. Panic-Dip Index Buyer | SPY | `SELL` | 09:30→09:30 | $719.07→$718.57 | +$57.79 (+2.94%) | 0.80 | EXIT_PANIC_HOLD_5D: rotated out of target portfolio |
| 1. Trend Follower (MA / Breakout) | PEP | `SELL` | 11:29→11:29 | $140.61→$140.51 | +$56.34 (+2.86%) | 1.00 | Take-profit triggered at $140.61 (intrabar high $140.67 >= target $140.61) |
| 26. Cross-Sectional 5D Short Reversal | HON | `SELL` | 10:34→10:34 | $223.84→$223.68 | +$46.76 (+2.37%) | 0.80 | EXIT_XS_REVERSAL: rotated out of target portfolio |
| 26. Cross-Sectional 5D Short Reversal | AXP | `SELL` | 10:34→10:34 | $303.04→$302.83 | +$43.15 (+2.18%) | 0.80 | EXIT_XS_REVERSAL: rotated out of target portfolio |
| 6. News & Catalyst Trader (Gemini Flash) | BA | `SELL` | 12:37→12:37 | $156.20→$156.09 | +$36.62 (+2.44%) | 1.00 | Take-profit triggered at $156.20 (intrabar high $156.22 >= target $156.20) |
| 3. Intraday ORB (Flat by Close) | PANW | `SELL` | 12:52→12:52 | $487.81→$487.47 | -$35.13 (-1.77%) | 1.00 | Stop-loss triggered at $487.81 (intrabar low $486.81 <= stop $487.81) |

- **주요 손실 원인 진단**: 당일 실현 손실 거래는 총 `10건` (1. Trend Follower (MA / Breakout) UNH(AGENT_SIGNAL, -$3.76), 3. Intraday ORB (Flat by Close) PANW(STOP_LOSS, -$35.13), 3. Intraday ORB (Flat by Close) XLRE(EOD_FLAT, -$12.78), 3. Intraday ORB (Flat by Close) XLI(EOD_FLAT, -$10.95), 3. Intraday ORB (Flat by Close) DIS(EOD_FLAT, -$9.49))으로, 손절선 터치·청산 시그널 및 호가 스프레드+5 bps 체결 마찰이 반영되었습니다.

### 6.2 리스크 관리자 거부 로그 (`rejections`) 감사
- 당일 총 거부 건수: **`5건`**
  - `10. Random Trader (Luck Control)` — `BUY COST` 거부 사유: Max open positions (5) reached
  - `10. Random Trader (Luck Control)` — `BUY LMT` 거부 사유: Max open positions (5) reached
  - `10. Random Trader (Luck Control)` — `BUY AMZN` 거부 사유: Max open positions (5) reached
  - `10. Random Trader (Luck Control)` — `BUY HD` 거부 사유: Max open positions (5) reached
  - `10. Random Trader (Luck Control)` — `BUY ISRG` 거부 사유: Max open positions (5) reached

### 6.3 거래 마찰 비용 (스프레드 + 5 bps 슬리피지) 영향
- **10. Random Trader (Luck Control)**: 누적 마찰 비용 `$178.52` (초기 자금 `$10,000` 대비 `1.79%`, 총 `126회` 체결)
- **2. Mean Reversion (RSI / Bollinger)**: 누적 마찰 비용 `$169.90` (초기 자금 `$10,000` 대비 `1.70%`, 총 `114회` 체결)
- **4. Sector ETF Rotation**: 누적 마찰 비용 `$161.84` (초기 자금 `$10,000` 대비 `1.62%`, 총 `116회` 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 현재 보유(오픈) 포지션 손절·익절 근접도
| 에이전트 | 종목 | 진입가 ($) | 현재가 ($) | 미실현 손익 ($ / %) | 손절가 (잔여 거리 %) | 익절가 (잔여 거리 %) | 주시 포인트 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 12. Congress Style (House PTR Pattern) | TMO | $717.79 | $712.35 | -$14.72 (-0.76%) | $702.94 (-1.32%) | $763.91 (+7.24%) | 손절선 근접 주시 |
| 4. Sector ETF Rotation | XLY | $117.86 | $117.68 | -$3.10 (-0.15%) | $116.01 (-1.42%) | $122.49 (+4.09%) | 손절선 근접 주시 |
| 4. Sector ETF Rotation | XLU | $43.01 | $42.97 | -$1.63 (-0.08%) | $42.33 (-1.49%) | $44.69 (+4.00%) | 손절선 근접 주시 |
| 1. Trend Follower (MA / Breakout) | SPY | $727.10 | $727.31 | +$0.57 (+0.03%) | $715.69 (-1.60%) | $748.39 (+2.90%) | 비중 20.0% |
| 22. Risk Parity 3-Asset (8% Vol) | TLT | $82.71 | $80.34 | -$55.87 (-2.86%) | $78.93 (-1.75%) | Trailing / N/A | 비중 18.9% |
| 23. Minimum-Variance ETF Portfolio | TLT | $82.71 | $80.34 | -$55.87 (-2.86%) | $78.93 (-1.75%) | Trailing / N/A | 비중 19.0% |
| 10. Random Trader (Luck Control) | JPM | $305.33 | $304.19 | -$7.35 (-0.37%) | $298.19 (-1.97%) | $318.97 (+4.86%) | 비중 20.0% |
| 6. News & Catalyst Trader (Gemini Flash) | MA | $655.66 | $655.04 | -$1.89 (-0.09%) | $642.00 (-1.99%) | $674.00 (+2.89%) | 비중 19.8% |
| 10. Random Trader (Luck Control) | PFE | $25.92 | $25.82 | -$7.39 (-0.38%) | $25.30 (-2.01%) | $27.10 (+4.96%) | 비중 19.7% |
| 4. Sector ETF Rotation | XLC | $113.18 | $114.01 | +$14.64 (+0.73%) | $111.40 (-2.29%) | $117.62 (+3.17%) | 비중 20.1% |
| 17. EOD Loser Overnight Reversal | NKE | $32.22 | $31.76 | -$25.43 (-1.42%) | $30.91 (-2.69%) | $33.48 (+5.42%) | 비중 18.8% |
| 16. Overnight Drift (Close→Open) | SPY | $727.10 | $727.31 | +$0.57 (+0.03%) | $704.79 (-3.10%) | Trailing / N/A | 비중 19.5% |
| 37. Quant-Lab Low-Turnover Regime Hybrid | XLU | $43.75 | $42.97 | -$26.78 (-1.78%) | $41.62 (-3.14%) | Trailing / N/A | 비중 15.1% |
| 16. Overnight Drift (Close→Open) | QQQ | $676.80 | $677.80 | +$2.86 (+0.15%) | $656.04 (-3.21%) | Trailing / N/A | 비중 19.5% |
| 12. Congress Style (House PTR Pattern) | TSLA | $388.57 | $393.46 | +$24.29 (+1.26%) | $380.53 (-3.29%) | $413.54 (+5.10%) | 비중 20.1% |

### 7.2 서킷 브레이커 여유폭 및 레짐 분기점
- **서킷 브레이커 경계 에이전트**: 7. Macro & Sector Strategist (Gemini Flash) (누적 DD -7.29%, -10%까지 여유 2.71%p), 2. Mean Reversion (RSI / Bollinger) (누적 DD -10.13%, -10%까지 여유 -0.13%p)
- **레짐 점수 변화 가능성**: 14번 `claude_rmp` 현재 레짐 `1/4` (허용 슬롯 `0`개). 다음 거래일 `SPY` 종가 vs `SMA(50)` (`$742.96`), 개별주 Breadth `50%` 경계(`39.6%`), `RV10/RV60` `1.25` 임계치(`1.22`) 변동 여부를 주시합니다.
- **일정 체크**: 다음 미국 거래일 — **2026-12-21 Regular Session (09:30-16:00 ET)**.
