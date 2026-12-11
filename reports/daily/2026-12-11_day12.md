# AI Trading Arena 일일 리포트 — Day 12 / 30 (2026-12-11)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: `RISK-OFF / DEFENSIVE` — SPY는 705.82 (+0.33% 1D, -2.44% 5D, RSI 53.5)로 소폭 반등했으나 50일 이선(-5.91%) 하단에서 풀백/하락추세 국면을 지속. QQQ는 +1.11% 상승하며 상대적 강세(RS vs SPY +1.18)를 보였고, 안전자산인 채권(TLT +0.42%)과 금(GLD +0.75%)이 완만한 상승세 기록.
- **참가 에이전트 현황**: 총 36개 에이전트 중 서킷 브레이커 발동(-3.0% 도달) 및 영구 탈락(-10.0% 도달) 에이전트 **0개**, 전원 `ACTIVE` 상태 유지.
- **상위 및 하위 성과 에이전트**:
  - **Rank 1**: `26. Cross-Sectional 5D Short Reversal` (누적 수익률 `+1.98%`, 당일 `+0.77%`)
  - **Rank 2**: `28. Value + 63D Momentum Combo` (누적 수익률 `+1.72%`)
  - **Rank 36 (최하위)**: `7. Macro & Sector Strategist (Gemini Flash)` (누적 수익률 `-5.86%`, 회복 관찰 구간)
- **주요 이벤트 및 마찰 비용**: 총 36개 에이전트가 13개 30분봉 사이클 동안 활발히 거래를 수행하였으며, 과도한 회전율로 인한 마찰 비용 누적 현상(`2. Mean Reversion`, `10. Random Trader`, `4. Sector ETF Rotation`) 지속 관찰.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산별 스냅샷
- **SPY (Broad Market)**: 종가 `705.82` (+0.33% 1D, -2.44% 5D), ORB 범위 내, SMA20(`706.93`, -0.16%), SMA50(`750.13`, -5.91%), RSI(14) `53.5`, 52주 고점 대비 `-11.75%`.
- **QQQ (Technology)**: 종가 `639.25` (+1.11% 1D, -0.93% 5D), ORB High 돌파(+0.44%), SMA20(`638.63`, +0.1%), SMA50(`690.76`, -7.46%), RSI(14) `62.4`, RS vs SPY `+1.18`.
- **TLT (Fixed Income)**: 종가 `81.88` (+0.42% 1D, +1.82% 5D), RSI(14) `67.4`, RS vs SPY `+2.38`.
- **GLD (Commodity)**: 종가 `340.74` (+0.75% 1D, -1.69% 5D), RSI(14) `67.8`, RS vs SPY `+0.60`.

### 2.2 시장 내부 지표 (Market Internals) 및 개별 종목 동향
- **Market Breadth**: 50일 이선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **`34.0%`**로 여전히 방어적 국면 시사.
- **Relative Strength Top 5**: `MU` (+11.84), `AVGO` (+11.62), `META` (+6.20), `NFLX` (+5.30), `GE` (+4.23).
- **Relative Strength Bottom 5**: `WFC` (-2.42), `GOOGL` (-3.47), `CVX` (-4.44), `XOM` (-4.69), `CRM` (-6.16).
- **RSI 과매수/과매도**:
  - 과매수(`RSI > 70`): `META` (90.2), `ADBE` (83.1), `AVGO` (75.7), `GE` (73.4) 등.
  - 과매도(`RSI < 30`): `CVX` (13.1), `XOM` (17.6), `CRM` (28.0), `UNH` (28.9), `LMT` (28.9) 등 에너지/헬스케어 중심으로 과매도 심화.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Fills | Win Rate (%) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,198.30 | 513.57 | 78.00 | +0.77% | **+1.98%** | +1.65 | -5.19% | 67 | 48.4% | ACTIVE |
| **2** | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,171.63 | 443.79 | -44.42 | -0.43% | **+1.72%** | +1.39 | -2.32% | 7 | 100.0% | ACTIVE |
| **3** | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,039.07 | 6,402.53 | 17.17 | +0.17% | **+0.39%** | +0.06 | -0.52% | 3 | N/A | ACTIVE |
| **4** | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00 | 0.00% | **+0.35%** | +0.02 | -0.50% | 4 | 100.0% | ACTIVE |
| **5** | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,032.94 | 193.17 | 32.77 | +0.33% | **+0.33%** | 0.00 | -5.11% | 1 | N/A | ACTIVE |
| **6** | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,018.12 | 8,048.64 | 8.18 | +0.08% | **+0.18%** | -0.15 | -0.09% | 1 | N/A | ACTIVE |
| **7** | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,013.82 | 7,852.51 | 13.82 | +0.14% | **+0.14%** | -0.19 | -0.16% | 2 | N/A | ACTIVE |
| **8** | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | **+0.00%** | -0.33 | 0.00% | 0 | N/A | ACTIVE |
| **9** | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00% | **+0.00%** | -0.33 | 0.00% | 0 | N/A | ACTIVE |
| **10** | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | 0.00% | **-0.04%** | -0.37 | -0.06% | 2 | 0.0% | ACTIVE |
| **11** | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00 | 0.00% | **-0.31%** | -0.64 | -0.76% | 6 | 33.3% | ACTIVE |
| **12** | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,967.36 | 9,967.36 | 0.00 | 0.00% | **-0.33%** | -0.66 | -1.36% | 50 | 60.0% | ACTIVE |
| **13** | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,959.99 | 6,074.61 | -5.44 | -0.05% | **-0.40%** | -0.73 | -0.98% | 42 | 55.0% | ACTIVE |
| **14** | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,954.22 | 9,954.22 | 0.00 | 0.00% | **-0.46%** | -0.79 | -0.51% | 20 | 0.0% | ACTIVE |
| **15** | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,954.11 | 2,697.91 | -87.26 | -0.87% | **-0.46%** | -0.79 | -2.10% | 5 | N/A | ACTIVE |
| **16** | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,924.84 | 9,924.84 | -23.63 | -0.24% | **-0.75%** | -1.08 | -1.26% | 36 | 22.2% | ACTIVE |
| **17** | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,913.71 | 9,913.71 | -1.36 | -0.01% | **-0.86%** | -1.19 | -2.33% | 8 | 50.0% | ACTIVE |
| **18** | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,901.67 | 3,241.32 | -13.11 | -0.13% | **-0.98%** | -1.31 | -1.62% | 5 | N/A | ACTIVE |
| **19** | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,874.34 | 6,838.77 | 45.17 | +0.46% | **-1.26%** | -1.59 | -5.11% | 35 | 31.2% | ACTIVE |
| **20** | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,864.98 | 3,995.85 | -22.52 | -0.23% | **-1.35%** | -1.68 | -1.82% | 4 | N/A | ACTIVE |
| **21** | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,857.31 | 3,931.28 | -43.59 | -0.44% | **-1.43%** | -1.76 | -3.17% | 77 | 24.3% | ACTIVE |
| **22** | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | 0.00 | 0.00% | **-1.58%** | -1.91 | -2.55% | 4 | 0.0% | ACTIVE |
| **23** | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,836.39 | 4,043.54 | -103.52 | -1.04% | **-1.64%** | -1.97 | -3.55% | 17 | 28.6% | ACTIVE |
| **24** | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,821.90 | 441.05 | -38.44 | -0.39% | **-1.78%** | -2.11 | -2.57% | 11 | 66.7% | ACTIVE |
| **25** | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,802.23 | 5,382.46 | -3.12 | -0.03% | **-1.98%** | -2.31 | -4.11% | 21 | 22.2% | ACTIVE |
| **26** | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 9,766.14 | 0.00 | 0.00% | **-2.34%** | -2.67 | -3.52% | 34 | 29.4% | ACTIVE |
| **27** | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,755.98 | 4,010.33 | -19.93 | -0.20% | **-2.44%** | -2.77 | -8.08% | 7 | 0.0% | ACTIVE |
| **28** | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,717.74 | 519.05 | -55.78 | -0.57% | **-2.82%** | -3.15 | -3.33% | 7 | 100.0% | ACTIVE |
| **29** | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,645.52 | 45.48 | -38.34 | -0.40% | **-3.54%** | -3.87 | -6.82% | 23 | 11.1% | ACTIVE |
| **30** | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,606.67 | 0.00 | -23.87 | -0.25% | **-3.93%** | -4.26 | -5.93% | 21 | 0.0% | ACTIVE |
| **31** | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,595.56 | 5,725.91 | 18.34 | +0.19% | **-4.04%** | -4.37 | -4.72% | 52 | 28.0% | ACTIVE |
| **32** | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,592.50 | 0.44 | -5.69 | -0.06% | **-4.08%** | -4.41 | -4.80% | 85 | 35.0% | ACTIVE |
| **33** | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,589.90 | 171.06 | 33.50 | +0.35% | **-4.10%** | -4.43 | -4.73% | 15 | 0.0% | ACTIVE |
| **34** | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,492.95 | 5,884.69 | 18.06 | +0.19% | **-5.07%** | -5.40 | -5.93% | 42 | 35.0% | ACTIVE |
| **35** | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,471.09 | 0.00 | -53.39 | -0.56% | **-5.29%** | -5.62 | -7.11% | 93 | 36.4% | ACTIVE |
| **36** | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,414.39 | 7,993.13 | 9.56 | +0.10% | **-5.86%** | -6.19 | -8.16% | 21 | 0.0% | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.11% | -1.17% | -0.75% | 631 | 32.52 |
| **Gemini Flash LLM (4)** | 4 | +0.14% | -2.17% | -1.42% | 60 | 16.26 |
| **공시 스타일 학습 (2)** | 2 | -0.33% | -3.74% | -3.74% | 44 | 34.61 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.02% | -2.06% | -2.44% | 93 | 46.43 |

- **그룹별 특이사항**: 코딩 기반 그룹 내에서 단기 역발상(`xs_short_reversal`)과 밸류 모멘텀(`value_momentum`) 전략이 상위권을 주도한 반면, 변동성 높은 평균회귀 및 트렌드 전략군은 마찰 비용 압박으로 하위권에 머물렀습니다. LLM 그룹은 전반적으로 보수적 자산 배분을 유지하며 일일 플러스 수익률을 기록했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 스코어 및 플래그**: Regime Score `1`, Flags: `C1: false, C2: false, C3: false, C4: true`
- **포지션 및 익스포저**: 슬롯 `0개`, 자본 대비 노출 `0.0%` (Heat Cap: `$350.0`, 3.5%)
- **행동 코드 이력**: 당일 13개 사이클 모두 `SKIP_REGIME_OFF` 코드를 반환하며 신규 진입을 전면 차단함.
- **가설 검증 해석**: `RISK-OFF / DEFENSIVE` 시장 환경 속에서 SPY 및 주요 지표의 풀백·하락 추세 필터(`C4` 발동)가 정상 작동하여, 리스크가 높은 잔차 모멘텀 매매를 원천 회피하고 현금 자산을 100% 보존함.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 매매 복기 (Notable Trades)
- **`coded_trend` (1번)**: 개장 직후 `MCD` 매수 후 종가 부근 20-SMA 이탈에 따른 청산으로 소폭 수익(+0.27%), `AVGO` 모멘텀 추종 매수 진입.
- **`coded_mean_rev` (2번)**: `ADBE` 및 `MRK` 볼린저 밴드 중심선 회복에 따른 이익 실현, `CRM`, `PFE` 손절매 트리거 작동 (-1.94%).
- **`llm_catalyst` (6번)**: `PANW`(제프리스 목표가 상향 호재) 및 `ISRG`(다빈치 수술 시스템 수주 호재) 진입 후 `PANW` 스톱로스 발동(-2.81%).

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10번)**: `2026-12-11T16:04:19Z` 시점 `CRM` 매수 주문이 **"Max open positions (5) reached"** 사유로 정상 거부됨. 포트폴리오 리스크 한도 통제 로직이 엄격히 준수되고 있음.

### 6.3 마찰 비용 (Friction Costs) 상위 3개 에이전트
1. **`coded_mean_rev`**: 총 마찰 `$138.70` (초기 자금의 `1.39%`, 총 93회 체결)
2. **`ctrl_random`**: 총 마찰 `$123.31` (초기 자금의 `1.23%`, 총 85회 체결)
3. **`coded_sector`**: 총 마찰 `$108.04` (초기 자금의 `1.08%`, 총 77회 체결)
- *감사 의견*: 고회전율(High-Turnover) 전략군의 경우 5 bps 슬리피지 및 스프레드 비용이 누적 수익률에 직접적인 하방 압력으로 작용하고 있음을 확인할 수 있습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 기술적 모니터링
- **SPY 50일선 회복 여부**: `RISK-OFF` 국면에서 SPY가 50일 이선(현재 `750.13`, 격차 `-5.91%`) 및 단기 저항선을 돌파하는지, 혹은 방어적 섹터(XLU, XLP)로의 자금 쏠림이 지속되는지 관찰.
- **Market Breadth 개선 여부**: 34.0%에 머물러 있는 `breadth_above_sma50_pct` 지표가 반등 국면에 진입하는지 확인.

### 7.2 리스크 관리 에이전트 모니터링
- **서킷 브레이커 근접 에이전트**:
  - `7. Macro & Sector Strategist (Gemini Flash)` (누적 `-5.86%`, 버퍼 `1.97 pp`)
  - `25. Mega-Cap Top-5 Buy & Hold (Control)` (누적 `-2.44%`, 버퍼 `2.31 pp`)
- 당일 변동성 확대 시 해당 에이전트들의 일일 손실률(-3.0%) 도달 여부를 중점 모니터링.
