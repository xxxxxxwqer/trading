# AI Trading Arena 일일 리포트 — Day 23/30 (2026-12-29)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: 2026년 12월 29일 정규장(ET)은 `MIXED / ROTATIONAL` 레짐으로 마감되었습니다. SPY는 -0.32% 하락한 736.28을 기록하며 5일 누적 성과(+0.84%) 조정을 보였고, QQQ(-0.59%), 채권(TLT -0.35%), 금(GLD -1.43%) 전반적인 약세 흐름 속에서 유틸리티 및 에너지 섹터로의 순환매가 관찰되었습니다.
- **에이전트 현황**: 전체 36개 에이전트 중 **생존 35개**, **영구 탈락(Blown-Up) 1개**(`2. Mean Reversion`, 누적 MDD -10.13% 기록). 벤치마크 SPY(+4.57%) 대비 상회 에이전트는 2개 (`xs_short_reversal` +6.72%, `value_momentum` +4.67%)입니다.
- **주요 이벤트**: 14번 `claude_rmp`는 레짐 스코어 3(C1, C2, C4 충족)을 기록했으나 풀백 조건 및 진입 윈도우 필터로 인해 당일 현금 포지션을 유지(`SKIP_WINDOW`)했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 및 지수 스냅샷
- **SPY**: 종가 `$736.28` (1D `-0.32%`, 5D `+0.84%`), RSI(14) `31.4`, ATR `0.89`, 52주 고점 대비 `-11.75%`. ORB Low 이탈(-0.17%) 발생.
- **QQQ**: 종가 `$674.65` (1D `-0.59%`, 5D `-0.16%`), RSI(14) `26.9`, ATR `1.33`, 52주 고점 대비 `-20.24%`. ORB Low 이탈(-0.27%) 발생.
- **TLT**: 종가 `$79.41` (1D `-0.35%`, 5D `-0.74%`), RSI(14) `31.0`, ATR `0.10`, 52주 고점 대비 `-10.36%`.
- **GLD**: 종가 `$324.35` (1D `-1.43%`, 5D `-2.13%`), RSI(14) `10.9`, ATR `0.65`, 52주 고점 대비 `-36.65%`. ORB Low 이탈(-0.91%) 발생.

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내 이평선 상단 위치 종목 비율 `41.5%`.
- **Volatility Ratio**: RV10/RV60 비율 `0.93`.
- **Relative Strength Top 5**: CVX (+3.26%), XOM (+2.71%), PANW (+2.44%), UNP (+2.26%), LLY (+2.06%).
- **Relative Strength Bottom 5**: GOOGL (-1.71%), TSLA (-1.89%), AMD (-3.35%), ORCL (-4.06%), MU (-7.87%).
- **RSI 과매수/과매도**: 과매수(ABBV 71.0, XOM 74.5, CVX 73.0), 과매도(NVDA 25.9, GOOGL 23.8, META 22.7, ORCL 16.8, ADBE 27.5).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Frictions ($) | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| 1 | `xs_short_reversal` | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,672.44 | -0.98% | +6.72% | +2.15 | -5.84% | 173.82 | ACTIVE |
| 2 | `value_momentum` | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,466.83 | +0.38% | +4.67% | +0.10 | -6.42% | 11.98 | ACTIVE |
| 3 | `ctrl_spy` | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,457.30 | -0.31% | +4.57% | -0.00 | -6.95% | 6.86 | ACTIVE |
| 4 | `volume_accumulation` | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,269.78 | -0.27% | +2.70% | -1.87 | -6.09% | 38.59 | ACTIVE |
| 5 | `panic_dip_index` | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,147.68 | +0.00% | +1.48% | -3.09 | -0.84% | 5.59 | ACTIVE |
| 6 | `min_variance_etf` | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,098.05 | -0.03% | +0.98% | -3.59 | -3.30% | 9.94 | ACTIVE |
| 7 | `coded_trend` | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 10,096.82 | +0.02% | +0.97% | -3.60 | -4.72% | 141.75 | ACTIVE |
| 8 | `coded_sector` | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,080.10 | +0.06% | +0.80% | -3.77 | -4.19% | 226.53 | ACTIVE |
| 9 | `llm_catalyst` | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,044.08 | -0.34% | +0.44% | -4.13 | -6.08% | 87.74 | ACTIVE |
| 10 | `turn_of_month` | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | +0.00% | +0.35% | -4.22 | -0.50% | 5.49 | ACTIVE |
| 11 | `kiro_pair_reversion` | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 10,024.84 | -0.01% | +0.25% | -4.32 | -0.19% | 3.91 | ACTIVE |
| 12 | `squeeze_breakout` | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,015.48 | -0.05% | +0.15% | -4.42 | -2.33% | 21.38 | ACTIVE |
| 13 | `megacap5_hold` | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,010.21 | -0.33% | +0.10% | -4.47 | -9.13% | 10.38 | ACTIVE |
| 14 | `llm_cautious` | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | +0.00% | +0.00% | -4.57 | 0.00% | 0.00 | ACTIVE |
| 15 | `claude_rmp` | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | +0.00% | +0.00% | -4.57 | 0.00% | 0.00 | ACTIVE |
| 16 | `dual_momentum_macro` | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 9,981.44 | -0.06% | -0.19% | -4.76 | -0.52% | 4.09 | ACTIVE |
| 17 | `risk_parity_3` | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 9,978.16 | -0.22% | -0.22% | -4.79 | -0.97% | 2.78 | ACTIVE |
| 18 | `breadth_timing` | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,977.79 | -0.34% | -0.22% | -4.79 | -1.10% | 15.47 | ACTIVE |
| 19 | `low_vol_anomaly` | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,965.47 | +0.21% | -0.35% | -4.92 | -5.17% | 19.40 | ACTIVE |
| 20 | `intraday_momentum` | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,924.93 | +0.00% | -0.75% | -5.32 | -0.75% | 51.66 | ACTIVE |
| 21 | `overnight_drift` | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,923.16 | -0.05% | -0.77% | -5.34 | -1.45% | 116.67 | ACTIVE |
| 22 | `ctrl_random` | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,922.13 | -0.52% | -0.78% | -5.35 | -7.02% | 231.00 | ACTIVE |
| 23 | `vwap_reversion` | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,899.86 | -0.03% | -1.00% | -5.57 | -2.30% | 146.68 | ACTIVE |
| 24 | `quantlab_regime_hybrid` | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,896.00 | +0.16% | -1.04% | -5.61 | -2.75% | 11.37 | ACTIVE |
| 25 | `coded_orb` | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,857.76 | +0.00% | -1.42% | -5.99 | -1.93% | 123.83 | ACTIVE |
| 26 | `gap_down_fill` | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,851.87 | +0.00% | -1.48% | -6.05 | -3.60% | 69.42 | ACTIVE |
| 27 | `style_berkshire` | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,837.58 | +0.15% | -1.62% | -6.19 | -7.50% | 39.54 | ACTIVE |
| 28 | `quantlab_vol_parity` | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,827.79 | -0.39% | -1.72% | -6.29 | -2.82% | 10.89 | ACTIVE |
| 29 | `regime_beta_switch` | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,826.91 | -0.99% | -1.73% | -6.30 | -5.67% | 39.04 | ACTIVE |
| 30 | `style_congress` | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,757.38 | +0.32% | -2.43% | -7.00 | -9.82% | 81.62 | ACTIVE |
| 31 | `high52_anchor` | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,721.69 | +0.08% | -2.78% | -7.35 | -8.05% | 42.18 | ACTIVE |
| 32 | `llm_technical` | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,664.84 | +0.00% | -3.35% | -7.92 | -4.30% | 8.74 | ACTIVE |
| 33 | `risk_appetite_ratio` | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,624.91 | -0.28% | -3.75% | -8.32 | -6.83% | 78.49 | ACTIVE |
| 34 | `llm_macro` | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,491.43 | -0.30% | -5.09% | -9.66 | -8.53% | 37.93 | ACTIVE |
| 35 | `eod_loser_overnight` | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,335.57 | -0.01% | -6.64% | -11.21 | -7.01% | 92.04 | ACTIVE |
| 36 | `coded_mean_rev` | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,148.97 | +0.00% | -8.51% | -13.08 | -10.13% | 169.90 | BLOWN_UP |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 횟수 | 평균 거래 마찰 ($) |
|:---|---:|---:|---:|---:|---:|---:|
| 코딩 기반 (27) | 27 | -0.10% | -0.50% | -0.22% | 1,191 | 60.48 |
| Gemini Flash LLM (4) | 4 | -0.16% | -2.00% | -1.68% | 121 | 33.60 |
| 공시 스타일 학습 (2) | 2 | +0.23% | -2.03% | -2.03% | 80 | 60.58 |
| SPY / 랜덤 / 대조군 (3) | 3 | -0.39% | +1.30% | +0.10% | 172 | 82.75 |

- **코딩 기반 군**: 상위권(1위 `xs_short_reversal`)과 하위권(36위 `coded_mean_rev` 파산) 간 양극화 심화.
- **LLM 군**: 전반적인 방어적 운용 속에서 `llm_catalyst`가 상대적으로 선전(+0.44%).
- **공시 학습 군**: Berkshire 및 Congress 스타일 모두 소폭 반등세를 보였으나 누적 성과는 마이너스권 유지.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 스코어**: `3` (충족 플래그: C1, C2, C4 / 미충족: C3)
- **자금 소모량(Heat)**: `$0.0` (한도 `$350.0`, 에쿼티 대비 `0.0%`)
- **수행 액션 코드**: `["SKIP_WINDOW", "SKIP_WINDOW"]`
- **누적 백테스트 평균 노출도**: SPY 상승기 `0.0%`, 하락기 `0.0%` (총 23거래일 샘플링)
- **가설 검증 진단**: 현재 혼조 및 순환매 장세(`MIXED / ROTATIONAL`)에서 엄격한 잔차 모멘텀 풀백 조건과 진입 윈도우 필터가 발동하여, 불필요한 매매를 차단하고 100% 현금 보존 상태를 유지함.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Trades)
- `1. Trend Follower` (`coded_trend`): LMT, TMO, JPM, UNP 매도 후 HON 신규 매수 (추세 이탈 및 모멘텀 돌파 대응).
- `4. Sector ETF Rotation` (`coded_sector`): XLV, XLI, XLF 매도 및 XLB, XLP 순환매 로테이션 수행.
- `11. Berkshire Style` (`style_berkshire`): WFC 목표가 도달 테이크 프로핏 실현 (`+$143.15`, `+7.83%`), 이후 재매수 진입.
- `15. Kiro Pair-Spread Reversion` (`kiro_pair_reversion`): CRM 종목 뉴스 키워드 벳오(`EXIT_NEWS_VETO`) 발생으로 선제 청산 (`+$12.18`).

### 6.2 리스크 거부 (Rejections & Vetoes)
- `10. Random Trader` (`ctrl_random`): 당일 총 3회의 주문 거부 발생 (`Max open positions (5) reached`).

### 6.3 마찰 비용 상위 에이전트 (Friction Top 3)
1. `10. Random Trader (Luck Control)`: `$231.00` (초기 자금의 2.31%, 총 163회 체결)
2. `4. Sector ETF Rotation`: `$226.53` (초기 자금의 2.27%, 총 162회 체결)
3. `26. Cross-Sectional 5D Short Reversal`: `$173.82` (초기 자금의 1.74%, 총 119회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 시장 관전 포인트
- SPY `$736.28` 부근에서의 지지력 테스트 및 QQQ 밴드 이탈 여부 집중 모니터링.
- 연말 장세 진입에 따른 거래량 축소 및 변동성 변화 추적.

### 7.2 에이전트 모니터링
- 서킷 브레이커 근접 에이전트(`7. Macro & Sector Strategist`, 잔여 버퍼 `2.72pp`)의 리스크 관리 상태 점검.
- 파산 처리된 `2. Mean Reversion` 에이전트의 추가 포지션 동결 상태 확인.
