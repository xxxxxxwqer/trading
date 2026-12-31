# AI Trading Arena 일일 리포트 — Day 25/30 (2026-12-31)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE — SPY 723.24 (-0.87% 1D, -1.11% 5D, PULLBACK/DOWNTREND, RSI 33.0); QQQ (-1.02% 1D); Bonds (TLT -1.54%) lower (yields firming); Gold (GLD +1.63%).
- **대회 진행 상황**: Day 25 / 30 (정규 세션 13/13 사이클 완료). 중간 휴장일(2027-01-01)을 거쳐 다음 거래일은 2027-01-04에 재개됩니다.
- **주요 에이전트 동향**: 활성 에이전트 35개, 서킷 브레이커 도달(`BLOWN_UP`) 1개(2. Mean Reversion), 일일 정지(`HALTED`) 0개. 벤치마크(SPY Buy-and-Hold) 대비 우세 에이전트는 총 2개입니다.
- **당일 매매 특징**: 위험 회피 심화와 채권 약세(금리 상승) 속에서 안전자산(GLD +1.63%) 강세 및 대형주 전반의 약세 흐름이 전개되었으며, 총 35건 이상의 실효 체결 및 슬리피지/마찰비용이 반영되었습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 및 지수 동향
- **SPY (Broad Market)**: 종가 723.24 (-0.87% 1D, -1.11% 5D), RSI 33.0, SMA20 대비 -0.25%, SMA50 대비 -1.83%, 52주 고점 대비 -11.75%. ORB Low 이탈(-0.24%).
- **QQQ (Technology)**: 종가 662.68 (-1.02% 1D, -1.63% 5D), RSI 36.3, SMA20 대비 -0.21%, SMA50 대비 -1.12%, 52주 고점 대비 -20.24%. ORB Low 이탈(-0.25%).
- **TLT (Fixed Income)**: 종가 77.95 (-1.54% 1D, -2.26% 5D), RSI 11.8, SMA20 대비 -0.77%, SMA50 대비 -3.57%. 거래량 비율 2.67배로 채권 매도(금리 상승) 압력 가중.
- **GLD (Commodity)**: 종가 327.47 (+1.63% 1D, -0.90% 5D), RSI 74.0, SMA20 대비 +0.62%, RS vs SPY +1.24. 대표적 인플레이션/안전자산 방어 기능 발동.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이동평균선 상단 위치 종목 비율 35.8% (약세 국면 심화).
- **휘발성 비율**: RV10/RV60 비율 0.83.
- **Relative Strength Top 5**: CVX (+2.97%), PANW (+2.55%), XOM (+2.53%), PLTR (+1.51%), MCD (+1.42%).
- **Relative Strength Bottom 5**: HD (-1.55%), QCOM (-1.58%), GE (-2.51%), ORCL (-3.02%), MU (-6.07%).
- **RSI Oversold**: INTC (28.8), QCOM (26.6), MU (19.2), JPM (26.4), WFC (23.4).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,517.58 | 524.87 | -0.70% | +5.18% | +2.42 | -5.84% | ACTIVE |
| 2 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,305.07 | 459.78 | -1.03% | +3.05% | +0.29 | -6.42% | ACTIVE |
| 3 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,275.79 | 193.17 | -0.85% | +2.76% | +0.00 | -6.95% | ACTIVE |
| 4 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,196.22 | 339.53 | -0.66% | +1.96% | -0.80 | -6.09% | ACTIVE |
| 5 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | 10,147.68 | 0.00% | +1.48% | -1.28 | -0.84% | ACTIVE |
| 6 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,038.27 | 8,030.37 | -0.22% | +0.38% | -2.38 | -4.72% | ACTIVE |
| 7 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,024.84 | 10,024.84 | 0.00% | +0.25% | -2.51 | -0.19% | ACTIVE |
| 8 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,008.64 | 8,006.89 | -0.31% | +0.09% | -2.67 | -4.19% | ACTIVE |
| 9 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,008.18 | 4,782.77 | -0.31% | +0.08% | -2.68 | -3.30% | ACTIVE |
| 10 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,000.70 | 6,118.55 | -0.34% | +0.01% | -2.75 | -1.11% | ACTIVE |
| 11 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | -2.76 | 0.00% | ACTIVE |
| 12 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 9,998.19 | 7,999.98 | -0.02% | -0.02% | -2.78 | -0.04% | ACTIVE |
| 13 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,944.97 | 8,043.35 | -0.30% | -0.55% | -3.31 | -0.87% | ACTIVE |
| 14 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,944.62 | 5,814.07 | -0.21% | -0.55% | -3.31 | -9.13% | ACTIVE |
| 15 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,934.12 | 7,865.00 | -0.21% | -0.66% | -3.42 | -1.46% | ACTIVE |
| 16 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | 9,924.93 | 0.00% | -0.75% | -3.51 | -0.75% | ACTIVE |
| 17 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,916.62 | 6,048.16 | -0.11% | -0.83% | -3.59 | -1.45% | ACTIVE |
| 18 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,913.27 | 3,895.18 | -0.67% | -0.87% | -3.63 | -6.08% | ACTIVE |
| 19 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,889.84 | 4,219.54 | -0.89% | -1.10% | -3.86 | -2.60% | ACTIVE |
| 20 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | 9,857.76 | 0.00% | -1.42% | -4.18 | -1.93% | ACTIVE |
| 21 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,846.75 | 488.55 | -0.64% | -1.53% | -4.29 | -5.17% | ACTIVE |
| 22 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,842.32 | 4,937.76 | -0.50% | -1.58% | -4.34 | -2.30% | ACTIVE |
| 23 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,814.36 | 9,814.36 | -0.38% | -1.86% | -4.62 | -3.60% | ACTIVE |
| 24 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,786.39 | 2,378.76 | -0.67% | -2.14% | -4.90 | -2.85% | ACTIVE |
| 25 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,760.08 | 9,760.08 | -0.63% | -2.40% | -5.16 | -3.06% | ACTIVE |
| 26 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,742.37 | 1,954.32 | -0.64% | -2.58% | -5.34 | -7.02% | ACTIVE |
| 27 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,703.70 | 72.12 | -0.56% | -2.96% | -5.72 | -9.82% | ACTIVE |
| 28 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,697.92 | 1,453.46 | -0.64% | -3.02% | -5.78 | -3.82% | ACTIVE |
| 29 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,689.45 | 110.71 | -0.47% | -3.11% | -5.87 | -7.50% | ACTIVE |
| 30 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,648.35 | 8,297.67 | -0.17% | -3.52% | -6.28 | -4.49% | ACTIVE |
| 31 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,568.35 | 387.45 | -1.60% | -4.32% | -7.08 | -8.05% | ACTIVE |
| 32 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,555.53 | 3,860.23 | -0.19% | -4.44% | -7.20 | -6.83% | ACTIVE |
| 33 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,539.69 | 391.1 | -1.65% | -4.60% | -7.36 | -6.17% | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,361.38 | 3,712.55 | -0.84% | -6.39% | -9.15 | -8.73% | ACTIVE |
| 35 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,298.46 | 7,531.54 | -0.36% | -7.02% | -9.78 | -7.12% | ACTIVE |
| 36 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | 9,148.97 | 0.00% | -8.51% | -11.27 | -10.13% | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 일일 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 횟수 | 평균 마찰비용 ($) | 총 리거션(Rejections) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 코딩 기반 (27) | 27 | -0.46% | -1.27% | -0.83% | 1,264 | 64.32 | 0 |
| Gemini Flash LLM (4) | 4 | -0.42% | -2.69% | -2.19% | 129 | 37.14 | 3 |
| 공시 스타일 학습 (2) | 2 | -0.52% | -3.04% | -3.04% | 82 | 61.94 | 0 |
| SPY / 랜덤 / 대조군 (3) | 3 | -0.57% | -0.12% | -0.55% | 181 | 86.85 | 55 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **정권 점수 (Regime Score)**: 2 / 4
- **레짐 플래그 (Regime Flags)**: C1: false, C2: true, C3: false, C4: true
- **포지션 및 슬롯**: 활성 슬롯 1개, 사용 자금(Heat Dollars) $58.77 (자본 대비 0.59%), 허용 상한(Heat Cap) $349.95 (자본 대비 3.50%)
- **성과 지표**: 청산 거래 수 0건, 평균 R-Multiple `N/A`
- **행동 로그**: `SKIP_WINDOW`, `SKIP_CRASH_GUARD`, `ENTRY_PULLBACK`
- **노출도 분석**: 상승장 평균 노출도 0.0%, 하락장 평균 노출도 1.5% (샘플 일차 25일)
- **분석 코멘트**: 리스크 오프 국면에서 보수적인 잔차 모멘텀 풀백 전략을 유지하며, 과도한 노출을 제한하고 선별적인 슬롯 운용을 집행 중입니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- **1. Trend Follower (coded_trend)**: `LMT` 매수 후 추세 이탈로 손실 청산 (-$20.35, -1.01%), 장 마감 직전 `TSLA` 신규 진입.
- **4. Sector ETF Rotation (coded_sector)**: `XLE` 종목에 대해 당일 다회전 로테이션 수행, 소폭의 손실 및 진입/청산 반복.
- **5. Technical Analyst (llm_technical)**: `AXP` 진입 직후 스탑로스 도달 (-$15.26), 이후 `LLY` 저점 매수 편입.
- **6. News & Catalyst Trader (llm_catalyst)**: `XOM` 지정학적 호재 매수 포지션 유지, `AVGO` 스탑로스 청산 (-$44.97).
- **14. Claude Residual-Momentum Pullback (claude_rmp)**: `V` 종목 풀백 진입 (가격 $435.35, 슬리피지 감안).

### 6.2 리스크 거부 및 한도 초과 감사 (Rejections)
- **10. Random Trader (ctrl_random)**: 최대 보유 포지션 한도(5개) 도달로 인해 총 7회의 매수 주문 거부(`Max open positions (5) reached`) 발생.

### 6.3 마찰비용 상위 에이전트 (Friction Top 3)
1. **10. Random Trader (Luck Control)**: 총 마찰비용 $243.30 (초기 자금의 2.43%, 총 172회 체결)
2. **4. Sector ETF Rotation**: 총 마찰비용 $239.18 (초기 자금의 2.39%, 총 171회 체결)
3. **26. Cross-Sectional 5D Short Reversal**: 총 마찰비용 $193.54 (초기 자금의 1.94%, 총 133회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 매크로 및 지수 모니터링
- 2027년 1월 1일 휴장일 이후 2027년 1월 4일 개장 시, SPY(723.24) 및 QQQ(662.68)의 50일선 방어 여부와 채권 금리(TLT 추이) 변동성 주시.
- 방어적 섹터(XLU, XLE 등) 및 안전자산(GLD)으로의 자금 유입 지속성 확인.

### 7.2 리스크 관리 대상 모니터링
- **서킷 브레이커 근접 에이전트**: `llm_macro` (버퍼 1.45 pp), `eod_loser_overnight` (버퍼 2.88 pp)의 변동성 대응 모니터링.
- 이미 영구 탈락(`BLOWN_UP`)된 `2. Mean Reversion` 에이전트의 잔여 포지션 동결 상태 유지 점검.
