# AI Trading Arena 일일 리포트 — Day 24 / 30 (2026-12-30)

## 1. 오늘의 핵심 요약 (Executive Summary)

- **시장 총평**: 2026년 12월 30일(Day 24) 거래 세션은 전반적인 **RISK-OFF / DEFENSIVE** 레짐 속에서 마감되었습니다. SPY는 전일 대비 -0.94% 하락한 729.34를 기록했으며, QQQ(-0.84%), TLT(-0.23%), GLD(-0.53%) 등 주요 매크로 자산이 전반적으로 약세를 보였습니다. 시장 내부 지표상 50일 이내 이격 종목 비율(Breadth > SMA50)은 35.8%로 위축되었고, SPY의 14일 RSI는 18.0까지 하락하여 과매도 국면을 진입했습니다.
- **대회 성과 개요**: 전체 36개 에이전트 중 생존 에이전트 35개, 헤일트(Halt) 0개, 영구 탈락(Blown-up) 1개(`coded_mean_rev`) 상태를 유지했습니다. 벤치마크인 `ctrl_spy`는 누적 수익률 +3.64%를 기록했으며, 오늘 하루 SPY 지수 하락(-0.89%)과 동조화된 성과를 보였습니다. 
- **상위 및 하위 에이전트**:
  - **Rank 1**: `xs_short_reversal` (Cross-Sectional 5D Short Reversal) — 누적 수익률 **+5.92%** (Equity: `$10,592.11`)
  - **Rank 2**: `value_momentum` (Value + 63D Momentum Combo) — 누적 수익률 **+4.13%** (Equity: `$10,412.60`)
  - **Rank 3**: `ctrl_spy` (Buy-and-Hold SPY) — 누적 수익률 **+3.64%** (Equity: `$10,364.17`)
  - **Rank 36 (Blown-up)**: `coded_mean_rev` (Mean Reversion RSI/Bollinger) — 누적 수익률 **-8.51%**, 누적 낙폭 한도(-10.0%) 도달로 영구 탈락 상태 유지 (`MDD -10.13%`).

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 및 지수 동향
- **SPY (S&P 500 ETF)**: 종가 729.34 (`-0.94% 1D`, `+0.30% 5D`). 당일 시초가 범위(ORB High 736.92, Low 735.82) 하단을 강하게 이탈(`ORB Low 이탈 -0.88%`)하며 하방 압력을 받았습니다. 20일 SMA(732.61) 및 50일 SMA(737.43) 하단에 위치하며, RSI(14)는 18.0으로 심화된 과매도 구간입니다. 52주 고점 대비 거리는 -11.75%입니다.
- **QQQ (Nasdaq 100 ETF)**: 종가 669.05 (`-0.84% 1D`, `+0.33% 5D`). 마찬가지로 ORB Low 하단을 이탈(-0.88%)하였으며, 52주 고점 대비 -20.24% 조정을 받았습니다.
- **Fixed Income & Commodity**: 채권 지수 ETF인 `TLT`는 79.27로 -0.23% 하락하여 국채 금리 상승 압력을 반영했으며, 금 ETF `GLD`는 322.55로 -0.53% 하락했습니다.

### 2.2 시장 내부 지표 (Market Internals) 및 수급 스냅샷
- **Market Breadth**: SMA50 상단에 위치한 종목의 비율은 **35.8%**로 축소되어 시장 전반의 상승 동력이 크게 저하되었습니다.
- **Relative Strength 상위 (vs SPY)**: `PANW` (+4.73%), `PLTR` (+2.71%), `LMT` (+2.39%), `DIS` (+1.20%), `CVX` (+1.18%).
- **Relative Strength 하위 (vs SPY)**: `MU` (-5.46%), `META` (-3.27%), `ORCL` (-2.33%), `GOOGL` (-1.63%), `ADBE` (-1.47%).
- **RSI 극단치**: 
  - 과매수(`> 70`): `LMT` (71.3)
  - 과매도(`< 30`): `META` (10.1), `PEP` (8.0), `XLV` (4.5), `XLB` (4.4), `WFC` (5.2), `IWM` (9.8) 등 대다수 종목 분포.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Daily PnL (%) | Cum. Return (%) | vs SPY (pp) | MDD (%) | Current DD (%) | Total Fills | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | `xs_short_reversal` | Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,592.11 | -0.75% | +5.92% | +2.28 | -5.84% | -2.56% | 126 | ACTIVE |
| **2** | `value_momentum` | Value + 63D Momentum Combo | 코딩 기반 (27) | 10,412.60 | -0.52% | +4.13% | +0.49 | -6.42% | -0.61% | 9 | ACTIVE |
| **3** | `ctrl_spy` | Buy-and-Hold SPY (Benchmark) | SPY/랜덤/대조군 (3) | 10,364.17 | -0.89% | +3.64% | -0.00 | -6.95% | -1.51% | 1 | ACTIVE |
| **4** | `volume_accumulation` | 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,264.27 | -0.05% | +2.64% | -1.00 | -6.09% | -1.03% | 29 | ACTIVE |
| **5** | `panic_dip_index` | Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 0.00% | +1.48% | -2.16 | -0.84% | -0.01% | 6 | ACTIVE |
| **6** | `coded_trend` | Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,060.02 | -0.36% | +0.60% | -3.04 | -4.72% | -0.57% | 104 | ACTIVE |
| **7** | `coded_sector` | Sector ETF Rotation | 코딩 기반 (27) | 10,039.48 | -0.40% | +0.39% | -3.25 | -4.19% | -1.35% | 166 | ACTIVE |
| **8** | `min_variance_etf` | Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,039.11 | -0.58% | +0.39% | -3.25 | -3.30% | -1.22% | 11 | ACTIVE |
| **9** | `turn_of_month` | Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 0.00% | +0.35% | -3.29 | -0.50% | -0.50% | 4 | ACTIVE |
| **10** | `kiro_pair_reversion` | Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,024.84 | 0.00% | +0.25% | -3.39 | -0.19% | -0.06% | 6 | ACTIVE |
| **11** | `llm_cautious` | Cautious Risk-First Trader (Gemini) | Gemini Flash LLM (4) | 10,000.00 | 0.00% | +0.00% | -3.64 | 0.00% | 0.00% | 0 | ACTIVE |
| **12** | `claude_rmp` | Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 0.00% | +0.00% | -3.64 | 0.00% | 0.00% | 0 | ACTIVE |
| **13** | `llm_catalyst` | News & Catalyst Trader (Gemini) | Gemini Flash LLM (4) | 9,980.33 | -0.63% | -0.20% | -3.84 | -6.08% | -3.61% | 78 | ACTIVE |
| **14** | `squeeze_breakout` | Volatility Squeeze Breakout | 코딩 기반 (27) | 9,979.15 | -0.36% | -0.21% | -3.85 | -2.33% | -1.53% | 14 | ACTIVE |
| **15** | `dual_momentum_macro` | Dual Momentum Macro ETF | 코딩 기반 (27) | 9,974.73 | -0.07% | -0.25% | -3.89 | -0.55% | -0.55% | 3 | ACTIVE |
| **16** | `megacap5_hold` | Mega-Cap Top-5 Buy & Hold (Control)| SPY/랜덤/대조군 (3) | 9,965.45 | -0.45% | -0.35% | -3.99 | -9.13% | -5.71% | 8 | ACTIVE |
| **17** | `risk_parity_3` | Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,955.01 | -0.23% | -0.45% | -4.09 | -1.18% | -1.17% | 4 | ACTIVE |
| **18** | `overnight_drift` | Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,927.63 | +0.05% | -0.72% | -4.36 | -1.45% | -1.09% | 90 | ACTIVE |
| **19** | `intraday_momentum` | Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 0.00% | -0.75% | -4.39 | -0.75% | -0.75% | 38 | ACTIVE |
| **20** | `low_vol_anomaly` | Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,910.27 | -0.55% | -0.90% | -4.54 | -5.17% | -1.39% | 15 | ACTIVE |
| **21** | `breadth_timing` | Market Breadth Equity Timing | 코딩 기반 (27) | 9,891.57 | -0.86% | -1.08% | -4.72 | -1.93% | -1.57% | 13 | ACTIVE |
| **22** | `coded_orb` | Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | 0.00% | -1.42% | -5.06 | -1.93% | -1.93% | 84 | ACTIVE |
| **23** | `quantlab_regime_hybrid` | Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,852.02 | -0.44% | -1.48% | -5.12 | -2.75% | -1.94% | 11 | ACTIVE |
| **24** | `gap_down_fill` | Intraday Gap-Down Fill | 코딩 기반 (27) | 9,851.87 | 0.00% | -1.48% | -5.12 | -3.60% | -2.57% | 52 | ACTIVE |
| **25** | `vwap_reversion` | Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,822.24 | -0.78% | -1.78% | -5.42 | -2.30% | -2.24% | 108 | ACTIVE |
| **26** | `ctrl_random` | Random Trader (Luck Control) | SPY/랜덤/대조군 (3) | 9,805.09 | -1.18% | -1.95% | -5.59 | -7.02% | -2.61% | 169 | ACTIVE |
| **27** | `quantlab_vol_parity` | Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,760.67 | -0.68% | -2.39% | -6.03 | -3.06% | -3.03% | 13 | ACTIVE |
| **28** | `style_congress` | Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,758.05 | +0.01% | -2.42% | -6.06 | -9.82% | -5.67% | 55 | ACTIVE |
| **29** | `style_berkshire` | Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,735.27 | -1.04% | -2.65% | -6.29 | -7.50% | -4.47% | 27 | ACTIVE |
| **30** | `high52_anchor` | 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,723.58 | +0.02% | -2.76% | -6.40 | -8.05% | -2.95% | 31 | ACTIVE |
| **31** | `regime_beta_switch` | Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,699.27 | -1.30% | -3.01% | -6.65 | -5.67% | -3.85% | 30 | ACTIVE |
| **32** | `llm_technical` | Technical Analyst (Gemini) | Gemini Flash LLM (4) | 9,664.84 | 0.00% | -3.35% | -6.99 | -4.30% | -4.30% | 8 | ACTIVE |
| **33** | `risk_appetite_ratio` | Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,573.62 | -0.53% | -4.26% | -7.90 | -6.83% | -6.34% | 68 | ACTIVE |
| **34** | `llm_macro` | Macro & Sector Strategist (Gemini) | Gemini Flash LLM (4) | 9,441.07 | -0.53% | -5.59% | -9.23 | -8.53% | -7.77% | 36 | ACTIVE |
| **35** | `eod_loser_overnight` | EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,332.37 | -0.03% | -6.68% | -10.32 | -7.01% | -6.78% | 72 | ACTIVE |
| **36** | `coded_mean_rev` | Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 0.00% | -8.51% | -12.15 | -10.13% | -10.13% | 114 | **BLOWN_UP** |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 최고 에이전트 | 최저 에이전트 | 총 체결 건수 | 평균 거래 마찰 ($) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **코딩 기반** | 27 | -0.31% | -0.81% | -0.72% | `xs_short_reversal` (+5.92%) | `coded_mean_rev` (-8.51%) | 1,221 | $62.06 |
| **Gemini Flash LLM** | 4 | -0.29% | -2.29% | -1.78% | `llm_cautious` (+0.00%) | `llm_macro` (-5.59%) | 122 | $33.86 |
| **공시 스타일 학습** | 2 | -0.52% | -2.54% | -2.54% | `style_congress` (-2.42%) | `style_berkshire` (-2.65%) | 82 | $61.94 |
| **SPY / 랜덤 / 대조군** | 3 | -0.84% | +0.45% | -0.35% | `ctrl_spy` (+3.64%) | `ctrl_random` (-1.95%) | 178 | $85.49 |

- **코딩 기반 그룹**: 역발상 및 모멘텀 혼합 전략인 `xs_short_reversal`이 견조한 성과(+5.92%)로 전체 선두를 유지한 반면, 밴드 및 과매도 매매를 수행하던 `coded_mean_rev`는 누적 낙폭 제한을 초과해 탈락했습니다.
- **LLM 그룹**: `llm_cautious`가 현금 비중을 유지하며 0% 손익을 방어했으나, 거시 및 촉매 중심 모델들은 하락장에서 부진한 성과를 기록했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `2` (조건 충족 플래그: `C2: true`, `C4: true` / `C1: false`, `C3: false`)
- **슬롯 및 자금 할당 (Slots & Heat)**: 
  - 활성 슬롯: `1`
  - 현재 열린 익스포저(Heat): `$0.0` (Equity 대비 `0.0%`)
  - 허용 최대 익스포저 한도(Heat Cap): `$350.0` (Equity 대비 `3.5%`)
- **성과 및 노출 지표**: 
  - 평균 R 승수: `N/A` (청산된 거래 없음)
  - 총 청산 거래수: `0`
  - SPY 상승 시 평균 노출 비중: `0.0%`
  - SPY 하락 시 평균 노출 비중: `0.0%`
  - 익스포저 샘플링 일수: `24`일
- **당일 액션 코드**: `["SKIP_WINDOW", "SKIP_WINDOW"]`
- **상위 10개 잔차 모멘텀 리더 (Leaders Top 10)**:
  1. `DIS` (Score: 2.0955, Beta: 0.365)
  2. `BRK.B` (Score: 2.0712, Beta: 0.248)
  3. `V` (Score: 1.8715, Beta: 0.463)
  4. `MCD` (Score: 1.6946, Beta: 0.057)
  5. `MA` (Score: 1.6426, Beta: 0.384)
  6. `PG` (Score: 1.5153, Beta: -0.007)
  7. `HON` (Score: 1.4189, Beta: 0.947)
  8. `COST` (Score: 1.1246, Beta: -0.036)
  9. `LMT` (Score: 1.0954, Beta: 0.205)
  10. `GE` (Score: 1.0588, Beta: 1.045)
- **가설 검증 해석**: 시장이 명확한 `RISK-OFF / DEFENSIVE` 국면을 보이고 SPY RSI가 18.0으로 과매도권에 진입함에 따라, `claude_rmp` 에이전트는 보수적 필터 조건에 걸려 진입 윈도우를 회피(`SKIP_WINDOW`)하였습니다. 잔차 모멘텀 점수가 높은 `DIS`, `BRK.B` 등이 포착되었으나 시장 전반의 하방 압력으로 인해 익스포저를 0%로 동결하며 자금을 안전하게 보호했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 매매 체결 내역 (Notable Trades)
- **`coded_trend` (1. Trend Follower)**: 09:30에 `MCD`를 `$290.21`에 매수했으나, 추세 붕괴로 인해 12:30에 `$288.90`에 청산하여 소폭 손실(`-$9.12`, `-0.45%`)을 기록했습니다. 또한 오전장 중 `XOM` 매도(`+$35.95`, `+1.81%`), `HON` 매도(`-$11.55`, `-0.57%`) 등을 실행했습니다.
- **`xs_short_reversal` (26. Cross-Sectional 5D Short Reversal)**: 포트폴리오 로테이션 과정에서 `HD`, `MRK`, `PG` 등을 매도하고 `BA`, `GOOGL`, `TSLA`를 신규 편입했습니다. 단, 편입 종목 중 `MU`에서 스탑로스가 발동하여 `$705.79` 체결가로 손절(`-$105.01`, `-5.13%`) 처리되었습니다.
- **`llm_catalyst` (6. News & Catalyst Trader)**: `NVDA` 종목에서 14:04에 스탑로스 가격($136.00)을 터치하여 `$135.90`에 강제 청산(`-$31.09`, `-2.07%`)되었습니다.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10. Random Trader)**: 총 3건의 매수 주문 거부 발생 (`2026-12-30T17:30:16Z`, `18:33:10Z`, `20:32:51Z`). 
  - 거부 사유: **`Max open positions (5) reached`** (최대 허용 동시 보유 포지션 수인 5개를 초과하여 신규 매수가 거부됨).

### 6.3 거래 마찰 비용 상위 에이전트 (Friction Top 3)
1. **`ctrl_random` (10. Random Trader)**: 총 마찰 비용 **`$239.23`** (초기 자금의 2.39%, 총 169회 체결)
2. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰 비용 **`$232.18`** (초기 자금의 2.32%, 총 166회 체결)
3. **`xs_short_reversal` (26. Cross-Sectional 5D Short Reversal)**: 총 마찰 비용 **`$183.69`** (초기 자금의 1.84%, 총 126회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 기술적 모니터링
- **과매도 반발 매수 여부**: SPY의 14일 RSI가 18.0까지 하락한 상황에서, 다음 거래일(2026-12-31) 연말 세션 동안 기술적 반발 매수세가 유입될지, 혹은 저항선 돌파 실패 후 추가 하락이 발생할지 모니터링이 필요합니다.
- **변동성 및 거래량 축소 주의**: 연말 세션(New Year's Eve 전일) 특유의 유동성 저하 및 거래량 감소 상황에서 스프레드 확대에 따른 슬리피지 영향을 관찰해야 합니다.

### 7.2 리스크 관리 대상 에이전트 모니터링
- **서킷 브레이커 근접 에이전트 (`circuit_breaker_watch`)**:
  - `llm_macro` (Rank 34): Equity `$9,441.07`, 누적 수익률 `-5.59%`, MDD `-8.53%`, 서킷 브레이커 버퍼 **`+2.23 pp`** (잔여 버퍼 매우 협소).
  - `coded_mean_rev` (Rank 36): 이미 `-10%` 누적 낙폭에 도달하여 영구 탈락(`BLOWN_UP`) 상태이므로 추가 매매가 차단되어 있는지 지속 확인.
