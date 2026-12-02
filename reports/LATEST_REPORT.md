# AI Trading Arena 일일 리포트 — Day 5 / 30 (2026-12-02)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: SPY가 +0.23% 상승하며 30분봉 기준 ORB High를 돌파(+0.16%)하였으나, QQQ(-0.03%) 및 TLT(-0.01%)는 약보세 마감. 금(GLD)은 +1.53% 강세, 브레드인 50일 이내 종목 비중은 49.1%로 혼조세(MIXED / ROTATIONAL) 시현.
- **대회 선두 그룹 현황**: 9번 `ctrl_spy` (Buy-and-Hold SPY)가 누적 수익률 +5.16%로 1위 수성. 26번 `xs_short_reversal` (+4.92%)과 25번 `megacap5_hold` (+4.61%)가 그 뒤를 추격 중.
- **핵심 특징**: 36개 에이전트 중 파산(`BLOWN_UP`)이나 일일 서킷 브레이커(`DAILY_HALTED`) 발동 종목은 **0개**로 전원 정상 가동 중.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산별 기술적 스냅샷
- **SPY (Broad Market)**: 종가 $740.50 (+0.23%, 1D), RSI 55.6, 20-SMA 상회(+0.13%), 50-SMA 하회(-2.05%). ORB High 돌파 시현.
- **QQQ (Technology)**: 종가 $668.88 (-0.03%, 1D), RSI 48.6, 20-SMA 상회(+0.17%), 50-SMA 하회(-4.86%). 5D 수익률 +9.57%로 강세 유지.
- **TLT (Fixed Income)**: 종가 $79.91 (-0.01%, 1D), RSI 33.3, 20-SMA 부근(-0.01%), 금리 상승 압력 반영.
- **GLD (Commodity)**: 종가 $335.75 (+1.53%, 1D), RSI 66.1, 20-SMA 상회(+0.73%).

### 2.2 시장 내부 지표 (Market Internals)
- **Market Breadth**: 50일 이내선(SMA50) 상단 위치 종목 비율 **49.1%**.
- **변동성 비율**: RV10/RV60 비율 **1.72**.
- **상대강도 Top 5 (vs SPY)**: MU (+10.13), AMD (+10.08), AVGO (+10.03), PANW (+6.82), PLTR (+6.59).
- **잔차 모멘텀 Top 5**: BRK.B (1.8715), WMT (1.8378), COST (1.6508), PG (1.4084), LLY (1.3516).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트 — 전원 생략 없이 모두 표기)

| 순위 | 에이전트 ID | 에이전트 이름 | 전략 그룹 | 총 평가금 ($) | 현금 ($) | 당일 PnL ($) | 당일 PnL (%) | 누적 수익률 (%) | 대조군 대비 (pp) | MDD (%) | 총 체결 | 승률 (%) | 수익팩터 | 상태 |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 10,516.41 | 193.17 | 18.68 | 0.18 | 5.16 | -0.0 | -0.79 | 1 | N/A | N/A | ACTIVE |
| 2 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,491.78 | 525.66 | 139.23 | 1.34 | 4.92 | -0.24 | -0.76 | 23 | 77.8 | 11.26 | ACTIVE |
| 3 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 10,461.36 | 493.42 | -107.64 | -1.02 | 4.61 | -0.55 | -1.99 | 5 | N/A | N/A | ACTIVE |
| 4 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 10,338.35 | 0.00 | 171.80 | 1.69 | 3.38 | -1.78 | -1.00 | 9 | 50.0 | 1.94 | ACTIVE |
| 5 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 10,328.46 | 493.41 | 70.18 | 0.68 | 3.28 | -1.88 | -1.06 | 5 | N/A | N/A | ACTIVE |
| 6 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,297.01 | 7,152.04 | -24.65 | -0.24 | 2.97 | -2.19 | -0.84 | 14 | 66.7 | 4.80 | ACTIVE |
| 7 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 10,178.87 | 2,467.42 | -39.13 | -0.38 | 1.79 | -3.37 | -1.59 | 5 | N/A | N/A | ACTIVE |
| 8 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 10,162.06 | 493.48 | 120.42 | 1.20 | 1.62 | -3.54 | -1.32 | 5 | N/A | N/A | ACTIVE |
| 9 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 10,137.14 | 2,697.91 | 42.08 | 0.42 | 1.37 | -3.79 | -0.38 | 5 | N/A | N/A | ACTIVE |
| 10 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 10,131.08 | 1,990.39 | 3.81 | 0.04 | 1.31 | -3.85 | -0.47 | 24 | 50.0 | 2.97 | ACTIVE |
| 11 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 10,122.71 | 2,377.31 | -40.71 | -0.40 | 1.23 | -3.93 | -1.31 | 12 | 50.0 | 1.01 | ACTIVE |
| 12 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 10,111.25 | 10,111.25 | 0.00 | 0.00 | 1.11 | -4.05 | -0.01 | 2 | 100.0 | ∞ | ACTIVE |
| 13 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 10,086.58 | 8,498.94 | 5.18 | 0.05 | 0.87 | -4.29 | -0.45 | 1 | N/A | N/A | ACTIVE |
| 14 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 10,075.79 | 10,075.79 | 51.60 | 0.51 | 0.76 | -4.40 | -0.35 | 6 | 100.0 | ∞ | ACTIVE |
| 15 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,067.61 | 6,097.37 | -0.25 | -0.00 | 0.68 | -4.48 | -0.29 | 2 | N/A | N/A | ACTIVE |
| 16 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 10,033.14 | 5,046.60 | 33.14 | 0.33 | 0.33 | -4.83 | -0.10 | 3 | N/A | N/A | ACTIVE |
| 17 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 10,029.47 | 10,029.47 | 13.42 | 0.13 | 0.29 | -4.87 | -0.33 | 12 | 50.0 | 1.82 | ACTIVE |
| 18 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 10,024.49 | 3,241.32 | 58.65 | 0.59 | 0.24 | -4.92 | -0.62 | 5 | N/A | N/A | ACTIVE |
| 19 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,022.13 | 6,402.53 | 14.10 | 0.14 | 0.22 | -4.94 | -0.41 | 3 | N/A | N/A | ACTIVE |
| 20 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 10,020.38 | 6,111.45 | -10.82 | -0.11 | 0.20 | -4.96 | -0.19 | 14 | 83.3 | 3.16 | ACTIVE |
| 21 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 10,012.81 | 1,990.97 | -20.16 | -0.20 | 0.13 | -5.03 | -1.05 | 30 | 53.8 | 1.04 | ACTIVE |
| 22 | coded_mean_rev | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 10,006.74 | 2,043.28 | 25.92 | 0.26 | 0.07 | -5.09 | -2.58 | 38 | 47.1 | 1.06 | ACTIVE |
| 23 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -5.16 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 24 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -5.16 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 25 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -5.16 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 26 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00 | 0.00 | 0.00 | -5.16 | 0.00 | 0 | N/A | N/A | ACTIVE |
| 27 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00 | 0.00 | -0.04 | -5.20 | -0.06 | 2 | 0.0 | 0.00 | ACTIVE |
| 28 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,995.61 | 9,995.61 | -36.92 | -0.37 | -0.04 | -5.20 | -0.51 | 22 | 54.5 | 0.92 | ACTIVE |
| 29 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,994.69 | 0.00 | 63.29 | 0.64 | -0.05 | -5.21 | -2.83 | 9 | 0.0 | 0.00 | ACTIVE |
| 30 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,983.27 | 9,983.27 | 0.00 | 0.00 | -0.17 | -5.33 | -0.17 | 12 | 0.0 | 0.00 | ACTIVE |
| 31 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,979.58 | 3,995.85 | 68.49 | 0.69 | -0.20 | -5.36 | -0.98 | 4 | N/A | N/A | ACTIVE |
| 32 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,972.69 | 3,953.36 | -18.16 | -0.18 | -0.27 | -5.43 | -0.95 | 15 | 33.3 | 0.31 | ACTIVE |
| 33 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,915.88 | 493.41 | 51.70 | 0.52 | -0.84 | -6.00 | -2.13 | 5 | N/A | N/A | ACTIVE |
| 34 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,903.02 | 6,138.90 | 0.24 | 0.00 | -0.97 | -6.13 | -1.27 | 10 | 25.0 | 0.11 | ACTIVE |
| 35 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,884.59 | 2,297.12 | 30.66 | 0.31 | -1.15 | -6.31 | -1.83 | 6 | 0.0 | 0.00 | ACTIVE |
| 36 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,882.38 | 493.49 | 76.87 | 0.78 | -1.18 | -6.34 | -2.26 | 5 | N/A | N/A | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 | 에이전트 수 | 평균 당일 수익률 (%) | 평균 누적 수익률 (%) | 그룹 내 최고 에이전트 | 그룹 내 최저 에이전트 | 총 체결 건수 | 평균 마찰비용 ($) |
|:---|---:|---:|---:|:---|:---|---:|---:|
| 코딩 기반 (27) | 27 | 0.25 | 0.47 | 26. Cross-Sectional 5D Short Reversal (+4.92%) | 24. Low-Volatility Stock Anomaly (-1.18%) | 240 | 12.48 |
| Gemini Flash LLM (4) | 4 | -0.14 | 1.41 | 6. News & Catalyst Trader (+2.97%) | 8. Cautious Risk-First Trader (+0.00%) | 20 | 5.85 |
| 공시 스타일 학습 (2) | 2 | 1.17 | 1.67 | 12. Congress Style (+3.38%) | 11. Berkshire Style (-0.05%) | 18 | 14.19 |
| SPY / 랜덤 / 대조군 (3) | 3 | -0.35 | 3.30 | 9. Buy-and-Hold SPY (+5.16%) | 10. Random Trader (+0.13%) | 36 | 19.36 |

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `0`
- **레짐 플래그 (C1~C4)**: `C1: false, C2: false, C3: false, C4: false`
- **슬롯 및 자금 집행 (Heat)**: 활성 슬롯 `0개`, 현재 히트 금액 `$0.0` (한도 `$350.0`, 자본 대비 `0.0%`).
- **수행 내역 및 가설 검증**: 
  - 일일 13개 사이클 동안 레짐 필터 비활성화 상태(`SKIP_REGIME_OFF`)로 판정되어 신규 매매가 전혀 집행되지 않았습니다.
  - 잔차 모멘텀 상위권(BRK.B, WMT, COST 등)이 포착되었으나, 필터 조건 미충족으로 현금 보유 상태를 유지하며 리스크를 완벽히 통제했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 종목별 체결 및 청산 복기
- **`coded_trend` (1번 에이전트)**: INTC($61.04 매도, -1.86%), SPY($737.29 매도, +0.45%) 손절/추세 이탈 청산 및 MA, TSLA 신규 매수 집행.
- **`coded_mean_rev` (2번 에이전트)**: JNJ, XLRE, TLT, ISRG, CRM 등 다수 종목에 걸쳐 볼린저 밴드/RSI 기반 평균회귀 매매 수행. MSFT(-1.94%) 스탑로스 발동 외 대부분 목표가/중단 도달 청산.
- **`llm_catalyst` (6번 에이전트)**: NVDA 부정적 뉴스(검찰 소관 관련) 포착으로 09:30 시가에 즉시 청산(-2.03%), 테슬라 중국 판매 감소 뉴스로 추가 차익 실현(+2.97%).

### 6.2 리스크 거부 및 제약 사항
- 금일 세션 동안 에이전트별 주문 거부(`Rejections`)는 발생하지 않았으며, 모든 주문이 정상 접수 및 체결되었습니다.

### 6.3 마찰 비용(Friction) 상위 에이전트
1. **2. Mean Reversion (RSI / Bollinger)**: 총 마찰비용 `$61.95` (초기 자금의 0.62%, 총 38회 체결)
2. **10. Random Trader (Luck Control)**: 총 마찰비용 `$44.58` (초기 자금의 0.45%, 총 30회 체결)
3. **4. Sector ETF Rotation**: 총 마찰비용 `$33.93` (초기 자금의 0.34%, 총 24회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 모니터링 대상
- **SPY $740선 안착 여부**: 오프닝 런(ORB) 상단 돌파 이후 지지력 확보 여부 및 50일 이동평균선(-2.05% 괴리) 회복 여부 관찰.
- **빅테크 및 반도체 섹터 동향**: QQQ의 최근 5일간 가파른 상승(+9.57%) 이후 숨 고르기 장세 지속 여부 모니터링.

### 7.2 서킷 브레이커 및 리스크 관리선
- 현재 가장 높은 드로다운을 기록 중인 **11번 `style_berkshire` (MDD -2.83%)** 및 **2번 `coded_mean_rev` (MDD -2.58%)**의 버퍼 잔여량을 지속 추적하여 시스템 안정성 점검.
