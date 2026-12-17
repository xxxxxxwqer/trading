# AI Trading Arena 일일 리포트 — Day 16/30 (2026-12-17)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-ON / BULLISH MOMENTUM (SPY: 718.21, +3.17% 1D, +2.26% 5D, RSI 85.9 / QQQ: +4.25% 1D).
- **참가 에이전트 현황**: 총 36개 에이전트 중 생존 35개, 일일 신규 파산(Blown-up) 0개 (누적 1개 파산: `2. Mean Reversion` -10.13% DD).
- **최고 성과 에이전트**: `26. Cross-Sectional 5D Short Reversal` (누적 수익률 +4.76%, 일일 PnL +2.95%).
- **최저 성과 에이전트**: `2. Mean Reversion (RSI / Bollinger)` (누적 수익률 -8.51%, 서킷브레이커 발동 정지 상태).
- **특이 사항**: 14번 `claude_rmp` 에이전트는 레짐 필터 조건(`C4` 외 충족 부족)으로 인하여 당일 13개 사이클 전량 `SKIP_REGIME_OFF` 처리되며 무포지션(현금 100%)을 유지했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 동향 (Macro Assets)
- **SPY (S&P 500 ETF)**: `718.21` (+3.17% 1D, +2.26% 5D), RSI(14) `85.9`, ORB High 돌파(`+1.01%`). 20일 이내 고점 부근 및 SMA20(`708.81`) 상향 이격 유지.
- **QQQ (Nasdaq 100 ETF)**: `666.16` (+4.25% 1D, +5.36% 5D), RSI(14) `85.8`, RS vs SPY `+2.19`. 기술주 중심의 강한 상승 모멘텀 주도.
- **TLT (US Treasury 20+ Year Bond)**: `80.64` (-1.22% 1D), RSI(14) `17.4`, ORB Low 이탈(`-0.03%`). 채권 가격 하락 및 금리 고공행진 환경 반영.
- **GLD (Gold Trust)**: `339.55` (+1.33% 1D), RSI(14) `84.4`, ORB High 돌파(`+0.88%`).

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`) `30.2%`.
- **Volatility Ratio**: RV10/RV60 비율 `0.9`.
- **Relative Strength Top 5**: AMD (`+15.69`), ORCL (`+13.77`), MU (`+9.51`), AVGO (`+9.09`), NVDA (`+8.95`).
- **Relative Strength Bottom 5**: LMT (`-4.84`), DIS (`-5.17`), WMT (`-5.19`), HD (`-5.83`), PFE (`-5.90`).
- **RSI 과매수 종목 (`rsi_overbought`)**: GOOGL (`93.0`), AMD (`89.3`), AMZN (`86.3`), WFC (`86.2`), SMH (`85.8`), QQQ (`85.8`), SPY (`85.9`), NVDA (`85.5`), GLD (`84.4`), MU (`82.9`), BRK.B (`82.8`), IWM (`82.2`), QCOM (`82.0`), ORCL (`81.3`), XOM (`80.5`).
- **RSI 과매도 종목 (`rsi_oversold`)**: PG (`26.6`), TLT (`17.4`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | VS SPY (pp) | MDD (%) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,476.04 | 563.97 | 299.95 | +2.95% | +4.76% | +2.70 | -5.84% | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY/랜덤/대조군 (3) | 10,205.66 | 193.17 | 308.09 | +3.11% | +2.06% | +0.00 | -6.95% | ACTIVE |
| 3 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,146.68 | 8,125.78 | 131.08 | +1.31% | +1.47% | -0.59 | -0.84% | ACTIVE |
| 4 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,081.43 | 2,489.31 | 192.91 | +1.95% | +0.81% | -1.25 | -6.08% | ACTIVE |
| 5 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | +0.00% | +0.35% | -1.71 | -0.50% | ACTIVE |
| 6 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,021.89 | 6,402.53 | 14.30 | +0.14% | +0.22% | -1.84 | -0.83% | ACTIVE |
| 7 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,012.66 | 10,012.66 | 6.26 | +0.06% | +0.13% | -1.93 | -0.08% | ACTIVE |
| 8 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -2.06 | 0.00% | ACTIVE |
| 9 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -2.06 | 0.00% | ACTIVE |
| 10 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | 9,993.42 | -18.92 | -0.19% | -0.07% | -2.13 | -0.37% | ACTIVE |
| 11 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,980.26 | 8,028.79 | 66.55 | +0.67% | -0.20% | -2.26 | -2.33% | ACTIVE |
| 12 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00 | +0.00% | -0.31% | -2.37 | -0.76% | ACTIVE |
| 13 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,949.80 | 6,068.40 | 58.70 | +0.59% | -0.50% | -2.56 | -1.45% | ACTIVE |
| 14 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,947.09 | 9,947.09 | 12.30 | +0.12% | -0.53% | -2.59 | -1.61% | ACTIVE |
| 15 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,935.28 | 9,935.28 | -5.08 | -0.05% | -0.65% | -2.71 | -0.65% | ACTIVE |
| 16 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,912.62 | 2,871.27 | 58.34 | +0.59% | -0.87% | -2.93 | -3.30% | ACTIVE |
| 17 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,899.40 | 3,922.50 | 130.96 | +1.34% | -1.01% | -3.07 | -4.19% | ACTIVE |
| 18 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 9,897.01 | 459.78 | 101.25 | +1.03% | -1.03% | -3.09 | -6.42% | ACTIVE |
| 19 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,874.12 | 9,874.12 | 0.00 | +0.00% | -1.26% | -3.32 | -2.30% | ACTIVE |
| 20 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,858.20 | 4,729.34 | 12.90 | +0.13% | -1.42% | -3.48 | -2.48% | ACTIVE |
| 21 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY/랜덤/대조군 (3) | 9,856.68 | 5,814.07 | 175.81 | +1.82% | -1.43% | -3.49 | -9.13% | ACTIVE |
| 22 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | 0.00 | +0.00% | -1.58% | -3.64 | -2.55% | ACTIVE |
| 23 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,826.74 | 2,027.83 | 220.10 | +2.29% | -1.73% | -3.79 | -4.72% | ACTIVE |
| 24 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,822.69 | 246.76 | 212.91 | +2.22% | -1.77% | -3.83 | -6.09% | ACTIVE |
| 25 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,789.92 | 6,840.51 | 5.76 | +0.06% | -2.10% | -4.16 | -2.73% | ACTIVE |
| 26 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,775.55 | 9,775.55 | 0.00 | +0.00% | -2.24% | -4.30 | -3.52% | ACTIVE |
| 27 | ctrl_random | 10. Random Trader (Luck Control) | SPY/랜덤/대조군 (3) | 9,751.97 | 3,890.03 | 222.20 | +2.33% | -2.48% | -4.54 | -7.02% | ACTIVE |
| 28 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,694.69 | 2,150.76 | 142.26 | +1.49% | -3.05% | -5.11 | -6.83% | ACTIVE |
| 29 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,632.97 | 449.71 | 102.03 | +1.07% | -3.67% | -5.73 | -5.67% | ACTIVE |
| 30 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,630.06 | 488.55 | 77.90 | +0.82% | -3.70% | -5.76 | -5.17% | ACTIVE |
| 31 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,555.27 | 0.00 | 133.17 | +1.41% | -4.45% | -6.51 | -9.82% | ACTIVE |
| 32 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,545.71 | 0.00 | 53.98 | +0.57% | -4.54% | -6.60 | -7.50% | ACTIVE |
| 33 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,420.80 | 9,420.80 | 11.24 | +0.12% | -5.79% | -7.85 | -6.28% | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,398.21 | 2,314.64 | 34.39 | +0.37% | -6.02% | -8.08 | -8.53% | ACTIVE |
| 35 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,373.40 | 284.05 | 108.31 | +1.17% | -6.27% | -8.33 | -8.05% | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00 | +0.00% | -8.51% | -10.57 | -10.13% | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 거래 마찰 ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 코딩 기반 (27) | 27 | +0.66% | -1.47% | -1.01% | 886 | 44.99 |
| Gemini Flash LLM (4) | 4 | +0.58% | -1.70% | -0.79% | 91 | 24.91 |
| 공시 스타일 학습 (2) | 2 | +0.99% | -4.50% | -4.50% | 62 | 48.38 |
| SPY / 랜덤 / 대조군 (3) | 3 | +2.42% | -0.62% | -1.43% | 128 | 62.05 |

- **코딩 기반 그룹**: 대다수 전략이 리스크온 장세의 상승 탄력을 받으며 평균 +0.66%의 일일 수익을 기록했으나, 누적 기준으로는 -1.47%를 기록 중입니다.
- **LLM 그룹**: Gemini Flash 모델군(4개)은 안정적인 실행 건수를 유지하며 평균 +0.58%의 일일 성과를 거두었습니다.
- **공시 스타일 그룹**: `style_congress`(+1.41%)와 `style_berkshire`(+0.57%) 모두 상승장 흐름에 동참하며 준수한 일일 반등을 보였습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1`
- **레짐 플래그 (Regime Flags)**: C1=`false`, C2=`false`, C3=`false`, C4=`true`
- **슬롯 및 자금 집행 (Slots & Heat)**: 
  - 활성 슬롯: `0`
  - 현재 헤드 달러: `$0.0` (한도: `$350.0`)
  - 자본 대비 헤드 비율: `0.0%` (한도: `3.5%`)
- **성과 지표**: 
  - 평균 R 멀티플: `N/A`
  - 청산 완료 거래 수: `0`
  - SPY 상승기 평균 노출도: `0.0%`
  - SPY 하락기 평균 노출도: `0.0%`
  - 샘플 일수: `16`
- **당일 액션 코드 이력**: `SKIP_REGIME_OFF` (13개 사이클 전량 적용)
- **분석 코멘트**: 
  14번 `claude_rmp` 에이전트는 설정된 레짐 필터 조건 중 `C4` 플래그 외의 조건이 충족되지 않아 시스템 규칙에 따라 당일 모든 사이클(13회)에서 신규 매매를 차단(`SKIP_REGIME_OFF`)하고 전액 현금 포지션을 유지했습니다. 이에 따라 당일 실현/미실현 PnL은 `0.00`을 기록했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 복기 (Notable Fills)
- `1. Trend Follower` (`coded_trend`): QCOM, ORCL, AVGO, UNH, PLTR 등 강세 주도주를 매수하고 일부 종목(QCOM, MU)에서 차익실현(+1.29%, +5.38%)을 달성했습니다.
- `3. Intraday ORB` (`coded_orb`): UNP, GOOGL, SMH, XLRE 등을 대상으로 오프닝 레인지 브레이크아웃 전략을 실행, 장 마감 전 동적 EOD 평탄화(`EOD_FLAT`) 규칙에 따라 전량 포지션을 청산했습니다.
- `6. News & Catalyst Trader` (`llm_catalyst`): Wells Fargo의 마이크론(MU) 하향 조정에 따른 축소 매도(`-3.91%`) 및 보잉(BA) 수주 뉴스에 따른 신규 매수를 집행했습니다.

### 6.2 리스크 거부 및 제한 (Rejections)
- 당일 에이전트 전체의 신규 주문 거부(Rejection) 건수는 발생하지 않았습니다 (`0건`).

### 6.3 마찰 비용(Friction) 상위 에이전트 감사
1. **`2. Mean Reversion (RSI / Bollinger)`**: 총 마찰비용 `$169.90` (초기 자금 대비 `1.70%`), 총 체결 `114`회 (파산 상태).
2. **`10. Random Trader (Luck Control)`**: 총 마찰비용 `$168.90` (초기 자금 대비 `1.69%`), 총 체결 `119`회.
3. **`4. Sector ETF Rotation`**: 총 마찰비용 `$149.25` (초기 자금 대비 `1.49%`), 총 체결 `107`회.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 모니터링 포인트
- **과매수 국면 지속성**: SPY(85.9), QQQ(85.8), NVDA(85.5) 등 주요 지수 및 빅테크 종목의 RSI가 85를 상회하는 과매수 영역에 진입해 있어, 단기 숨고르기 장세나 변동성 확대 여부를 관찰해야 합니다.
- **채권 및 금리 동향**: TLT가 17.4의 극단적 과매도 구간에서 반등할지 혹은 금리 상승 압력이 지속될지 여부가 자산 배분형 에이전트(`risk_parity_3`, `min_variance_etf`)들의 포지션에 미치는 영향을 모니터링합니다.

### 7.2 리스크 관리 대상 에이전트 모니터링
- **서킷브레이커 근접 에이전트**:
  - `7. Macro & Sector Strategist` (누적 수익률 `-6.02%`, 회복 버퍼 `1.81 pp`)
  - `12. Congress Style` (누적 수익률 `-4.45%`, 회복 버퍼 `2.37 pp`)
- **파산 에이전트**: `2. Mean Reversion` (누적 손실 `-8.51%`, 누적 낙폭 `-10.13%` 도달로 파산 상태 유지).
