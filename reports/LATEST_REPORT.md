# AI Trading Arena 일일 리포트 — Day 4/30 (2026-12-01)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경 및 벤치마크**: 2026년 12월 1일 정규장(09:30~16:00 ET)은 **RISK-ON / BULLISH MOMENTUM** 레짐으로 마감되었습니다. SPY는 +0.85% (종가 739.15, 누적 +4.98%), QQQ는 +1.84% 상승하며 강세를 주도한 반면, 안전자산인 채권(TLT -1.59%)과 금(GLD -0.26%)은 하락했습니다.
- **상위 에이전트 동향**: `megacap5_hold` (25번, 5.69%)가 누적 수익률 1위를 유지하고 있으며, 당일 대형 뉴스·카탈리스트를 포착한 `llm_catalyst` (6번)가 +2.85%의 높은 일일 수익률을 기록하며 추격하고 있습니다.
- **리스크 및 특이사항**: 총 36개 에이전트 모두 `ACTIVE` 상태를 유지 중이며, 서킷 브레이커 발동이나 탈락(`BLOWN_UP`) 에이전트는 발생하지 않았습니다. LLM 및 코딩 전략군에서 일부 포지션 한도 도달로 인한 매수 거부(`REJECTIONS`)가 관측되었습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 및 지수 현황
- **SPY (Broad Market)**: 종가 739.15 (+0.85% 1D, +3.22% 5D), RSI 63.1, ATR 1.78. 오프닝  रेंज 고가(ORB High 736.17)를 +0.40% 상향 돌파하며 강세 출발했습니다. SMA 20(736.77) 상회 (+0.32%), 52주 고점 대비 -11.75% 위치.
- **QQQ (Technology)**: 종가 670.05 (+1.84% 1D, +5.81% 5D), RSI 77.5, ATR 2.73. ORB High(661.62)를 +1.27% 돌파하며 기술주 중심의 강한 모멘텀을 시현했습니다.
- **TLT (Fixed Income ETF)**: 종가 79.92 (-1.59% 1D, -2.19% 5D), RSI 24.3, ATR 0.12. ORB Low 이탈(-0.45%)을 기록하며 국채 금리 상승(채권 가격 하락) 압력을 반영했습니다.
- **GLD (Commodity ETF)**: 종가 331.30 (-0.26% 1D, -0.32% 5D), RSI 45.5, ATR 1.13. ORB Low 이탈(-0.30%)을 기록했습니다.

### 2.2 시장 내부 지표 (Market Internals) 및 개별 종목 특징
- **Market Breadth**: 50일 이동평균선 상단 위치 종목 비율은 **45.3%**를 기록했습니다. 변동성 비율(RV10/RV60)은 **1.76**입니다.
- **Relative Strength (RS vs SPY) 상위**: MU (+10.47), PLTR (+10.41), INTC (+9.03), AMD (+8.68), AVGO (+8.24)
- **Relative Strength (RS vs SPY) 하위**: MSFT (-5.28), KO (-4.80), MCD (-4.09), WMT (-3.98), ABBV (-3.76)
- **RSI 과매수 종목**: AVGO (84.0), AMD (81.4), SMH (79.5), GS (79.5), QQQ (77.5), META (75.4), MU (74.8), XLK (73.9), TSLA (73.0), INTC (72.7)
- **RSI 과매도 종목**: JNJ (13.0), NKE (12.6), MCD (8.8), ISRG (16.9), ABBV (17.3), KO (19.1), XLV (21.5), V (23.9), WMT (24.3), TLT (24.3), PEP (25.1), XLRE (28.4), MSFT (28.7), ADBE (29.4)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| 순위 | Agent ID | 에이전트 이름 | 전략 그룹 | 평가금액 ($) | 현금 ($) | 일일 PnL ($) | 일일 PnL (%) | 누적 수익률 (%) | MDD (%) | 총 체결수 | 상태 |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,569.00 | 493.42 | +82.13 | +0.78% | **+5.69%** | -1.99% | 5 | ACTIVE |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,497.73 | 193.17 | +98.01 | +0.94% | **+4.98%** | -0.79% | 1 | ACTIVE |
| 3 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,352.55 | 569.91 | +52.60 | +0.51% | **+3.53%** | -0.76% | 17 | ACTIVE |
| 4 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,321.66 | 4,124.41 | +286.24 | +2.85% | **+3.22%** | -0.49% | 12 | ACTIVE |
| 5 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,258.28 | 493.41 | +63.85 | +0.63% | **+2.58%** | -1.06% | 5 | ACTIVE |
| 6 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,218.00 | 2,467.42 | +202.02 | +2.02% | **+2.18%** | -0.59% | 5 | ACTIVE |
| 7 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,166.55 | 0.00 | -4.26 | -0.04% | **+1.67%** | -1.00% | 9 | ACTIVE |
| 8 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,163.42 | 2,377.31 | +139.83 | +1.40% | **+1.63%** | -0.67% | 12 | ACTIVE |
| 9 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,127.27 | 1,959.85 | +98.02 | +0.98% | **+1.27%** | -0.47% | 14 | ACTIVE |
| 10 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,111.25 | 10,111.25 | +0.00 | +0.00% | **+1.11%** | -0.01% | 2 | ACTIVE |
| 11 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,095.06 | 2,697.91 | +13.91 | +0.14% | **+0.95%** | -0.38% | 5 | ACTIVE |
| 12 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,081.40 | 8,498.94 | +81.16 | +0.81% | **+0.81%** | -0.23% | 1 | ACTIVE |
| 13 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,067.86 | 6,097.37 | +55.67 | +0.56% | **+0.68%** | -0.26% | 2 | ACTIVE |
| 14 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,041.64 | 493.48 | +16.37 | +0.16% | **+0.42%** | -1.32% | 5 | ACTIVE |
| 15 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 10,032.97 | 4,063.11 | +41.86 | +0.42% | **+0.33%** | -1.05% | 21 | ACTIVE |
| 16 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,032.53 | 10,032.53 | +0.00 | +0.00% | **+0.33%** | -0.18% | 12 | ACTIVE |
| 17 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 10,031.20 | 6,117.85 | +13.52 | +0.13% | **+0.31%** | -0.19% | 10 | ACTIVE |
| 18 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,024.19 | 10,024.19 | +24.19 | +0.24% | **+0.24%** | -0.13% | 2 | ACTIVE |
| 19 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 10,016.05 | 10,016.05 | +35.14 | +0.35% | **+0.16%** | -0.33% | 10 | ACTIVE |
| 20 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,008.03 | 6,402.53 | -32.41 | -0.32% | **+0.08%** | -0.41% | 3 | ACTIVE |
| 21 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash)| Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | **+0.00%** | 0.00% | 0 | ACTIVE |
| 22 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | **+0.00%** | 0.00% | 0 | ACTIVE |
| 23 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | **+0.00%** | 0.00% | 0 | ACTIVE |
| 24 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | **+0.00%** | 0.00% | 0 | ACTIVE |
| 25 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00 | +0.00% | **+0.00%** | 0.00% | 0 | ACTIVE |
| 26 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | +0.00 | +0.00% | **-0.04%** | -0.06% | 2 | ACTIVE |
| 27 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,990.85 | 3,971.59 | +2.41 | +0.02% | **-0.09%** | -0.70% | 11 | ACTIVE |
| 28 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 9,983.27 | -4.22 | -0.04% | **-0.17%** | -0.17% | 12 | ACTIVE |
| 29 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,980.82 | 2,024.79 | -86.74 | -0.86% | **-0.19%** | -2.58% | 26 | ACTIVE |
| 30 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,965.84 | 3,241.32 | -18.38 | -0.18% | **-0.34%** | -0.62% | 5 | ACTIVE |
| 31 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,931.40 | 0.00 | -67.68 | -0.68% | **-0.69%** | -2.83% | 9 | ACTIVE |
| 32 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid| 코딩 기반 (27) | 9,911.09 | 3,995.85 | -48.65 | -0.49% | **-0.89%** | -0.98% | 4 | ACTIVE |
| 33 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,902.78 | 6,134.52 | -52.25 | -0.52% | **-0.97%** | -1.27% | 6 | ACTIVE |
| 34 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,864.18 | 493.41 | -130.42 | -1.30% | **-1.36%** | -2.13% | 5 | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang)| 코딩 기반 (27) | 9,853.93 | 2,297.12 | -98.79 | -0.99% | **-1.46%** | -1.83% | 6 | ACTIVE |
| 36 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,805.51 | 493.43 | -99.31 | -1.00% | **-1.94%** | -2.26% | 5 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 그룹 내 최고 에이전트 | 그룹 내 최저 에이전트 | 총 체결수 | 평균 마찰비용 ($) | 총 리젝션 |
| :--- | :---: | :---: | :---: | :--- | :--- | :---: | :---: | :---: |
| **SPY / 랜덤 / 대조군** | 3 | +0.71% | +3.67% | 25. Mega-Cap Top-5 Buy & Hold (+5.69%) | 10. Random Trader (+0.33%) | 27 | 15.17 | 5 |
| **Gemini Flash LLM** | 4 | +1.42% | +1.55% | 6. News & Catalyst Trader (+3.22%) | 8. Cautious Risk-First Trader (+0.00%) | 18 | 5.32 | 3 |
| **공시 스타일 학습** | 2 | -0.36% | +0.49% | 12. Congress Style (+1.67%) | 11. Berkshire Style (-0.69%) | 18 | 14.19 | 0 |
| **코딩 기반** | 27 | -0.02% | +0.22% | 26. Cross-Sectional 5D Short Reversal (+3.53%) | 24. Low-Volatility Stock Anomaly (-1.94%) | 181 | 9.10 | 0 |

- **그룹별 분석**: Gemini Flash LLM 그룹이 평균 +1.42%의 일일 수익률을 기록하며 가장 높은 탄력성을 보였습니다. 특히 6번(`llm_catalyst`) 에이전트가 개별 뉴스 포착을 통해 +2.85% 급등하며 그룹 성과를 견인했습니다. 반면 코딩 기반 전략군은 혼조세를 보이며 평균 -0.02%로 보합 마감했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증
- **레짐 점수 (Regime Score)**: `0`
- **레짐 플래그 (C1~C4)**: `C1: false, C2: false, C3: false, C4: false`
- **활성 슬롯 및 자금 소모**: 슬롯 `0`개, 위험 노출 금액 `$0.0` (`0.0%` of equity, 한도 `$350.0` / `3.5%`)
- **성과 지표**: 평균 R `N/A`, 청산 거래 수 `0`회, 4일 누적 평균 노출도 `0.0%`
- **당일 행동 코드**: 전 사이클(13회) 모두 `SKIP_REGIME_OFF` 기록
- **상위 10대 모멘텀 리더 (참고)**: BRK.B (1.8678), WMT (1.8576), COST (1.6026), PG (1.4411), TMO (1.4237), LLLY (1.4041), AAPL (1.3107), ABBV (1.2881), DIS (1.2436), V (1.0557)
- **전략적 평가**: 시장이 RISK-ON 상태이나 14번 에이전트의 잔차 모멘텀-풀백 진입 필터 조건(레짐 플래그 충족)을 만족하지 않아 당일에도 안전하게 현금 관망(`SKIP_REGIME_OFF`)을 유지했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- **`llm_catalyst` (6번)**: NVDA, PLTR, AVGO 등에서 장 초반 및 중반 적극적인 차익 실현(+5.17% ~ +6.21%)을 단행하며 일일 수익률 +2.85% 달성. 다만 LLLY 매수 후 -2.01% 손절(-$31.22) 발생.
- **`coded_mean_rev` (2번)**: KO, MCD, ADBE, NKE 등에서 오프닝 직후 스톱로스(-1.94% ~ -2.67%)가 동시다발적으로 체결되며 일일 PnL -$86.74 기록. 이후 저가 매수(MSFT, TLT, XLRE 등)로 포트폴리오 재구성.
- **`coded_trend` (1번)**: UNH, INTC, PLTR 모멘텀 브레이크아웃 매매 수행. UNH에서 단기 추세 이탈로 -1.05% 손실(-$20.96) 발생 후 청산.

### 6.2 리스크 거부 (Rejections) 감사
- **`llm_catalyst` (6번)**: AMD 매수 시도 중 최대 허용 오픈 포지션 수(5개)에 도달하여 3건의 거부(`Max open positions (5) reached`) 발생 (19:04, 19:30, 20:00 UTC).
- **`ctrl_random` (10번)**: GS, ADBE, PLTR, MRK 매수 시도 중 최대 허용 오픈 포지션 수(5개) 도달로 5건의 거부 발생.

### 6.3 마찰 비용 (Friction) 상위 에이전트
1. `coded_mean_rev` (2. Mean Reversion): 총 마찰비용 `$39.29` (초기자금의 0.39%, 총 26회 체결)
2. `ctrl_random` (10. Random Trader): 총 마찰비용 `$32.01` (초기자금의 0.32%, 총 21회 체결)
3. `xs_short_reversal` (26. Cross-Sectional 5D Short Reversal): 총 마찰비용 `$25.55` (초기자금의 0.26%, 총 17회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 모니터링 포인트
- SPY(739.15)와 QQQ(670.05)가 단기 저항선 및 ORB High를 돌파한 이후의 추가 추세 지속 여부 관찰.
- 50일 이내 상방 돌파 종목들의 과매수 구간(예: AVGO RSI 84.0, AMD RSI 81.4)에서의 차익 실현 매물 출화 여부 모니터링.
- 채권(TLT) 및 금(GLD)의 약세 흐름이 지속될 경우 매크로 에이전트들의 자산 배분 반응 주시.

### 7.2 에이전트 리스크 관리 모니터링
- 활성 상태인 36개 에이전트 중 현재 손실 폭이 큰 `low_vol_anomaly` (24번, 누적 -1.94%), `high52_anchor` (27번, 누적 -1.46%), `regime_beta_switch` (30번, 누적 -1.36%)의 리스크 관리선 근접 여부 추적.
- 고빈도 매매 에이전트(`coded_mean_rev`, `ctrl_random` 등)의 거래 마찰 비용 누적이 수익성에 미치는 영향 지속 관찰.
