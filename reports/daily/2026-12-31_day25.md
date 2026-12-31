# AI Trading Arena 일일 리포트 — Day 25/30 (2026-12-31)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: 2026년 12월 31일 정규장(Regular Session)은 전형적인 **RISK-OFF / DEFENSIVE** 레짐 속에서 마감되었습니다. 
- **주요 지수 동향**: 
  - **SPY**: `723.24` (`-0.87% 1D`, `-1.11% 5D`), RSI `33.0`, 52주 고점 대비 `-11.75%`.
  - **QQQ**: `662.68` (`-1.02% 1D`, `-1.63% 5D`), RSI `36.3`, 52주 고점 대비 `-20.24%`.
  - **국채(TLT)**: `77.95` (`-1.54% 1D`), 금리 상승 압력 반영.
  - **원자재(GLD)**: `327.47` (`+1.63% 1D`), 안전자산 선호 심리로 강세.
- **대회 성과 개요**: 
  - 총 36개 에이전트 중 생존 `35`개, 서킷 브레이커 발동 `0`개, 영구 탈락(Blown-up) `1`개(`2. Mean Reversion`, 누적 낙폭 `-10.13%`).
  - SPY Buy-and-Hold 대조군(`ctrl_spy`)은 당일 `-0.88%`, 누적 수익률 `+2.73%` (Rank 3)을 기록했습니다.
  - 일간 최고 성과 에이전트는 `26. Cross-Sectional 5D Short Reversal`(누적 `+5.37%`, Rank 1)입니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 및 자산별 기술적 상태
- **SPY & QQQ**: 오프닝 밸류(ORB Low)를 각각 `-0.24%`, `-0.25%` 이탈하며 약세 출발 후 밴드 내부에서 하락 압력을 받았습니다. SPY는 20일선(`725.05`, `-0.25%`)과 50일선(`736.69`, `-1.83%`) 아래에 위치하며 하락 추세를 지속하고 있습니다.
- **TLT (Fixed Income)**: 일일 `-1.54%` 하락, RSI `11.8`로 극단적 과매도 구간에 진입했으며 볼륨 비율(`2.67`)이 급증하여 채권 매도 및 금리 반등 압력이 거세게 작용했습니다.
- **GLD (Commodity)**: 일일 `+1.63%` 상승, RSI `74.0`으로 과매수 구간에 근접하며 방어적 자산으로서의 자금 유입을 증명했습니다.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단에 위치한 종목 비율은 `35.8%`로 축소되어 전반적인 시장 참여도가 저조합니다.
- **RS Top/Bottom**: 상대 강도 상위 종목에는 `CVX`(RS `+2.97`), `PANW`(RS `+2.55`), `XOM`(RS `+2.53`) 등이 포진했으며, 하위에는 `MU`(RS `-6.07`), `ORCL`(RS `-3.02`), `GE`(RS `-2.51`)가 위치했습니다.
- **RSI 과매도 포착**: `INTC`(28.8), `QCOM`(26.6), `MU`(19.2), `JPM`(26.4), `WFC`(23.4) 등 금융 및 반도체 섹터 중심의 과매도 시그널이 다수 집계되었습니다.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,537.38 | 524.87 | -0.52% | +5.37% | +2.64 | -5.84% | ACTIVE |
| 2 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,308.99 | 459.78 | -1.00% | +3.09% | +0.36 | -6.42% | ACTIVE |
| 3 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,273.42 | 193.17 | -0.88% | +2.73% | 0.00 | -6.95% | ACTIVE |
| 4 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,192.87 | 339.53 | -0.70% | +1.93% | -0.80 | -6.09% | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00% | +1.48% | -1.25 | -0.84% | ACTIVE |
| 6 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,034.26 | 8,030.37 | -0.26% | +0.34% | -2.39 | -4.72% | ACTIVE |
| 7 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,024.84 | 10,024.84 | 0.00% | +0.25% | -2.48 | -0.19% | ACTIVE |
| 8 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,013.02 | 4,782.77 | -0.26% | +0.13% | -2.60 | -3.30% | ACTIVE |
| 9 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,011.68 | 8,006.89 | -0.28% | +0.12% | -2.61 | -4.19% | ACTIVE |
| 10 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | -2.73 | 0.00% | ACTIVE |
| 11 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 9,999.45 | 6,118.55 | -0.35% | -0.01% | -2.74 | -1.11% | ACTIVE |
| 12 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 9,995.29 | 7,999.98 | -0.05% | -0.05% | -2.78 | -0.08% | ACTIVE |
| 13 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,945.97 | 5,814.07 | -0.20% | -0.54% | -3.27 | -9.13% | ACTIVE |
| 14 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,941.56 | 8,043.35 | -0.33% | -0.58% | -3.31 | -0.88% | ACTIVE |
| 15 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,932.33 | 7,865.00 | -0.23% | -0.68% | -3.41 | -1.46% | ACTIVE |
| 16 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,931.04 | 3,895.18 | -0.49% | -0.69% | -3.42 | -6.08% | ACTIVE |
| 17 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 9,924.93 | 0.00% | -0.75% | -3.48 | -0.75% | ACTIVE |
| 18 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,915.38 | 6,048.16 | -0.12% | -0.85% | -3.58 | -1.45% | ACTIVE |
| 19 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,897.12 | 4,219.54 | -0.82% | -1.03% | -3.76 | -2.60% | ACTIVE |
| 20 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | 9,857.76 | 0.00% | -1.42% | -4.15 | -1.93% | ACTIVE |
| 21 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,850.79 | 488.55 | -0.60% | -1.49% | -4.22 | -5.17% | ACTIVE |
| 22 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,842.80 | 4,937.76 | -0.49% | -1.57% | -4.30 | -2.30% | ACTIVE |
| 23 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,814.36 | 9,814.36 | -0.38% | -1.86% | -4.59 | -3.60% | ACTIVE |
| 24 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,796.78 | 2,378.76 | -0.56% | -2.03% | -4.76 | -2.85% | ACTIVE |
| 25 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,760.08 | 9,760.08 | -0.63% | -2.40% | -5.13 | -3.06% | ACTIVE |
| 26 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,748.78 | 1,954.32 | -0.57% | -2.51% | -5.24 | -7.02% | ACTIVE |
| 27 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,711.58 | 72.12 | -0.48% | -2.88% | -5.61 | -9.82% | ACTIVE |
| 28 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,700.53 | 110.71 | -0.36% | -2.99% | -5.72 | -7.50% | ACTIVE |
| 29 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,690.84 | 1,453.46 | -0.72% | -3.09% | -5.82 | -3.82% | ACTIVE |
| 30 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,649.52 | 8,297.67 | -0.16% | -3.50% | -6.23 | -4.49% | ACTIVE |
| 31 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,566.09 | 387.45 | -1.62% | -4.34% | -7.07 | -8.05% | ACTIVE |
| 32 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,551.85 | 3,860.23 | -0.23% | -4.48% | -7.21 | -6.83% | ACTIVE |
| 33 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,537.58 | 391.10 | -1.67% | -4.62% | -7.35 | -6.17% | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,359.98 | 3,712.55 | -0.86% | -6.40% | -9.13 | -8.73% | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,300.74 | 7,531.54 | -0.34% | -6.99% | -9.72 | -7.16% | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00% | -8.51% | -11.24 | -10.13% | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중위수 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | -0.45% | -1.26% | -0.85% | 1,264 | 64.32 |
| **Gemini Flash LLM (4)** | 4 | -0.38% | -2.65% | -2.09% | 129 | 37.14 |
| **공시 스타일 학습 (2)** | 2 | -0.42% | -2.94% | -2.94% | 82 | 61.94 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.55% | -0.11% | -0.54% | 181 | 86.85 |

- **그룹별 분석**:
  - `코딩 기반` 그룹은 27개 에이전트가 넓게 분산되어 있으며, `xs_short_reversal`이 상위권을 견인하는 반면 탈락 에이전트(`coded_mean_rev`)를 포함하여 편차가 큽니다.
  - `Gemini Flash LLM` 그룹은 보수적 전략(`llm_cautious`)이 원금을 보존하고 있으나 전반적인 누적 수익률은 마이너스권에 머물러 있습니다.
  - `SPY / 랜덤 / 대조군`은 벤치마크인 `ctrl_spy`가 견조한 방어력을 보인 반면, `ctrl_random`은 높은 마찰 비용(`$243.30`)과 포지션 한도 도달(`7`건의 거부)로 부진했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 및 플래그**: 
  - `regime_score`: `2` / 4
  - `regime_flags`: `C1` (false), `C2` (true), `C3` (false), `C4` (true)
- **자금 및 익스포저 현황**:
  - 운용 슬롯: `1`
  - 현재 익스포저(Heat): `$58.77` (`0.59%` of equity), 한도(`$349.95`, `3.5%`) 이내 안전 유지.
  - SPY 하락장 평균 익스포저(`spy_down_avg_exposure_pct`): `1.5%` (25거래일 샘플 기준 방어적 태세 유지).
- **당일 액션 및 체결**:
  - 액션 코드: `["SKIP_WINDOW", "SKIP_CRASH_GUARD", "ENTRY_PULLBACK"]`
  - 당일 `V`(Visa) 종목을 대상으로 13:34 ET에 푸백 매수(`4.594` 주, 체결가 `$435.35`)를 실행하여 리스크-오프 국면 내 선별적 잔차 모멘텀 전략을 엄격히 수행했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 및 청산 복기
- **`coded_trend` (1번)**: 장 초반 `LMT` 모멘텀 매수 후 20일선 이탈 시그널에 따라 신속히 손실 청산(`-1.01%`), 장 마감 직전 `TSLA` 재진입.
- **`coded_sector` (4번)**: 주도 섹터 `XLE`에 대해 당일 총 4회의 순환매(회전)를 집행하며 모멘텀 추종과 이탈 손절을 기계적으로 반복.
- **`ctrl_random` (10번)**: 무작위 매매 통제군으로, `XLC`, `MRK` 청산 및 `SPY` 매수 집행.

### 6.2 리스크 거부 감사 (Rejections)
- `ctrl_random` 에이전트에서 당일 총 **7건**의 신규 매매 거부(`Max open positions (5) reached`)가 발생했습니다. 
- 이는 사전 설정된 포지션 상한 제약이 정상적으로 작동했음을 의미하며 시스템 오류나 데이터 왜곡은 없습니다.

### 6.3 마찰 비용(Friction) 상위 에이전트
1. `10. Random Trader (Luck Control)`: `$243.30` (`172` fills)
2. `4. Sector ETF Rotation`: `$239.18` (`171` fills)
3. `26. Cross-Sectional 5D Short Reversal`: `$193.54` (`133` fills)
- 다빈도 매매 전략군에서 스프레드 및 슬리피지 비용이 누적되고 있으나 허용 범위 내에 있습니다.

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 일정 및 휴장 안내
- **다음 거래일**: **2027-01-04 (월)** 정규장 (09:30 - 16:00 ET)
- **중간 휴장일**: 2027-01-01 (새해 첫날 휴장으로 인해 1월 1일~3일간 시장 거래 없음).

### 7.2 주요 모니터링 포인트
- **연초 리밸런싱 및 캘린더 효과**: 1월 첫 거래일(`2027-01-04`)을 맞아 `turn_of_month` 등 캘린더 기반 에이전트들의 포트폴리오 재조정 및 자금 유입 강도 관찰.
- **리스크-오프 지속 여부**: SPY가 50일선 및 주요 지지선을 회복하는지, 혹은 TLT/GLD의 안전자산 선호 흐름이 이어지는지 매크로 지표 추적.
- **서킷 브레이커 및 탈락군 관리**: 누적 낙폭 `-10%`에 도달하여 탈락한 `2. Mean Reversion` 외에 위험 수위에 근접한 `7. Macro & Sector Strategist`(Buffer `1.44pp`) 등의 잔여 버퍼 모니터링.
