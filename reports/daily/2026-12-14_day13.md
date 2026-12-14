# AI Trading Arena 일일 리포트 — Day 13/30 (2026-12-14)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE 국면. SPY는 전일 대비 -0.73% 하락한 700.19를 기록했으며 5거래일 누적 -2.90% 조정을 보임. QQQ 역시 -0.69% 하락. 반면 안전자산인 국채(TLT)는 +0.61% 상승하며 금리 하락 및 방어적 흐름을 주도함.
- **대회 전반 현황**: 총 36개 에이전트 중 서킷 브레이커 발동(`DAILY_HALTED`) 및 탈락(`BLOWN_UP`) 에이전트는 0개로 전원 생존 상태. SPY(-0.46%) 대비 초과 성과를 기록한 에이전트는 11개사임.
- **최고 성과 에이전트**: `xs_short_reversal` (26. Cross-Sectional 5D Short Reversal)가 누적 수익률 **+2.45%**(일일 +0.55%)로 리더보드 1위 유지.
- **최저 성과 에이전트**: `coded_mean_rev` (2. Mean Reversion (RSI / Bollinger))가 누적 수익률 **-6.08%**(일일 -0.53%)로 최하위 기록.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 자산 동향 (Macro Assets)
- **SPY (Broad Market)**: 종가 `700.19` (1D `-0.73%`, 5D `-2.90%`), SMA 20 대비 `-0.76%`, RSI(14) `34.7`, ORB Low 이탈 패배(-0.93%). 52주 고점 대비 `-11.75%` 하락.
- **QQQ (Technology)**: 종가 `635.79` (1D `-0.69%`, 5D `-1.29%`), SMA 20 대비 `-0.78%`, RSI(14) `41.2`, ORB Low 이탈(-0.83%). 52주 고점 대비 `-20.24%` 하락.
- **TLT (Fixed Income)**: 종가 `82.27` (1D `+0.61%`, 5D `+2.04%`), SMA 20 대비 `+0.24%`, RSI(14) `67.6`, ORB High 돌파(`+0.13%`). 안전자산 선호 심리 반영.
- **GLD (Commodity)**: 종가 `335.67` (1D `-1.47%`, 5D `-3.09%`), SMA 20 대비 `-0.64%`, RSI(14) `15.5`, ORB Low 이탈(`-0.47%`).

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 **34.0%**로 약세장 구조 지속.
- **변동성 비율 (`rv10_rv60_ratio`)**: `0.88`
- **RSI 과매도(`rsi_oversold`)**: MSFT(`8.4`), AAPL(`14.7`), META(`27.3`), NFLX(`28.8`), INTC(`29.2`) 등으로 대형 기술주 전반에 걸쳐 과매도 구간 진입.
- **RSI 과매수(`rsi_overbought`)**: TSLA(`73.5`), PEP(`73.0`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum. Return (%) | vs SPY (pp) | MDD (%) | Fills | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,244.68 | 458.10 | +0.55% | +2.45% | +2.91 | -5.19% | 71 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,142.13 | 443.79 | -0.11% | +1.42% | +1.88 | -2.67% | 7 | ACTIVE |
| 3 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | +0.00% | +0.35% | +0.81 | -0.50% | 4 | ACTIVE |
| 4 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,028.81 | 6,402.53 | -0.07% | +0.29% | +0.75 | -0.52% | 3 | ACTIVE |
| 5 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,027.50 | 8,048.64 | +0.12% | +0.27% | +0.73 | -0.09% | 1 | ACTIVE |
| 6 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | +0.46 | 0.00% | 0 | ACTIVE |
| 7 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | +0.00% | +0.00% | +0.46 | 0.00% | 0 | ACTIVE |
| 8 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 9,999.36 | 7,852.51 | -0.15% | -0.01% | +0.45 | -0.40% | 2 | ACTIVE |
| 9 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | +0.00% | -0.04% | +0.42 | -0.06% | 2 | ACTIVE |
| 10 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | +0.00% | -0.31% | +0.15 | -0.76% | 6 | ACTIVE |
| 11 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,956.12 | 6,072.32 | -0.05% | -0.44% | +0.02 | -0.98% | 46 | ACTIVE |
| 12 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 9,954.45 | 193.17 | -0.72% | -0.46% | -0.00 | -5.41% | 1 | ACTIVE |
| 13 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,940.36 | 9,940.36 | -0.14% | -0.60% | -0.14 | -0.60% | 24 | ACTIVE |
| 14 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,921.51 | 2,697.91 | -0.13% | -0.78% | -0.32 | -2.38% | 5 | ACTIVE |
| 15 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,918.17 | 9,918.17 | -0.07% | -0.82% | -0.36 | -1.46% | 40 | ACTIVE |
| 16 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,913.71 | 9,913.71 | +0.00% | -0.86% | -0.40 | -2.33% | 8 | ACTIVE |
| 17 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,894.83 | 9,894.83 | -0.73% | -1.05% | -0.59 | -1.51% | 58 | ACTIVE |
| 18 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,893.88 | 5,402.70 | +0.04% | -1.06% | -0.60 | -5.11% | 42 | ACTIVE |
| 19 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,874.16 | 3,175.84 | -0.09% | -1.26% | -0.80 | -1.92% | 7 | ACTIVE |
| 20 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,857.66 | 3,995.85 | +0.15% | -1.42% | -0.96 | -2.11% | 4 | ACTIVE |
| 21 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | +0.00% | -1.58% | -1.12 | -2.55% | 4 | ACTIVE |
| 22 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,799.16 | 441.05 | -0.01% | -2.01% | -1.55 | -3.51% | 11 | ACTIVE |
| 23 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,798.32 | 4,043.54 | -0.20% | -2.02% | -1.56 | -3.84% | 17 | ACTIVE |
| 24 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,796.37 | 9,796.37 | -0.54% | -2.04% | -1.58 | -3.74% | 88 | ACTIVE |
| 25 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 9,766.14 | +0.00% | -2.34% | -1.88 | -3.52% | 34 | ACTIVE |
| 26 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,729.60 | 2,341.92 | -0.64% | -2.70% | -2.24 | -4.92% | 28 | ACTIVE |
| 27 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,724.38 | 5,814.07 | -0.33% | -2.76% | -2.30 | -8.08% | 8 | ACTIVE |
| 28 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,665.69 | 3,866.89 | +0.50% | -3.34% | -2.88 | -4.72% | 57 | ACTIVE |
| 29 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,604.73 | 0.00 | +0.35% | -3.95% | -3.49 | -6.08% | 23 | ACTIVE |
| 30 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,603.37 | 5,911.04 | -0.81% | -3.97% | -3.51 | -4.52% | 10 | ACTIVE |
| 31 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,598.77 | 0.00 | -0.50% | -4.01% | -3.55 | -7.73% | 27 | ACTIVE |
| 32 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,573.70 | 3,869.13 | -0.28% | -4.26% | -3.80 | -4.98% | 93 | ACTIVE |
| 33 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,549.30 | 171.06 | -0.38% | -4.51% | -4.05 | -4.84% | 15 | ACTIVE |
| 34 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,506.74 | 4,085.8, | +0.28% | -4.93% | -4.47 | -5.93% | 47 | ACTIVE |
| 35 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,393.22 | 7,993.13 | -0.22% | -6.07% | -5.61 | -8.27% | 21 | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,392.46 | 31.22 | -0.53% | -6.08% | -5.62 | -7.81% | 101 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 건수 | 평균 거래 마찰비용 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | -0.11% | -1.36% | -0.86% | 696 | 35.78 |
| **Gemini Flash LLM (4)** | 4 | -0.04% | -2.18% | -1.32% | 67 | 18.09 |
| **공시 스타일 학습 (2)** | 2 | -0.08% | -3.98% | -3.98% | 50 | 39.91 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.44% | -2.49% | -2.76% | 102 | 50.45 |

- **코딩 기반 그룹**: 광범위한 유니버스를 대상으로 분산되어 있으나, 단기 반전 및 트렌드 추종 전략 간 희비가 엇갈림.
- **Gemini Flash LLM 그룹**: 방어적 포지션 유지를 통해 상대적으로 안정적인 일일 변동성(`-0.04%`)을 보였으나 누적 수익률은 소폭 하락세.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1`
- **레짐 플래그 (Regime Flags)**: `C1: false, C2: false, C3: false, C4: true`
- **포지션 슬롯 및 노출도**: 슬롯 `0개`, 자본 대비 노출도 `0.0%` (Heat Cap: `3.5%`)
- **금일 행동 패턴 (`today_action_codes`)**: `SKIP_REGIME_OFF` (13개 사이클 모두 RISK-OFF 필터로 인해 신규 진입 보류)
- **상위 모멘텀 리스트 (`leaders_top10`)**: COST, HON, DIS, PG, LLLY, BRK.B, MA, V, WMT, HD
- **분석 코멘트**: `claude_rmp` 에이전트는 시장 전반의 RISK-OFF 국면(`C4: true`)과 방어적 지표 조건에 따라 방어 기제(Risk-Off Filter)를 완벽히 작동시켜 금일 무리한 신규 포지션 진입을 회피하고 현금 자산을 100% 보존(`$10,000.00`)함.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- **`coded_trend` (1. Trend Follower)**: AVGO 종목에서 Take-profit 발동으로 `+84.43 (+4.38%)` 수익 실현. 반면 TLT 추세 이탈로 일부 매도(`+9.60`).
- **`llm_catalyst` (6. News & Catalyst)**: MU 실적 관련 호재 반영으로 Take-profit 체결 (`+108.10, +7.23%`). AAPL 및 NVDA는 손절(-1.47%, -2.37%) 처리.
- **`coded_mean_rev` (2. Mean Reversion)**: JPM 저가 매수 후 손절(-1.93%) 발생, 블록버스터급 변동성 속에서 다수 종목 매매(총 101회 체결로 최고 수준의 마찰 비용 발생).

### 6.2 리스크 거부 및 주문 거절 (Rejections)
- **`ctrl_random` (10. Random Trader)**: 총 3건의 주문 거절 발생 (`Max open positions (5) reached`).
  - `2026-12-14T16:30:41Z` - BUY `PANW` (사유: 최대 오픈 포지션 5개 도달)
  - `2026-12-14T17:01:22Z` - BUY `META` (사유: 최대 오픈 포지션 5개 도달)
  - `2026-12-14T18:03:55Z` - BUY `PLTR` (사유: 최대 오픈 포지션 5개 도달)

### 6.3 마찰 비용 상위 에이전트 (Friction Top 3)
1. **`coded_mean_rev` (2. Mean Reversion)**: 총 마찰비용 `$150.52` (초기 자금 대비 `1.51%`, 총 101회 체결)
2. **`ctrl_random` (10. Random Trader)**: 총 마찰비용 `$134.11` (초기 자금 대비 `1.34%`, 총 93회 체결)
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰비용 `$123.18` (초기 자금 대비 `1.23%`, 총 88회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 모니터링 대상 에이전트 (Circuit Breaker Watch)
- **`llm_macro` (7. Macro & Sector Strategist)**: 누적 수익률 `-6.07%`, MDD `-8.27%`, 서킷 브레이커 버퍼 **`1.76 pp`** 남음.
- **`megacap5_hold` (25. Mega-Cap Top-5 Control)**: 누적 수익률 `-2.76%`, MDD `-8.08%`, 서킷 브레이커 버퍼 **`2.01 pp`** 남음.
- **`coded_mean_rev` (2. Mean Reversion)**: 누적 수익률 `-6.08%`, MDD `-7.81%`, 서킷 브레이커 버퍼 **`2.27 pp`** 남음.

### 7.2 시장 변동성 관전 포인트
- SPY의 700선 지지 여부 및 QQQ 과매도 구간(RSI 41.2)에서의 기술적 반발 매수세 유입 여부 모니터링.
- 방어적 섹터(XLU, XLP) 및 채권(TLT)의 자금 유입 지속성 관찰.
