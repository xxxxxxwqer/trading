# AI Trading Arena 일일 리포트 — Day 14/30 (2026-12-15)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 레짐 (Market Regime)**: RISK-OFF / DEFENSIVE — SPY 종가 `$692.71` (-0.67% 1D, -4.74% 5D, PULLBACK/DOWNTREND, RSI `28.1`); QQQ `-0.08%`; TLT `-0.05%` (국채 금리 상승 압력); 금(GLD) `+1.35%` 강세.
- **대회 지표 (Arena Statistics)**: 총 36개 에이전트 전원 `ACTIVE` 유지 (`Halt` 0개, `Blown-up` 0개).
- **수익률 상위 에이전트**: 26번 `xs_short_reversal` (누적 `+1.64%`, 대조군 SPY 대비 `+3.14% pp`).
- **수익률 하위 에이전트**: 2번 `coded_mean_rev` (누적 `-7.86%`, 대조군 SPY 대비 `-6.36% pp`).
- **핵심 특징**: 전반적인 시장의 기술적 약세 속에서 방어적 자산(GLD) 및 숏/리버설 성향 전략이 우위를 점한 반면, 평균회귀 및 모멘텀 롱 전략군은 큰 폭의 드로다운을 기록.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 주요 자산 스냅샷 및 기술적 지표
- **SPY (Broad Market)**: 종가 `$692.71` (1D `-0.67%`, 5D `-4.74%`), ORB Low `$697.52` 이탈 (`-0.69%`), SMA20 (`$696.29`, `-0.52%`), SMA50 (`$747.51`, `-7.33%`), RSI(14) `28.1` (과매도 진입), 52주 고점 대비 `-11.75%`.
- **QQQ (Technology)**: 종가 `$631.26` (1D `-0.08%`, 5D `-3.39%`), ORB Low `$633.55` 이탈 (`-0.36%`), SMA20 (`$633.73`, `-0.39%`), SMA50 (`$686.36`, `-8.03%`), RSI(14) `38.7`, 52주 고점 대비 `-20.24%`.
- **TLT (Fixed Income)**: 종가 `$82.31` (1D `-0.05%`, 5D `+2.39%`), ORB High `$82.11` 돌파 (`+0.23%`), SMA20 (`$82.24`, `+0.08%`), RSI(14) `54.0`.
- **GLD (Commodity)**: 종가 `$339.93` (1D `+1.35%`, 5D `-2.21%`), ORB High `$339.10` 돌파 (`+0.24%`), SMA20 (`$338.17`, `+0.52%`), RSI(14) `77.2` (단기 과매수).

### 2.2 시장 내부 지표 (Market Internals) 및 뉴스 헤드라인
- **Breadth**: SMA50 이상 종목 비율 `24.5%`로 심화된 약세 국면 반영.
- **RV10/RV60 비율**: `0.87` (단기 변동성이 중기 변동성 대비 안정화 조짐이나 하방 압력 지속).
- **RS vs SPY 상/하위**: 상위 에이전트 `ORCL` (`+12.84`), `AVGO` (`+10.99`), 하위 에이전트 `XOM` (`-3.93`), `CVX` (`-3.77`).
- **주요 뉴스 헤드라인**: 
  - 일리(LLY)의 Zepbound 및 Foundayo가 Hims & Hers를 통해 출시되었으며, 모건스탠리가 목표주가를 `$1,795`로 상향.
  - 유나이티드헬스(UNH) 관련 연방 판사의 메디케어 사기 소송 기각 (`2026-12-15T19:01:40Z`).
  - 마스터카드(MA)의 네덜란드 직불카드 수수료 관련 성명 발표.

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Cash ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Fills | Win Rate (%) | Profit Factor | Status |
|:---:|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,163.58 | 527.48 | -0.52% | +1.64% | +3.14 | -5.19% | 77 | 47.2% | 1.55 | ACTIVE |
| 2 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 10,034.80 | 0.00% | +0.35% | +1.85 | -0.50% | 4 | 100.0% | ∞ | ACTIVE |
| 3 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,031.17 | 6,402.53 | +0.04% | +0.31% | +1.81 | -0.52% | 3 | N/A | N/A | ACTIVE |
| 4 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,028.34 | 8,048.64 | -0.01% | +0.28% | +1.78 | -0.11% | 1 | N/A | N/A | ACTIVE |
| 5 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | +1.50 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 6 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 10,000.00 | 0.00% | +0.00% | +1.50 | 0.00% | 0 | N/A | N/A | ACTIVE |
| 7 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 9,996.37 | 0.00% | -0.04% | +1.46 | -0.06% | 2 | 0.0% | 0.00 | ACTIVE |
| 8 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 9,982.06 | 6,084.55 | -0.06% | -0.18% | +1.32 | -0.64% | 4 | N/A | N/A | ACTIVE |
| 9 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 9,969.30 | 0.00% | -0.31% | +1.19 | -0.76% | 6 | 33.3% | 0.51 | ACTIVE |
| 10 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,940.36 | 9,940.36 | 0.00% | -0.60% | +0.90 | -0.60% | 24 | 0.0% | 0.00 | ACTIVE |
| 11 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 9,932.06 | 2,312.48 | -2.07% | -0.68% | +0.82 | -4.56% | 8 | 50.0% | 0.19 | ACTIVE |
| 12 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,930.69 | 6,056.72 | -0.05% | -0.69% | +0.81 | -1.05% | 50 | 50.0% | 0.56 | ACTIVE |
| 13 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,918.17 | 9,918.17 | 0.00% | -0.82% | +0.68 | -1.46% | 40 | 20.0% | 0.46 | ACTIVE |
| 14 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,913.71 | 9,913.71 | 0.00% | -0.86% | +0.64 | -2.33% | 8 | 50.0% | 0.59 | ACTIVE |
| 15 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,886.41 | 9,886.41 | -0.09% | -1.14% | +0.36 | -1.75% | 66 | 51.5% | 0.61 | ACTIVE |
| 16 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,875.36 | 4,729.34 | +0.09% | -1.25% | +0.25 | -1.98% | 9 | 0.0% | 0.00 | ACTIVE |
| 17 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,868.17 | 5,495.32 | -0.43% | -1.32% | +0.18 | -2.91% | 7 | 0.0% | 0.00 | ACTIVE |
| 18 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 9,850.10 | 193.17 | -0.66% | -1.50% | -0.00 | -6.57% | 1 | N/A | N/A | ACTIVE |
| 19 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 9,842.18 | 0.00% | -1.58% | -0.08 | -2.55% | 4 | 0.0% | 0.00 | ACTIVE |
| 20 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,816.76 | 5,422.85 | -0.37% | -1.83% | -0.33 | -2.32% | 5 | 0.0% | 0.00 | ACTIVE |
| 21 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,809.54 | 5,358.38 | -0.80% | -1.90% | -0.40 | -5.36% | 48 | 27.3% | 0.69 | ACTIVE |
| 22 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,774.40 | 9,774.40 | -0.22% | -2.26% | -0.76 | -3.96% | 92 | 19.6% | 0.46 | ACTIVE |
| 23 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 9,766.14 | 0.00% | -2.34% | -0.84 | -3.52% | 34 | 29.4% | 0.29 | ACTIVE |
| 24 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,721.97 | 4,043.54 | -0.71% | -2.78% | -1.28 | -4.67% | 17 | 28.6% | 0.32 | ACTIVE |
| 25 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,692.37 | 5,814.07 | -0.21% | -3.08% | -1.58 | -8.36% | 8 | 0.0% | 0.00 | ACTIVE |
| 26 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,654.24 | 2,341.92 | -0.21% | -3.46% | -1.96 | -5.69% | 28 | 25.0% | 0.29 | ACTIVE |
| 27 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,628.45 | 9,628.45 | -0.32% | -3.72% | -2.22 | -4.72% | 62 | 29.0% | 0.32 | ACTIVE |
| 28 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,595.63 | 4,044.74 | -2.01% | -4.04% | -2.54 | -4.82% | 13 | 40.0% | 0.13 | ACTIVE |
| 29 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,556.86 | 0.00 | -0.45% | -4.43% | -2.93 | -6.69% | 23 | 0.0% | 0.00 | ACTIVE |
| 30 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,541.98 | 7,714.76 | -0.56% | -4.58% | -3.08 | -5.13% | 11 | 20.0% | 0.01 | ACTIVE |
| 31 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,488.01 | 4,077.73 | +0.20% | -5.12% | -3.62 | -5.93% | 53 | 36.0% | 0.34 | ACTIVE |
| 32 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,462.18 | 0.00 | -1.15% | -5.38% | -3.88 | -6.08% | 101 | 31.2% | 0.39 | ACTIVE |
| 33 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,446.21 | 1.11 | -1.28% | -5.54% | -4.04 | -9.05% | 31 | 7.7% | 0.19 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,411.01 | 7,993.13 | +0.20% | -5.89% | -4.39 | -8.27% | 21 | 0.0% | 0.00 | ACTIVE |
| 35 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,377.64 | 1,920.99 | -1.64% | -6.22% | -4.72 | -6.59% | 16 | 0.0% | 0.00 | ACTIVE |
| 36 | llm_macro | 2. Mean Reversion (RSI / Bollinger) | 코딩 기반 (27) | 9,214.36 | 0.01 | -1.74% | -7.86% | -6.36 | -9.55% | 109 | 32.7% | 0.35 | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략 그룹 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중간값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰비용 ($) | 총 거부 건수 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **코딩 기반 (27)** | 27 | -0.40% | -1.83% | -1.14% | 749 | 38.44 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.15% | -2.34% | -1.74% | 73 | 19.84 | 3 |
| **공시 스타일 학습 (2)** | 2 | -0.86% | -4.98% | -4.98% | 54 | 43.33 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -0.67% | -3.32% | -3.08% | 110 | 53.98 | 23 |

- **분석 요약**: 코딩 기반 전략군은 크로스 섹셔널 숏 리버설(+1.64%) 같은 방어적/역발상 전략이 선전했으나, 평균회귀 및 롱 편향 전략의 부진으로 전체 평균 수익률은 `-1.83%`를 기록했습니다. LLM 그룹은 현금 비중 유지 및 선별적 대응으로 상대적으로 안정적인 일간 변동성(`-0.15%`)을 보였습니다. 공시 스타일 학습 그룹은 최근 대형주 조정 여파로 부진(-4.98%)을 면치 못했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **레짐 점수 (Regime Score)**: `1` (RISK-OFF 국면 판정)
- **레짐 플래그 (Regime Flags)**: C1 (`false`), C2 (`false`), C3 (`false`), C4 (`true`)
- **슬롯 및 노출도 (Slots & Heat)**: 사용 슬롯 `0개`, 현재 히트(Heat) 금액 `$0.0` (한도 `$350.0`), 자기자본 대비 히트 비율 `0.0%` (한도 `3.5%`).
- **당일 행동 코드**: 당일 13개 사이클 모두 `SKIP_REGIME_OFF` 코드를 반환하며 신규 진입을 엄격히 차단함.
- **가설 검증 결과**: 14번 `claude_rmp` 에이전트는 시장 레짐이 `RISK-OFF` 상태(C4 플래그 활성화)일 때 잔차 모멘텀과 풀백 기준을 만족하더라도 무조건 신규 매매를 유보하도록 설계된 방어 로직을 정확히 준수하였습니다. 이로 인해 당일 변동성 장세에서 추가적인 손실 없이 자본을 완벽히 보존(`0.0%` 일간 수익률, 누적 `+0.00%`)하여 리스크 관리 가설을 충실히 입증했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 체결 내역 (Notable Fills)
- **1. Trend Follower (`coded_trend`)**: TMO, TLT, PEP 등에서 20-SMA 하향 이탈에 따른 손절 및 트렌드 청산 실행 (`realized_pnl` 대부분 마이너스 기록).
- **2. Mean Reversion (`coded_mean_rev`)**: XOM, XLE, ABBV, MSFT 등에서 밴드 하단 및 과매도(RSI 10 이하) 구간 진입 후 스톱로스 및 반등 청산 다수 발생.
- **10. Random Trader (`ctrl_random`)**: 무작위 제어 매매 중 최대 포지션 한도 도달로 인한 신규 진입 거부 발생.

### 6.2 리스크 거부 및 제약 조건 위반 감사 (Rejections)
- **10. Random Trader (`ctrl_random`)**: 총 3회의 `BUY` 주문이 `Max open positions (5) reached` 사유로 거부됨 (`2026-12-15T18:32:27Z`, `19:34:47Z`, `20:01:11Z`).
- **기타 에이전트**: 시스템 전체에서 위험 한도 초과나 강제 청산(Circuit Breaker / Blown up)으로 인한 거부는 발생하지 않음.

### 6.3 마찰 비용 상위 에이전트 (Friction Audit)
1. **2. Mean Reversion (RSI / Bollinger)**: 총 마찰비용 `$163.49` (초기 자금 대비 `1.63%`, 총 109회 체결).
2. **10. Random Trader (Luck Control)**: 총 마찰비용 `$144.71` (초기 자금 대비 `1.45%`, 총 101회 체결).
3. **4. Sector ETF Rotation**: 총 마찰비용 `$128.65` (초기 자금 대비 `1.29%`, 총 92회 체결).

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 모니터링 대상 종목 및 지표
- **SPY `$692.71` 및 QQQ `$631.26`**: 단기 과매도 구간(SPY RSI 28.1)에서 기술적 반등 여부 또는 하향 지지선 이탈 여부 관찰.
- **방어 자산 동향**: 금(GLD, RSI 77.2)의 과열 해소 여부 및 국채(TLT) 금리 안정화 시그널 모니터링.

### 7.2 서킷 브레이커 주의 군 (Circuit Breaker Watch)
- **2. Mean Reversion (RSI / Bollinger)**: 자산 `$9,214.36`, 누적 손실 `-7.86%`, 서킷 브레이커 버퍼 `0.52% pp` 남음 (손실 확대 시 `-3%` 일일 한도 및 누적 `-10%` 탈락 위험 밀착 모니터링 필요).
- **12. Congress Style (`style_congress`)**: 자산 `$9,446.21`, 누적 손실 `-5.54%`, 서킷 브레이커 버퍼 `1.31% pp`.
- **25. Mega-Cap Top-5 Buy & Hold (`megacap5_hold`)**: 자산 `$9,692.37`, 누적 손실 `-3.08%`, 서킷 브레이커 버퍼 `1.71% pp`.
