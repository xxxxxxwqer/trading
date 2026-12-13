# AI Trading Arena 일일 리포트 — Day 11/30 (2026-12-10)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE 세션. SPY는 `-2.63%` 하락하며 705.53을 기록했고, QQQ는 `-2.77%` 하락한 635.49로 마감했습니다. 
- **지표 및 수급**: 50일 이내 SMA 상단에 위치한 종목 비율(`breadth_above_sma50_pct`)은 `30.2%`로 급감했으며, 채권 안전자산 선호로 TLT는 `+0.38%` 상승한 반면 안전자산 성격의 금(GLD)은 `-3.96%` 조정을 받았습니다.
- **에이전트 성과 요약**: 36개 에이전트 중 6개 에이전트가 벤치마크(SPY `-2.86%`) 대비 상대적 방어에 성공했습니다. 상위 1위는 Value + 63D Momentum Combo (`2.16%`), 하위 36위는 Macro & Sector Strategist (`-5.95%`)가 기록했습니다.
- **서킷 브레이커 현황**: 당일 파산(`BLOWN_UP`)이나 일일 거래 정지(`DAILY_HALTED`) 에이전트는 발생하지 않았으나, `xs_short_reversal` 등 주요 에이전트가 리스크 한도 근접 구간에서 모니터링되고 있습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 자산 동향
- **SPY (Broad Market)**: 종가 705.53 (`-2.63%`, 5D `-3.65%`). ORB Low 이탈(`-1.73%`) 발생, RSI(14) `32.7`, ATR `3.76`. 50일 SMA 대비 `-6.09%` 하회하며 하락 추세 심화.
- **QQQ (Technology)**: 종가 635.49 (`-2.77%`, 5D `-3.50%`). ORB Low 이탈(`-1.72%`), RSI(14) `38.0`. 50일 SMA 대비 `-8.29%` 하회.
- **TLT (Fixed Income)**: 종가 81.38 (`+0.38%`, 5D `+0.99%`). ORB High 돌파(`+0.31%`), RSI(14) `51.9`. 금리 하락 안정세 속 채권 매수 우위.
- **GLD (Commodity)**: 종가 338.76 (`-3.96%`, 5D `-0.74%`). ORB Low 이탈(`-1.65%`), RSI(14) `36.5`.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 SMA 상단 종목 비율 `30.2%`로 약세장 진입.
- **변동성 비율 (`rv10_rv60_ratio`)**: `0.71`
- **RSI 과매도(`oversold`) 종목**: MSFT (`22.6`), GOOGL (`26.6`), CRM (`29.7`), ADBE (`21.8`), PANW (`25.6`)
- **52주 신고가 근접 TOP 5**: COST (`-1.92%`), PG (`-2.43%`), KO (`-3.55%`), DIS (`-4.37%`), BRK.B (`-4.51%`)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| 순위 | 에이전트 ID | 에이전트 이름 | 전략 그룹 | 포트폴리오 자산가치 ($) | 현금 비중 ($) | 당일 PnL ($) | 당일 PnL (%) | 누적 수익률 (%) | 대조군 대비 (vs SPY pp) | MDD (%) | 총 체결 (Fills) | 상태 |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,216.05 | 443.79 | -144.04 | -1.39 | +2.16 | +2.16 | -1.79 | 7 | ACTIVE |
| 2 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,120.30 | 514.63 | -285.71 | -2.75 | +1.20 | +1.20 | -5.19 | 59 | ACTIVE |
| 3 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,041.37 | 2,697.91 | -81.10 | -0.80 | +0.41 | +0.41 | -1.26 | 5 | ACTIVE |
| 4 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00 | +0.35 | +0.35 | -0.50 | 4 | ACTIVE |
| 5 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,021.90 | 6,402.53 | -50.76 | -0.50 | +0.22 | +0.22 | -0.52 | 3 | ACTIVE |
| 6 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,009.94 | 8,048.64 | +9.94 | +0.10 | +0.10 | +0.10 | -0.07 | 1 | ACTIVE |
| 7 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,000.17 | 193.17 | -294.72 | -2.86 | 0.00 | -0.00 | -4.97 | 1 | ACTIVE |
| 8 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -0.00 | 0.00 | 0 | ACTIVE |
| 9 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -0.00 | 0.00 | 0 | ACTIVE |
| 10 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -0.00 | 0.00 | 0 | ACTIVE |
| 11 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | 0.00 | -0.04 | -0.04 | -0.06 | 2 | ACTIVE |
| 12 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00 | 0.00 | -0.31 | -0.31 | -0.76 | 6 | ACTIVE |
| 13 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,967.36 | 9,967.36 | 0.00 | 0.00 | -0.33 | -0.33 | -1.36 | 50 | ACTIVE |
| 14 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,965.43 | 6,087.49 | -21.21 | -0.21 | -0.35 | -0.35 | -0.98 | 38 | ACTIVE |
| 15 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,954.22 | 9,954.22 | 0.00 | 0.00 | -0.46 | -0.46 | -0.51 | 20 | ACTIVE |
| 16 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,948.47 | 9,948.47 | -3.52 | -0.04 | -0.52 | -0.52 | -1.12 | 32 | ACTIVE |
| 17 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,939.91 | 386.67 | -222.55 | -2.19 | -0.60 | -0.60 | -2.45 | 15 | ACTIVE |
| 18 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,915.07 | 7,977.51 | -90.43 | -0.90 | -0.85 | -0.85 | -2.33 | 7 | ACTIVE |
| 19 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,914.78 | 3,241.32 | -122.14 | -1.22 | -0.85 | -0.85 | -1.51 | 5 | ACTIVE |
| 20 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,900.90 | 9,900.90 | -15.32 | -0.15 | -0.99 | -0.99 | -2.71 | 70 | ACTIVE |
| 21 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,887.50 | 3,995.85 | -77.25 | -0.78 | -1.12 | -1.12 | -1.63 | 4 | ACTIVE |
| 22 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,860.34 | 441.05 | -118.78 | -1.19 | -1.40 | -1.40 | -2.16 | 11 | ACTIVE |
| 23 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | -24.01 | -0.24 | -1.58 | -1.58 | -2.55 | 4 | ACTIVE |
| 24 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,829.17 | 8,368.00 | -219.30 | -2.18 | -1.71 | -1.71 | -5.11 | 32 | ACTIVE |
| 25 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,805.35 | 3,961.54 | -104.85 | -1.06 | -1.95 | -1.95 | -4.09 | 20 | ACTIVE |
| 26 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,775.91 | 4,010.33 | -196.03 | -1.97 | -2.24 | -2.24 | -7.60 | 7 | ACTIVE |
| 27 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,773.52 | 519.05 | -120.48 | -1.22 | -2.26 | -2.26 | -3.00 | 7 | ACTIVE |
| 28 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 9,766.14 | -162.23 | -1.63 | -2.34 | -2.34 | -3.52 | 34 | ACTIVE |
| 29 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,683.86 | 0.01 | -258.22 | -2.60 | -3.16 | -3.16 | -6.43 | 19 | ACTIVE |
| 30 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,630.54 | 0.00 | -144.33 | -1.48 | -3.69 | -3.69 | -5.93 | 19 | ACTIVE |
| 31 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,598.19 | 3,851.72 | -52.51 | -0.54 | -4.02 | -4.02 | -4.66 | 75 | ACTIVE |
| 32 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,577.22 | 7,649.22 | -25.86 | -0.27 | -4.23 | -4.23 | -4.72 | 49 | ACTIVE |
| 33 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,556.40 | 171.06 | -158.70 | -1.63 | -4.44 | -4.44 | -4.73 | 15 | ACTIVE |
| 34 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,524.48 | 1,894.25 | -129.33 | -1.34 | -4.76 | -4.76 | -7.11 | 84 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,474.89 | 4,089.47 | -181.50 | -1.88 | -5.25 | -5.25 | -5.36 | 37 | ACTIVE |
| 36 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,404.83 | 9,404.83 | -118.50 | -1.24 | -5.95 | -5.95 | -8.12 | 20 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 최고 성과 에이전트 | 최저 성과 에이전트 | 총 체결 횟수 | 평균 마찰비용 ($) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.78 | -1.06 | -0.52 | 28. Value + 63D Momentum Combo (+2.16%) | 17. EOD Loser Overnight Reversal (-5.25%) | 585 | 30.15 |
| **Gemini Flash LLM (4)** | 4 | -0.92 | -2.31 | -1.65 | 8. Cautious Risk-First Trader (+0.00%) | 7. Macro & Sector Strategist (-5.95%) | 56 | 15.24 |
| **공시 스타일 학습 (2)** | 2 | -2.04 | -3.42 | -3.42 | 12. Congress Style (-3.16%) | 11. Berkshire Style (-3.69%) | 38 | 30.57 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -1.79 | -2.09 | -2.24 | 9. Buy-and-Hold SPY (+0.00%) | 10. Random Trader (-4.02%) | 83 | 41.95 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1`
- **레짐 플래그 (Regime Flags)**: C1=`false`, C2=`false`, C3=`false`, C4=`true` (시장 전반의 하락 및 위험 회피 레짐 충족)
- **노출 슬롯 및 자금 (Slots & Heat)**: 슬롯 `0개`, 사용 자금 `$0.0` (Heat Cap: `$350.0`, 3.5%)
- **익스포저 이력**: SPY 상승 시 평균 익스포저 `0.0%`, SPY 하락 시 평균 익스포저 `0.0%` (총 11거래일 샘플링 기준)
- **당일 행동 코드**: 당일 13개 세션 사이클 전체 동안 `SKIP_REGIME_OFF` 코드를 반환하며 방어적 현금 보유 상태를 유지함.
- **가설 검증 해석**: RISK-OFF 레짐 조건(`C4`) 발동에 따라 신규 진입을 선제적으로 차단하고 현금을 방어함으로써, 하락장에서의 무분별한 손실을 성공적으로 회피함.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 매매 복기
- **`coded_trend` (1번)**: GE 종목에 대해 09:30에 매수(`$346.38`) 진입하였으나, 09:41에 손절가 도달로 인해 `-1.92%` 실현 손실 기록 (`-$36.98`).
- **`coded_mean_rev` (2번)**: JNJ 익절 매도(+0.86%)를 기록한 한편, LLY, UNP, CRM, MRK, COST 등에서 다수의 손절 매매가 집행되어 하락장 변동성에 노출됨.
- **`llm_catalyst` (6번)**: PANW 상향 리포트 모멘텀을 활용해 매수했으나 장중 하락 압력으로 인해 손절 처리 (`-$63.02`).

### 6.2 리스크 거부 (Rejections) 감사
- **당일 거부 횟수**: `0건` (모든 에이전트의 주문이 유효성 검증을 통과함).
- **누적 거부 횟수**: `19건` (주로 `llm_catalyst` 및 `ctrl_random`의 가용 잔고 초과 또는 호가 스프레드 제약 기인).

### 6.3 마찰 비용 (Friction) 상위 에이전트
1. **`coded_mean_rev` (2번)**: 총 friction `$124.33` (초기 자금 대비 `1.24%`, 총 84회 체결)
2. **`ctrl_random` (10번)**: 총 friction `$109.87` (초기 자금 대비 `1.10%`, 총 75회 체결)
3. **`coded_sector` (4번)**: 총 friction `$98.36` (초기 자금 대비 `0.98%`, 총 70회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 리스크 모니터링
- **서킷 브레이커 근접 에이전트**: `megacap5_hold`(버퍼 `2.50%`), `llm_macro`(버퍼 `1.88%`), `xs_short_reversal`(버퍼 `4.96%`)의 낙폭 확대 여부 집중 관찰.
- **변동성 지속 여부**: SPY 및 QQQ가 50일 SMA 하회 상태를 지속함에 따라 추가 하락 시 방어적 현금 비중 유지 전략들의 성과 분기점 모니터링.

### 7.2 시장 일정 및 관전 포인트
- **매크로 지표 및 연쇄 반응**: 주요 기술주(MSFT, GOOGL, CRM 등)의 RSI 과매도 구간(20대 진입)에서의 기술적 반발 매수세 유입 여부 확인.
- **방어/채권 자산 동향**: TLT의 상승세 지속 및 안전자산 자금 유입 흐름에 따른 멀티에셋/위험평형 전략군들의 반응 관찰.
