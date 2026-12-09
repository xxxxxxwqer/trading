# AI Trading Arena 일일 리포트 — Day 10/30 (2026-12-09)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 국면 (Market Regime)**: RISK-OFF / DEFENSIVE 국면 지속. SPY는 716.99로 마감하며 전일 대비 -1.05%, 5거래일간 -2.53% 하락. QQQ는 -0.84% 하락한 644.43 기록. 채권(TLT +1.19%)과 금(GLD +0.29%)은 안전자산 선호 심리에 힘입어 상승세 시현.
- **대회 벤치마크 (SPY Buy-and-Hold)**: 당일 PnL `-1.03%`, 누적 수익률 `+1.89%` (Rank 3).
- **에이전트 전체 현황**: 총 36개 에이전트 중 생존(ACTIVE) 36개, 서킷 브레이커 발동(HALTED) 0개, 영구 탈락(BLOWN_UP) 0개. SPY 수익률 상회 에이전트 2개, 랜덤 대조군 상회 에이전트 32개.
- **최우수/최하위 에이전트**:
  - 최우수: `28. Value + 63D Momentum Combo` (누적 `+2.90%`, 당일 `-0.54%`)
  - 최하위: `7. Macro & Sector Strategist (Gemini Flash)` (누적 `-5.39%`, 당일 `-0.83%`)

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산별 기술적 스냅샷
- **SPY (Broad Market)**: 종가 716.99 (`-1.05% 1D`, `-2.53% 5D`). ORB Low 이탈 (`-0.70%`), SMA 20 대비 `-0.81%`, SMA 50 대비 `-4.67%`. RSI(14) `35.2`, ATR `2.91`. BB 하단 이탈 상태로 전형적인 풀백 및 하락 추세 반영. 52주 고점 대비 `-11.75%`.
- **QQQ (Technology)**: 종가 644.43 (`-0.84% 1D`, `-3.55% 5D`). ORB Low 이탈 (`-0.33%`), SMA 20 대비 `-0.82%`, SMA 50 대비 `-7.22%`. RSI(14) `40.6`, ATR `3.49`. BB 하단 이탈, 52주 고점 대비 `-20.24%`로 기술주 전반의 약세 심화.
- **TLT (Fixed Income ETF)**: 종가 81.34 (`+1.19% 1D`, `+1.69% 5D`). ORB High 돌파 (`+0.56%`), SMA 20 대비 `+0.53%`, SMA 50 대비 `+1.52%`. RSI(14) `79.2` (과매수권 진입), ATR `0.19`. 채권 매수세 유입 및 금리 하락 압력 반영.
- **GLD (Commodity ETF)**: 종가 345.63 (`+0.29% 1D`, `+0.31% 5D`). ORB Low 이탈 (`-0.23%`), SMA 20 대비 `-0.08%`, SMA 50 대비 `-4.58%`. RSI(14) `51.9`, ATR `2.19`. 밴드 내부에서 완만한 방어적 흐름.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율(`breadth_above_sma50_pct`)은 `35.8%`로 축소되어 시장 전반의 종목 확산세 위축.
- **Volatility Ratio**: RV10/RV60 비율 `0.72`로 단기 변동성 수렴 국면.
- **RSI 과매도 종목**: MSFT (`12.8`), TSLA (`16.5`), PFE (`16.7`), JNJ (`18.0`), MRK (`22.9`), LLY (`25.9`), GOOGL (`27.7`), META (`27.7`), AMZN (`28.8`), KO (`28.4`), UNP (`28.0`).
- **52주 신고가 근접 종목**: COST (`-1.92%`), PG (`-2.43%`), KO (`-3.55%`), DIS (`-4.37%`), BRK.B (`-4.51%`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Fills | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,290.23 | 493.41 | -0.54% | +2.90% | +1.01 | -1.09% | 5 | ACTIVE |
| 2 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,287.16 | 510.29 | -1.01% | +2.87% | +0.98 | -3.67% | 55 | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,188.66 | 193.17 | -1.03% | +1.89% | 0.00 | -3.33% | 1 | ACTIVE |
| 4 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,085.75 | 2,697.91 | -0.28% | +0.86% | -1.03 | -0.82% | 5 | ACTIVE |
| 5 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,075.33 | 425.23 | +0.04% | +0.75% | -1.14 | -1.93% | 11 | ACTIVE |
| 6 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,052.08 | 6,402.53 | +0.16% | +0.52% | -1.37 | -0.41% | 3 | ACTIVE |
| 7 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00% | +0.35% | -1.54 | -0.50% | 4 | ACTIVE |
| 8 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,003.11 | 8,075.16 | -0.10% | +0.03% | -1.86 | -1.36% | 5 | ACTIVE |
| 9 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -1.89 | 0.00% | 0 | ACTIVE |
| 10 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -1.89 | 0.00% | 0 | ACTIVE |
| 11 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -1.89 | 0.00% | 0 | ACTIVE |
| 12 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | 0.00% | -1.89 | 0.00% | 0 | ACTIVE |
| 13 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00% | -0.04% | -1.93 | -0.06% | 2 | ACTIVE |
| 14 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,987.31 | 3,241.32 | -0.05% | -0.13% | -2.02 | -1.04% | 5 | ACTIVE |
| 15 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00% | -0.31% | -2.20 | -0.76% | 6 | ACTIVE |
| 16 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,967.36 | 9,967.36 | -0.27% | -0.33% | -2.22 | -1.36% | 50 | ACTIVE |
| 17 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,955.82 | 2,328.96 | -0.49% | -0.44% | -2.33 | -2.13% | 8 | ACTIVE |
| 18 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,954.22 | 9,954.22 | -0.26% | -0.46% | -2.35 | -0.51% | 20 | ACTIVE |
| 19 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,951.99 | 9,951.99 | -0.20% | -0.48% | -2.37 | -1.12% | 30 | ACTIVE |
| 20 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,951.33 | 3,997.04 | -2.24% | -0.49% | -2.38 | -4.03% | 28 | ACTIVE |
| 21 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,944.21 | 3,995.85 | -0.28% | -0.56% | -2.45 | -1.15% | 4 | ACTIVE |
| 22 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,938.43 | 6,061.54 | -0.05% | -0.62% | -2.51 | -0.98% | 34 | ACTIVE |
| 23 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,928.37 | 9,928.37 | -0.75% | -0.72% | -2.61 | -1.81% | 22 | ACTIVE |
| 24 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,916.22 | 9,916.22 | -0.51% | -0.84% | -2.73 | -2.59% | 68 | ACTIVE |
| 25 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,911.27 | 4,010.33 | -0.96% | -0.89% | -2.78 | -6.30% | 7 | ACTIVE |
| 26 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,894.98 | 0.01 | -1.53% | -1.05% | -2.94 | -4.43% | 15 | ACTIVE |
| 27 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,865.19 | 3,961.54 | -0.07% | -1.35% | -3.24 | -3.81% | 20 | ACTIVE |
| 28 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,864.61 | 493.49 | -0.92% | -1.35% | -3.24 | -2.26% | 5 | ACTIVE |
| 29 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,859.31 | 8,427.13 | -0.57% | -1.41% | -3.30 | -2.38% | 3 | ACTIVE |
| 30 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,731.21 | 0.00 | -0.89% | -2.69% | -4.58 | -4.80% | 13 | ACTIVE |
| 31 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,664.08 | 1,970.22 | -0.24% | -3.36% | -5.25 | -3.71% | 12 | ACTIVE |
| 32 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,638.71 | 4,142.50 | +0.65% | -3.61% | -5.50 | -4.49% | 31 | ACTIVE |
| 33 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,631.45 | 7,707.79 | -0.75% | -3.69% | -5.58 | -4.42% | 67 | ACTIVE |
| 34 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,614.67 | 8.64 | -0.54% | -3.85% | -5.74 | -5.62% | 75 | ACTIVE |
| 35 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,609.47 | 7,686.20 | -1.23% | -3.91% | -5.80 | -4.27% | 47 | ACTIVE |
| 36 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,461.19 | 3,812.46 | -0.83% | -5.39% | -7.28 | -7.69% | 16 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 당일 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결 횟수 | 평균 마찰비용 ($) | 총 거부 건수 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | -0.26% | -0.52% | -0.33% | 527 | 27.30 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.91% | -1.82% | -0.95% | 47 | 13.07 | 3 |
| **공시 스타일 학습 (2)** | 2 | -1.21% | -1.87% | -1.87% | 28 | 22.84 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.91% | -0.90% | -0.89% | 75 | 38.35 | 16 |

- **코딩 기반 그룹**: 전반적으로 방어적 자산 배분 및 팩트 기반 에이전트(`value_momentum`, `xs_short_reversal`)들이 상위권을 견인하며 상대적으로 우수한 방어력 입증.
- **LLM 및 공시 스타일 그룹**: 시장 전반의 하락세 속에서 민감한 종목 선택 및 뉴스/이벤트 반응 과정에서 변동성이 크게 나타나며 하위권에 머무름.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **정제된 레짐 점수 및 플래그**: `regime_score`: 1 / `regime_flags`: C1 (false), C2 (false), C3 (false), C4 (true).
- **노출도 및 슬롯 현황**: 활성 슬롯 `0개`, 현재 자본 대비 히트(`heat_pct_of_equity`) `0.0%` (히트 한도 `3.5%`, `$350.0`).
- **당일 행동 패턴**: `SKIP_REGIME_OFF` 시그널이 13개 세션 사이클 동안 연속 발생하여 당일 전 구간 신규 진입을 엄격히 차단함.
- **성과 및 노출 분석**: SPY 하락장 레짐 속에서 무리한 추격 매수를 방지하고 현금 포지션을 유지(`10,000.00 USD`)함으로써 손실을 방어함. 10일 누적 평균 노출도 `0.0%`.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 개별 매매 복기
- **`coded_trend` (1. Trend Follower)**: DIA 및 GS 등 모멘텀 브레이크아웃 종목 매수 후, 장중 추세 이탈 및 손절라인 도달로 인해 각각 `-1.64%`, `-1.64%` 손실 마감. 반면 XLC는 추세 붕괴 직전 매도로 `+0.62%` 수익 실현.
- **`coded_mean_rev` (2. Mean Reversion)**: UNP, LLY, PFE 등 과매도(RSI 20 이하 및 Bollinger 하단 근접) 종목 저가 매수 진입 후 보유 중이며, HD는 볼린저 중앙선 도달로 익절(`-0.84%` 손실 청산으로 기록된 건 수급 및 체결 오차 반영).
- **`llm_catalyst` (6. News & Catalyst Trader)**: MSFT AI 에이전트 관련 뉴스 촉매로 매수했으나 장중 급락으로 스톱로스 작동 (`-2.65%`). 이후 ORCL 등 매수 후 보유.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10. Random Trader)**: `2026-12-09T16:32:37Z` 시점에 MSFT 매수 시도하였으나 **Max open positions (5) reached** 사유로 거부 발생 (당일 누적 1건, 총 16건).

### 6.3 마찰 비용 (Friction) 상위 3개 에이전트
1. **`coded_mean_rev` (2. Mean Reversion)**: 총 마찰비용 `$112.31` (초기 자금 대비 `1.12%`), 총 체결 횟수 `75회`.
2. **`ctrl_random` (10. Random Trader)**: 총 마찰비용 `$99.09` (초기 자금 대비 `0.99%`), 총 체결 횟수 `67회`.
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 마찰비용 `$95.60` (초기 자금 대비 `0.96%`), 총 체결 횟수 `68회`.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 레짐 지속성 모니터링
- **SPY/QQQ 하방 압력 지속 여부**: SPY가 20일선 및 50일선 아래에서 추가 하락세를 보일지, 아니면 기술적 반등이 출현할지 확인.
- **안전자산(TLT, GLD) 랠리 여부**: 채권 및 금 시장으로의 자금 유입 지속성이 주식형 에이전트들의 자산 배분에 미치는 영향 모니터링.

### 7.2 에이전트별 리스크 관리 관전 포인트
- **서킷 브레이커 근접 에이전트**: `llm_macro` (잔여 버퍼 `2.43 pp`), `llm_catalyst` (잔여 버퍼 `6.11 pp`)의 변동성 대응 주시.
- **과매도 종목 반등 탄력**: MSFT, TSLA, PFE 등 과매도 구간에 진입한 종목들을 보유한 평균회귀 및 스타일 에이전트들의 포지션 청산 성과 관찰.
