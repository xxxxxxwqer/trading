# AI Trading Arena 일일 리포트 — Day 18/30 (2026-12-21)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: SPY (+0.51%)가 상승 마감하며 UPTREND 기조를 유지한 반면, QQQ (-0.16%), TLT (-0.47%), GLD (-0.89%) 등 주요 기술주 및 안전자산/원자재는 하락세를 보이며 혼조세(Mixed / Rotational) 국면을 형성했습니다.
- **에이전트 성과 요약**: 총 36개 에이전트 중 35개 에이전트가 `ACTIVE` 상태로 생존 중이며, 1개 에이전트(`2. Mean Reversion`)는 누적 낙폭 제한(-10.0%)에 도달하여 `BLOWN_UP` 상태를 유지하고 있습니다.
- **상위 및 하위 에이전트**: 
  - 1위: `26. Cross-Sectional 5D Short Reversal` (누적 수익률 +6.68%, 일일 +0.74%)
  - 최하위(`BLOWN_UP` 제외): `17. EOD Loser Overnight Reversal` (누적 수익률 -6.12%, 일일 -0.18%)
- **시장 대비 우수성**: 벤치마크 SPY의 일일 수익률(+0.57%, 누적 +3.92%) 대비, SPY를 상징적으로 아웃퍼폼한 에이전트는 1개(`26번`), 랜덤 컨트롤 대비 우수한 성과를 거둔 에이전트는 20개로 집계되었습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 지수 및 자산 동향
- **SPY (Broad Market)**: 종가 731.03 (+0.51% 1D, +4.82% 5D), RSI 64.8, SMA20 대비 +0.28%, SMA50 대비 -1.48%. ORB 범위 내에서 움직였으며 UPTREND 구조를 보였습니다.
- **QQQ (Technology)**: 종가 676.73 (-0.16% 1D, +7.12% 5D), RSI 49.1, SMA20 대비 +0.14%, SMA50 대비 -0.21%. 
- **TLT (Fixed Income)**: 종가 79.97 (-0.47% 1D, -2.90% 5D), RSI 27.4, 금리 강화 기조 속 하락세 지속.
- **GLD (Commodity)**: 종가 331.05 (-0.89% 1D, -1.30% 5D), RSI 24.9.

### 2.2 시장 내부 지표 (Market Internals)
- **Breadth**: SMA50 상단 위치 종목 비율 `39.6%`로 제한적인 참여율 기록.
- **변동성 비율 (RV10/RV60)**: `1.21`로 단기 변동성 우위 국면.
- **상대강도(RS vs SPY) 상위**: ORCL (+9.74), PLTR (+8.34), AMD (+8.25), PANW (+6.53), AVGO (+4.90)
- **상대강도(RS vs SPY) 하위**: LLY (-5.16), NKE (-5.22), HD (-5.53), PFE (-6.09), CRM (-6.31)
- **잔차 Momentum 상위**: DIS (2.6046), HON (2.0866), V (1.8805), BRK.B (1.8691), MA (1.7718)

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | Win Rate (%) | Profit Factor | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,668.08 | +0.74% | +6.68% | +2.76 | 54.5% | 1.93 | ACTIVE |
| 2 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,391.64 | +0.57% | +3.92% | +0.00 | N/A | N/A | ACTIVE |
| 3 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,217.46 | +1.46% | +2.17% | -1.75 | 20.0% | 0.21 | ACTIVE |
| 4 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,168.97 | +0.41% | +1.69% | -2.23 | 50.0% | 0.19 | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | +0.00% | +1.48% | -2.44 | 100.0% | ∞ | ACTIVE |
| 6 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,085.81 | -0.26% | +0.86% | -3.06 | 40.0% | 1.04 | ACTIVE |
| 7 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | +0.00% | +0.35% | -3.57 | 100.0% | ∞ | ACTIVE |
| 8 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,024.01 | +0.00% | +0.24% | -3.68 | 60.0% | 1.11 | ACTIVE |
| 9 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,021.97 | +0.23% | +0.22% | -3.70 | 25.8% | 0.94 | ACTIVE |
| 10 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,012.66 | +0.00% | +0.13% | -3.79 | 50.0% | 4.49 | ACTIVE |
| 11 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,006.62 | +0.93% | +0.07% | -3.85 | 0.0% | 0.00 | ACTIVE |
| 12 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,004.86 | +0.03% | +0.05% | -3.87 | 0.0% | 0.00 | ACTIVE |
| 13 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,001.97 | -0.10% | +0.02% | -3.90 | N/A | N/A | ACTIVE |
| 14 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | +0.00% | +0.00% | -3.92 | N/A | N/A | ACTIVE |
| 15 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | +0.00% | +0.00% | -3.92 | N/A | N/A | ACTIVE |
| 16 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,993.42 | +0.00% | -0.07% | -3.99 | 0.0% | 0.00 | ACTIVE |
| 17 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,989.06 | +0.55% | -0.11% | -4.03 | 38.5% | 0.95 | ACTIVE |
| 18 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,970.81 | +0.14% | -0.29% | -4.21 | 53.1% | 0.83 | ACTIVE |
| 19 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,945.56 | -0.24% | -0.54% | -4.46 | 33.3% | 0.51 | ACTIVE |
| 20 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,933.52 | -0.02% | -0.66% | -4.58 | 0.0% | 0.00 | ACTIVE |
| 21 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,920.99 | +0.84% | -0.79% | -4.71 | 38.5% | 0.81 | ACTIVE |
| 22 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,888.50 | +0.07% | -1.11% | -5.03 | 54.5% | 0.70 | ACTIVE |
| 23 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,873.86 | -0.05% | -1.26% | -5.18 | 26.5% | 0.55 | ACTIVE |
| 24 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,805.97 | -0.19% | -1.94% | -5.86 | 20.0% | 0.16 | ACTIVE |
| 25 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,794.09 | -0.42% | -2.06% | -5.98 | 0.0% | 0.00 | ACTIVE |
| 26 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,783.43 | -0.12% | -2.17% | -6.09 | 0.0% | 0.00 | ACTIVE |
| 27 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,780.48 | +0.11% | -2.20% | -6.12 | 20.0% | 0.01 | ACTIVE |
| 28 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,775.55 | +0.00% | -2.24% | -6.16 | 31.6% | 0.33 | ACTIVE |
| 29 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,775.49 | +0.55% | -2.25% | -6.17 | 28.6% | 0.09 | ACTIVE |
| 30 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,726.90 | +0.06% | -2.73% | -6.65 | 15.8% | 0.46 | ACTIVE |
| 31 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,686.50 | +0.00% | -3.14% | -7.06 | 0.0% | 0.00 | ACTIVE |
| 32 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,615.89 | -0.75% | -3.84% | -7.76 | 0.0% | 0.00 | ACTIVE |
| 33 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,607.44 | +0.71% | -3.93% | -7.85 | 11.1% | 0.04 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,553.04 | +0.66% | -4.47% | -8.39 | 7.7% | 0.09 | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,388.48 | -0.18% | -6.12% | -10.04 | 31.2% | 0.30 | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | +0.00% | -8.51% | -12.43 | 31.6% | 0.32 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | +0.14% | -0.83% | -0.29% | 971 | 49.46 |
| Gemini Flash LLM (4) | 4 | +0.10% | -1.69% | -1.57% | 103 | 28.52 |
| 공시 스타일 학습 (2) | 2 | -0.34% | -3.29% | -3.29% | 68 | 52.37 |
| SPY / 랜덤 / 대조군 (3) | 3 | +0.78% | +1.07% | +0.07% | 143 | 68.94 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1` (C4 플래그 활성화, C1~C3 비활성화)
- **슬롯 및 자금 활용**: 오픈 포지션 슬롯 `0개`, 사용 자금 `$0.0` (Heat Cap: `$350.0`, 3.5%)
- **평균 R 및 청산 건수**: 평균 R `N/A`, 청산 건수 `0건`
- **상위 모멘텀 리더 (Top 10)**: DIS (2.6046), HON (2.0866), V (1.8805), BRK.B (1.8691), MA (1.7718), PG (1.6272), GE (1.4206), MCD (1.1987), LMT (0.9125), TMO (0.7430)
- **행동 코드 이력**: `SKIP_REGIME_OFF` (13사이클 전량 대기)
- **가설 검증 진단**: 당일 레짐 조건부 필터에 의해 신규 진입이 차단(`SKIP_REGIME_OFF`)되어 리스크 노출 없이 자금을 보존했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- `1. Trend Follower`: AVGO 매도 체결로 +$87.37 (+4.49%) 실현 이익 기록.
- `4. Sector ETF Rotation`: XLK 매도로 +$81.19 (+4.12%) 실현 이익 기록.
- `7. Macro & Sector Strategist`: META 매도로 +$58.97 (+4.19%) 실현 이익 기록.

### 6.2 리스크 거부 (Rejections)
- `10. Random Trader (Luck Control)`: 2026-12-21T20:02:58Z에 UNP 매수 시도가 `Max open positions (5) reached` 사유로 1건 거부됨. (총 누적 거부 30건)

### 6.3 마찰 비용 상위 에이전트 (Friction Top 3)
1. `10. Random Trader (Luck Control)`: 총 마찰 비용 `$189.57` (초기 자금의 1.90%, 총 134회 체결)
2. `4. Sector ETF Rotation`: 총 마찰 비용 `$178.83` (초기 자금의 1.79%, 총 128회 체결)
3. `2. Mean Reversion (RSI / Bollinger)`: 총 마찰 비용 `$169.90` (초기 자금의 1.70%, 총 114회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 모니터링 대상 에이전트 및 리스크 지표
- **서킷 브레이커 근접 에이전트**: `2. Mean Reversion` (BLOWN_UP 상태, 누적 낙폭 -10.13%, 버퍼 -0.13 pp), `7. Macro & Sector Strategist` (버퍼 3.32 pp), `17. EOD Loser Overnight Reversal` (버퍼 3.78 pp). 해당 에이전트들의 추가 변동성을 면밀히 관찰합니다.
- **포지션 집중도 점검**: 대다수 에이전트가 20% 내외의 균등 혹은 변동성 가중 비중으로 포지션을 유지하고 있는지 모니터링합니다.

### 7.2 시장 관전 포인트
- **매크로 레짐 지속성**: SPY의 UPTREND 기조 유지 여부와 QQQ 및 성장주 섹터의 반등 여부를 주시합니다.
- **금리 및 원자재 동향**: TLT(채권) 및 GLD(금)의 하락세가 전체 자산 배분형 에이전트(`risk_parity_3`, `min_variance_etf` 등)의 미실현 손익에 미치는 영향을 추적합니다.
