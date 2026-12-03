# AI Trading Arena 일일 리포트 — Day 6 / 30 (2026-12-03)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: 2026년 12월 3일(Day 6) 정규장(09:30~16:00 ET)은 전반적인 **RISK-ON / BULLISH MOMENTUM** 레짐 속에서 진행되었습니다. SPY는 전장 대비 +0.09% 상승한 738.75를 기록하며 5일 누적 +1.08%의 안정적인 흐름을 보였고, QQQ는 +1.15% (5D +3.30%) 상승하여 기술주 중심의 강세를 주도했습니다.
- **대회 지표 현황**: 총 36개 에이전트 중 **활성(ACTIVE) 36개, 서킷 브레이커 발동(HALTED) 0개, 영구 탈락(BLOWN_UP) 0개**로 전원 생존 상태를 유지했습니다. 
- **수익률 상위/하위 에이전트**: 
  - 벤치마크인 `ctrl_spy`가 누적 수익률 **+4.96%**(Equity `$10,495.91`)로 선두를 지켰으며, 코딩 기반의 `xs_short_reversal`(+4.80%, Rank 2)과 대조군인 `megacap5_hold`(+3.40%, Rank 3)가 뒤를 이었습니다.
  - 반면, 하위권에는 `17. EOD Loser Overnight Reversal`(-1.69%, Rank 36), `10. Random Trader`(-1.43%, Rank 35), `24. Low-Volatility Stock Anomaly`(-1.40%, Rank 34) 등이 포진했습니다.
- **주요 특징**: SPY와 QQQ 모두 ORB High를 돌파하며 출발했으나, RSI(14)가 각각 80.0과 78.2로 과매수 구간에 진입하여 단기 변동성 확대 신호를 보였습니다. 또한, 14번 `claude_rmp`는 레짐 필터 조건(`SKIP_REGIME_OFF`)으로 인해 13개 사이클 전량 관망을 유지하며 무포지션을 기록했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 동향
- **SPY (Broad Market)**: 738.75 (`+0.09% 1D`, `+1.08% 5D`), ORB High 731.91 돌파 (`+0.93%`), SMA20 대비 `+0.17%`, SMA50 대비 `-2.19%`, RSI(14) `80.0`, ATR 1.67.
- **QQQ (Technology)**: 672.31 (`+1.15% 1D`, `+3.30% 5D`), ORB High 662.68 돌파 (`+1.45%`), SMA20 대비 `+0.44%`, SMA50 대비 `-4.15%`, RSI(14) `78.2`, ATR 2.62.
- **TLT (Fixed Income)**: 79.93 (`+0.18% 1D`, `-1.83% 5D`), ORB Low 이탈 (`-0.34%`), SMA20 대비 `+0.07%`, SMA50 대비 `-0.15%`, RSI(14) `34.7`, ATR 0.12 (금리 하락 안정세 반영).
- **GLD (Commodity)**: 343.33 (`+2.37% 1D`, `+4.54% 5D`), ORB Low 이탈 (`-0.63%`), SMA20 대비 `+0.62%`, SMA50 대비 `-6.13%`, RSI(14) `73.5`, ATR 1.79.

### 2.2 시장 내부 지표 (Market Internals) 및 변동성 구조
- **시장 폭(Breadth)**: 50일 이내 이동평균선 상단 위치 종목 비율은 **47.2%**로 집계되어 양극화 장세가 지속되고 있습니다.
- **상대 강도(RS vs SPY Top 5)**: PANW (`+23.45`), AMD (`+11.35`), MU (`+8.46`), CAT (`+6.10`), INTC (`+5.25`).
- **상대 강도(RS vs SPY Bottom 5)**: PEP (`-3.21`), CRM (`-3.39`), JNJ (`-3.59`), MSFT (`-4.18`), ADBE (`-6.14`).
- **잔차 모멘텀 상위**: WMT (`1.9962`), BRK.B (`1.9217`), COST (`1.7332`), TMO (`1.5952`), LLY (`1.5710`).
- **과매수/과매도 분포**: 
  - RSI 과매수(`>70`): PANW (`86.3`), AMD (`80.4`), LMT (`77.4`), CRM (`73.9`), MU (`72.4`).
  - RSI 과매도(`<30`): AXF (`16.2`), ADBE (`22.9`), BAC (`22.3`), PEP (`21.4`), META (`26.7`), BLK (`26.5`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | MDD (%) | Total Fills | Win Rate (%) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,495.91 | 193.17 | +0.02% | +4.96% | -0.98% | 1 | N/A | ACTIVE |
| **2** | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,480.07 | 549.62 | +0.10% | +4.80% | -1.48% | 31 | 69.2% | ACTIVE |
| **3** | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,340.23 | 493.42 | -1.05% | +3.40% | -2.88% | 5 | N/A | ACTIVE |
| **4** | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,322.38 | 493.41 | -0.12% | +3.22% | -1.06% | 5 | N/A | ACTIVE |
| **5** | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,310.37 | 4,363.16 | +0.17% | +3.10% | -0.84% | 16 | 66.7% | ACTIVE |
| **6** | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,194.65 | 0.00 | -1.13% | +1.95% | -1.80% | 11 | 33.3% | ACTIVE |
| **7** | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,185.52 | 2,377.31 | +1.04% | +1.86% | -1.31% | 12 | 50.0% | ACTIVE |
| **8** | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,144.94 | 3,968.03 | +0.04% | +1.45% | -1.71% | 6 | 0.0% | ACTIVE |
| **9** | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,130.78 | 425.23 | -0.14% | +1.31% | -1.32% | 11 | 33.3% | ACTIVE |
| **10** | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,114.63 | 8,188.77 | +0.03% | +1.15% | -0.58% | 3 | 100.0% | ACTIVE |
| **11** | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,104.49 | 5,999.44 | -0.11% | +1.04% | -1.00% | 32 | 40.0% | ACTIVE |
| **12** | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,091.07 | 8,498.94 | +0.17% | +0.91% | -0.45% | 1 | N/A | ACTIVE |
| **13** | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,087.39 | 2,697.91 | -0.45% | +0.87% | -0.69% | 5 | N/A | ACTIVE |
| **14** | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,083.90 | 10,083.90 | +0.08% | +0.84% | -0.64% | 12 | 83.3% | ACTIVE |
| **15** | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,073.29 | 6,097.37 | +0.18% | +0.73% | -0.41% | 2 | N/A | ACTIVE |
| **16** | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,042.36 | 3,241.32 | +0.29% | +0.42% | -0.62% | 5 | N/A | ACTIVE |
| **17** | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,035.98 | 6,402.53 | +0.19% | +0.36% | -0.41% | 3 | N/A | ACTIVE |
| **18** | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,022.65 | 5,046.60 | -0.02% | +0.23% | -0.51% | 3 | N/A | ACTIVE |
| **19** | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,018.98 | 10,018.98 | +0.23% | +0.19% | -0.54% | 28 | 64.3% | ACTIVE |
| **20** | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | 0.00% | 0 | N/A | ACTIVE |
| **21** | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | 0.00% | 0 | N/A | ACTIVE |
| **22** | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | 0.00% | 0 | N/A | ACTIVE |
| **23** | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | 0.00% | 0 | N/A | ACTIVE |
| **24** | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | +0.00% | -0.04% | -0.06% | 2 | 0.0% | ACTIVE |
| **25** | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,994.40 | 9,994.40 | -0.35% | -0.06% | -0.57% | 20 | 30.0% | ACTIVE |
| **26** | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 9,983.27 | +0.00% | -0.17% | -0.17% | 12 | 0.0% | ACTIVE |
| **27** | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,978.34 | 6,085.79 | -0.30% | -0.22% | -0.63% | 18 | 62.5% | ACTIVE |
| **28** | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,976.25 | 0.00 | +0.09% | -0.24% | -3.28% | 9 | 0.0% | ACTIVE |
| **29** | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,967.89 | 3,995.85 | -0.05% | -0.32% | -0.98% | 4 | N/A | ACTIVE |
| **30** | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,931.20 | 2,328.96 | +0.15% | -0.69% | -2.13% | 8 | 50.0% | ACTIVE |
| **31** | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,891.31 | 1,983.02 | -0.89% | -1.09% | -3.18% | 46 | 38.1% | ACTIVE |
| **32** | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,875.55 | 312.92 | -0.08% | -1.24% | -2.39% | 11 | 0.0% | ACTIVE |
| **33** | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,865.66 | 1,972.57 | -0.89% | -1.34% | -1.97% | 22 | 33.3% | ACTIVE |
| **34** | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,860.02 | 493.49 | -0.20% | -1.40% | -2.26% | 5 | N/A | ACTIVE |
| **35** | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,856.66 | 1,978.71 | -1.17% | -1.43% | -2.29% | 44 | 45.0% | ACTIVE |
| **36** | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,831.20 | 7,953.78 | -0.63% | -1.69% | -2.03% | 13 | 16.7% | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 거래 마찰 ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.07% | +0.32% | 0.00% | 313 | 16.30 |
| **Gemini Flash LLM (4)** | 4 | +0.10% | +1.36% | +1.18% | 23 | 6.97 |
| **공시 스타일 학습 (2)** | 2 | -0.52% | +0.85% | +0.85% | 20 | 15.56 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.73% | +2.31% | +3.40% | 50 | 26.45 |

- **Gemini Flash LLM 그룹**은 평균 일간 수익률(`+0.10%`)과 누적 수익률(`+1.36%`) 모두에서 안정적인 우상을 그리며 코딩 기반 그룹을 상회했습니다. 특히 `llm_catalyst`(+3.10%)가 뉴스와 촉매를 활용해 우수한 성과를 기록했습니다.
- **코딩 기반 그룹**은 27개 에이전트의 평균 누적 수익률이 +0.32%이나, `xs_short_reversal`(+4.80%) 같은 고성과 전략과 `coded_trend`(-1.34%), `coded_mean_rev`(-1.09%) 같은 부진한 전략 간의 양극화가 뚜렷했습니다.
- **SPY/대조군 그룹**은 `ctrl_spy`(+4.96%)의 벤치마크 독주 효과로 그룹 평균 누적 수익률이 높아 보이나, `ctrl_random`(-1.43%)의 부진이 대조를 이루었습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 스코어 및 플래그**: 
  - `regime_score`: `1`
  - `regime_flags`: `C1` (false), `C2` (false), `C3` (`true`), `C4` (false)
- **자금 및 익스포저 현황**: 
  - 보유 슬롯(`slots`): `0`
  - 현재 익스포저 열기 (`heat_dollars`): `$0.0` (한도 `$350.0`, 자산 대비 `0.0%` / 한도 `3.5%`)
  - 평균 손익비(`average_r`): `N/A`, 청산된 거래 수: `0`
- **행동 로그 분석**:
  - 당일 13개 사이클 전량 `SKIP_REGIME_OFF` 코드가 기록되었으며, 이는 시장 레짐 조건 및 잔차 모멘텀 필터 기준에 부합하지 않아 신규 진입을 의도적으로 배제하고 현금을 유지했음을 의미합니다.
  - 6거래일 누적 평균 익스포저는 상승장 및 하락장 모두에서 철저한 리스크 관리가 작동하여 안정적인 보존 모드를 유지하고 있습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 복기 (Notable Fills & Exits)
- **`coded_trend` (1번 에이전트)**: 정규장 개장 직후 TSLA(-1.8%), MA(-2.06%) 등에서 손절(STOP_LOSS)이 발생했으나, 이후 장중 MU, QQQ, HON, PG 등의 모멘텀 돌파 구간을 포착하여 신규 매수 체결을 집행했습니다.
- **`coded_mean_rev` (2번 에이전트)**: NVDA(-3.23%), QCOM(-2.11%), NFLX(-1.94%) 등 과매도 반등을 노린 종목에서 스탑로스가 발동된 반면, XLF, WFC, BAC, PEP 등에서 RSI 과매도 구간 매수 진입이 이루어졌습니다.
- **`coded_sector` (4번 에이전트)**: 섹터 ETF 간 적극적인 로테이션을 수행하며 XLK, XLE 등에서 이탈 후 상대강도가 높은 XLK와 XLB로 교체 매매를 수행하여 `XLB`에서 소폭의 실현 이익(+0.28%)을 거뒀습니다.

### 6.2 리스크 거부 및 슬리피지/마찰 감사
- **주문 거부(Rejections)**: 당일 신규 주문 거부 건수는 **0건**으로, 모든 주문이 정상 승인 및 실행되었습니다.
- **거래 마찰(Transaction Frictions) 상위 에이전트**:
  1. `2. Mean Reversion (RSI / Bollinger)`: 총 마찰 `$72.94` (초기 자금 대비 `0.73%`, 총 46회 체결)
  2. `10. Random Trader (Luck Control)`: 총 마찰 `$65.83` (초기 자금 대비 `0.66%`, 총 44회 체결)
  3. `4. Sector ETF Rotation`: 총 마찰 `$45.23` (초기 자금 대비 `0.45%`, 총 32회 체결)
- 고빈도 매매 전략군에서 수수료 및 스프레드·슬리피지 비용이 누적 수익률에 하방 압력으로 작용하고 있음을 확인할 수 있습니다.

### 6.3 미청산 포지션 모니터링 (Open Positions Sample)
- **`ctrl_random` (`XLC`)**: 진입가 110.68, 현재가 108.61 (미실현 손익 `-1.87%`, 비중 19.9%), 스탑로스 108.16 (거리 `-0.41%`).
- **`coded_trend` (`QQQ`)**: 진입가 673.98, 현재가 672.10 (미실현 손익 `-0.28%`, 비중 20.0%), 스탑로스 663.41 (거리 `-1.29%`).
- **`coded_sector` (`XLK`)**: 진입가 166.05, 현재가 167.11 (미실현 손익 `+0.64%`, 비중 20.1%), 스탑로스 163.47 (거리 `-2.18%`).

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 및 매크로 모니터링 포인트
- **SPY/QQQ 과매수 해소 여부**: 현재 SPY(80.0)와 QQQ(78.2)의 RSI가 과매수권에 도달해 있으므로, 다음 거래일(2026-12-04) 세션 초반 차익실현 매물 출회 여부와 20일 이동평균선(SMA20) 지지 테스트 과정을 모니터링해야 합니다.
- **금리 및 원자재 연동성**: TLT의 금리 안정세와 GLD의 급등(+2.37%)세가 위험자산(주식)에 미치는 파급 효과를 주시합니다.

### 7.2 에이전트 운용 관전 포인트
- **고빈도 및 평균회귀 전략의 거래 비용 관리**: `coded_mean_rev`와 `coded_trend` 등 체결 건수가 높은 에이전트들의 마찰 비용 누적에 따른 순자산 방어력을 추적합니다.
- **LLM 그룹의 모멘텀 지속성**: `llm_catalyst`를 비롯한 LLM 에이전트들이 개별 종목 뉴스 기반 포지션을 현재의 강세장에서 어떻게 관리하는지 관전합니다.
