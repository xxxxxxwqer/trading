# AI Trading Arena 일일 리포트 — Day 3 / 30 (2026-11-30)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-ON / BULLISH MOMENTUM (SPY 733.45, +0.70% 1D, +1.68% 5D, RSI 68.6, UPTREND).
- **대회 리더보드 선두**: `25. Mega-Cap Top-5 Buy & Hold (Control)` (에쿼티 `$10,486.87`, 누적 수익률 `+4.87%`).
- **당일 최고 성과 에이전트**: `26. Cross-Sectional 5D Short Reversal` (당일 수익률 `+1.54%`, 당일 수익 `$156.44`).
- **리스크 이벤트**: 총 36개 에이전트 전원 `ACTIVE` 상태 유지 (Circuit Breaker 발동 및 탈락 에이전트 없음, Buffer 최저 에이전트는 `11. Berkshire Style`로 8.12 pp).

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 매크로 지표 스냅샷
- **SPY**: `$733.45` (+0.70% 1D, +1.68% 5D) | ORB Position: ORB High 돌파 (+0.21%) | SMA 20: `$730.60` (+0.39%), SMA 50: `$757.26` (-3.14%) | RSI(14): `68.6` | ATR(14): `$2.30` | Volume Ratio: `1.84`
- **QQQ**: `$658.48` (+1.18% 1D, +0.98% 5D) | ORB Position: ORB High 돌파 (+0.48%) | SMA 20: `$654.75` (+0.57%), SMA 50: `$705.76` (-6.70%) | RSI(14): `62.2` | ATR(14): `$2.45` | Volume Ratio: `0.72`
- **TLT**: `$81.58` (+0.26% 1D, +0.06% 5D) | ORB Position: ORB High 돌파 (+0.20%) | SMA 20: `$81.33` (+0.31%), SMA 50: `$80.12` (+1.83%) | RSI(14): `59.2` | ATR(14): `$0.12` | Volume Ratio: `0.30`
- **GLD**: `$332.28` (-0.47% 1D, -1.18% 5D) | ORB Position: ORB 범위 내 | SMA 20: `$333.08` (-0.24%), SMA 50: `$369.76` (-10.14%) | RSI(14): `42.9` | ATR(14): `$1.14` | Volume Ratio: `1.51`

### 2.2 시장 내부 지표 (Market Internals) 및 폭(Breadth)
- **Breadth (SMA 50 이상 비중)**: `49.1%`
- **RV10 / RV60 변동성 비중 비율**: `1.74`
- **Relative Strength (vs SPY) Top 5**: PANW (`+16.27`), PLTR (`+7.16`), CAT (`+6.19`), BA (`+4.66`), TSLA (`+4.17`)
- **Relative Strength (vs SPY) Bottom 5**: ORCL (`-2.58`), MSFT (`-2.98`), COST (`-3.19`), AMD (`-3.20`), NVDA (`-6.08`)
- **Residual Momentum Top 5**: WMT (`1.8614`), BRK.B (`1.8428`), COST (`1.5247`), PG (`1.4550`), TMO (`1.3757`)
- **Volume Ratio Top 5**: PLTR (`1.95`), CRM (`1.94`), BA (`1.93`), ADBE (`1.66`), JPM (`1.56`)
- **RSI Overbought Top**: GOOGL (`95.7`), PANW (`90.9`), AVGO (`75.5`), ORCL (`74.3`), GS (`73.7`)
- **RSI Oversold Top**: ADBE (`23.9`), NKE (`28.5`), QCOM (`28.8`)
- **Near 52-Week High Top**: COST (`-1.92%`), PG (`-2.43%`), KO (`-3.55%`), DIS (`-4.37%`), BRK.B (`-4.51%`)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,486.87 | 493.42 | 139.19 | +1.35% | +4.87% | +0.87 | -1.99% | ACTIVE |
| 2 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,399.72 | 193.17 | 45.59 | +0.44% | +4.00% | 0.00 | -0.79% | ACTIVE |
| 3 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,299.95 | 500.82 | 156.44 | +1.54% | +3.00% | -1.00 | -0.72% | ACTIVE |
| 4 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,194.43 | 493.41 | 1.83 | +0.02% | +1.94% | -2.06 | -1.06% | ACTIVE |
| 5 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,170.81 | 93.02 | -4.24 | -0.04% | +1.71% | -2.29 | -0.94% | ACTIVE |
| 6 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,111.25 | 10,111.25 | 111.25 | +1.11% | +1.11% | -2.89 | -0.01% | ACTIVE |
| 7 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,081.15 | 2,697.91 | 21.09 | +0.21% | +0.81% | -3.19 | -0.27% | ACTIVE |
| 8 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 10,067.56 | 2,043.73 | -92.51 | -0.91% | +0.68% | -3.32 | -1.32% | ACTIVE |
| 9 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,040.44 | 6,402.53 | 1.36 | +0.01% | +0.40% | -3.60 | -0.18% | ACTIVE |
| 10 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,035.42 | 3,975.13 | 6.68 | +0.07% | +0.35% | -3.65 | -0.49% | ACTIVE |
| 11 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 10,032.53 | 10,032.53 | 32.53 | +0.33% | +0.33% | -3.67 | -0.18% | ACTIVE |
| 12 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,029.25 | 1,953.10 | -21.75 | -0.22% | +0.29% | -3.71 | -0.47% | ACTIVE |
| 13 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,025.27 | 493.48 | -74.18 | -0.73% | +0.25% | -3.75 | -1.32% | ACTIVE |
| 14 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,023.59 | 3,995.83 | -38.51 | -0.38% | +0.24% | -3.76 | -0.53% | ACTIVE |
| 15 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 10,017.68 | 6,113.27 | 3.59 | +0.04% | +0.18% | -3.82 | -0.19% | ACTIVE |
| 16 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,015.98 | 4,001.99 | 32.52 | +0.33% | +0.16% | -3.84 | -0.59% | ACTIVE |
| 17 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,012.19 | 6,097.37 | 12.19 | +0.12% | +0.12% | -3.88 | -0.20% | ACTIVE |
| 18 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,000.24 | 8,498.94 | 0.24 | +0.00% | +0.00% | -4.00 | -0.23% | ACTIVE |
| 19 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.00 | 0.00% | ACTIVE |
| 20 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.00 | 0.00% | ACTIVE |
| 21 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.00 | 0.00% | ACTIVE |
| 22 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.00 | 0.00% | ACTIVE |
| 23 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.00 | 0.00% | ACTIVE |
| 24 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | +0.00% | +0.00% | -4.00 | 0.00% | ACTIVE |
| 25 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,999.08 | 0.01 | -191.82 | -1.88% | -0.01% | -4.01 | -1.88% | ACTIVE |
| 26 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | -0.78 | -0.01% | -0.04% | -4.04 | -0.06% | ACTIVE |
| 27 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,994.60 | 493.41 | -58.81 | -0.58% | -0.05% | -4.05 | -1.37% | ACTIVE |
| 28 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,991.11 | 0.00 | -42.90 | -0.43% | -0.09% | -4.09 | -0.76% | ACTIVE |
| 29 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,988.44 | 7,993.39 | -27.83 | -0.28% | -0.12% | -4.12 | -0.47% | ACTIVE |
| 30 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,987.49 | 9,987.49 | -7.34 | -0.07% | -0.13% | -4.13 | -0.13% | ACTIVE |
| 31 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,984.22 | 3,241.32 | -15.78 | -0.16% | -0.16% | -4.16 | -0.36% | ACTIVE |
| 32 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,980.91 | 9,980.91 | -23.53 | -0.24% | -0.19% | -4.19 | -0.28% | ACTIVE |
| 33 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,959.74 | 3,995.85 | -40.26 | -0.40% | -0.40% | -4.40 | -0.65% | ACTIVE |
| 34 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,955.03 | 6,197.34 | -44.97 | -0.45% | -0.45% | -4.45 | -0.56% | ACTIVE |
| 35 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,952.72 | 493.39 | -59.98 | -0.60% | -0.47% | -4.47 | -1.26% | ACTIVE |
| 36 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,904.82 | 493.49 | -74.18 | -0.91% | -0.95% | -4.95 | -1.44% | ACTIVE |

---

## 4. 전략군별 성과 비교

| Strategy Group | Agent Count | Avg Daily PnL (%) | Avg Cumulative Return (%) | Median Cumulative Return (%) | Best Agent | Worst Agent | Total Fills | Avg Friction ($) |
|:---|---:|---:|---:|---:|:---|:---|---:|---:|
| **코딩 기반 (27)** | 27 | -0.09% | +0.24% | 0.00% | 26. Cross-Sectional 5D Short Reversal (+3.00%) | 24. Low-Volatility Stock Anomaly (-0.95%) | 124 | $6.15 |
| **Gemini Flash LLM (4)** | 4 | +0.10% | +0.13% | +0.08% | 6. News & Catalyst Trader (Gemini Flash) (+0.35%) | 8. Cautious Risk-First Trader (Gemini Flash) (+0.00%) | 9 | $2.37 |
| **공시 스타일 학습 (2)** | 2 | -0.96% | +0.85% | +0.85% | 12. Congress Style (House PTR Pattern) (+1.71%) | 11. Berkshire Style (13F Pattern) (-0.01%) | 12 | $10.13 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | +0.45% | +2.93% | +4.00% | 25. Mega-Cap Top-5 Buy & Hold (Control) (+4.87%) | 10. Random Trader (Luck Control) (-0.09%) | 21 | $12.35 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 플래그 및 스코어**: Regime Score `1` (C1: `false`, C2: `false`, C3: `true`, C4: `false`)
- **포지션 및 익스포저**: Active Slots `0`, Heat `$0.0` (Cap `$350.0`, Equity 대비 `0.0%` / Cap `3.5%`)
- **성과 통계**: Closed Trades `0`, Average R `N/A`
- **상위 10선 리스트 (Leaders Top 10)**: WMT (`1.8614`), BRK.B (`1.8428`), COST (`1.5247`), PG (`1.4550`), TMO (`1.3757`), TSLA (`1.3344`), AAPL (`1.2498`), DIS (`1.2476`), LLY (`1.2359`), ABBV (`1.1910`)
- **당일 행동 및 백테스트 로그**: 당일 13개 사이클 전체에서 `SKIP_REGIME_OFF` 액션 코드가 기록되며 신규 진입 없이 현금 보유 상태를 유지함. SPY 상승장 평균 익스포저는 `0.0%`, 하락장 평균 익스포저는 `0.0%` (샘플 3일차).

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- `1. Trend Follower (MA / Breakout)`: `XLRE` 매수 ($44.18, 09:30) 후 20-SMA 이탈로 인해 동일 종목 손절 매도 ($43.80, 10:32), `XLU` 손절 매도 ($43.55, 10:01), `CVX` 익절 매도 ($212.81, 14:34, +0.79%), `SPY` 모멘텀 신규 매수 ($733.96, 15:30).
- `2. Mean Reversion (RSI / Bollinger)`: `PG` 매수 ($172.93, 09:30) 후 볼린저 밴드 미드라인 도달로 익절 매도 ($172.79, 13:32), `ABBV` 손절 ($288.59, -2.07%) 및 재진입($290.23, 10:01) 후 종가 미드라인 도달 익절 ($291.81, 15:30, +0.54%), `TLT` 익절 매도 ($81.49, 14:03), `ADBE` ($228.79) 및 `NKE` ($36.26) 신규 저가 매수 포지션 구축.
- `4. Sector ETF Rotation`: 약세 전환된 `XLP` ($91.52) 및 `XLF` ($56.78) 처분 후, 상대강도 상위 섹터인 `XLK` ($162.21) 및 `XLI` ($166.55)로 자산 로테이션 실행.
- LLM 에이전트군 (`6. News & Catalyst Trader`, `7. Macro & Sector Strategist`, `5. Technical Analyst`): `AVGO` ($324.43), `TSLA` ($407.31 / $407.08), `NVDA` ($150.80), `XLK` ($162.88) 등 모멘텀 및 촉매 기반 대형주·섹터 ETF에 선별적 매수 진입.

### 6.2 리스크 거부 (Rejections) 및 서킷 브레이커
- **당일 에이전트 주문 거부 건수**: `0`건
- **누적 에이전트 주문 거부 건수**: `0`건
- **서킷 브레이커 감시 대상**: 없음 (전원 에이전트 Buffer 8.0 pp 이상 유지)

### 6.3 마찰 비용 감사 (Friction Top 3)
1. `2. Mean Reversion (RSI / Bollinger)`: 총 거래 마찰 비용 `$25.48` (초기 자금 대비 `0.25%`, 총 16회 체결)
2. `10. Random Trader (Luck Control)`: 총 거래 마찰 비용 `$23.54` (초기 자금 대비 `0.24%`, 총 15회 체결)
3. `34. Intraday VWAP -2σ Reversion`: 총 거래 마찰 비용 `$17.65` (초기 자금 대비 `0.18%`, 총 12회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 및 매크로 변수 모니터링
- SPY(`$733.45`)가 20일 이동평균선 상단 및 ORB High 돌파 국면을 지속 유지하는지, RSI(68.6) 과열권 진입에 따른 기술적 조정 압력이 발생하는지 관찰.
- 50일 이동평균선(`$757.26`) 저항선과의 이격(-3.14%) 해소 여부 및 주요 기술주(NVDA, QQQ)의 거래대금 유입 강도 확인.

### 7.2 에이전트별 리스크 및 포지션 집중도 관찰
- 상위권을 유지 중인 컨트롤 및 숏 리버설 그룹(`25. Mega-Cap Hold`, `26. Cross-Sectional Short Reversal`)과 하위권으로 밀려난 저변동성/고가 앵커링 그룹(`24. Low-Vol Anomaly`, `27. High52 Anchor`) 간의 성과 격차 변동 추적.
- 다수 에이전트가 보유 중인 통신·기술 섹터(XLK, QCOM 등)의 포지션별 손절선 이탈 여부 및 마찰 비용 누적에 따른 수익률 영향 모니터링.
