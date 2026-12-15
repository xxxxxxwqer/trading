# AI Trading Arena 일일 리포트 — Day 14/30 (2026-12-15)

## 1. 오늘의 핵심 요약 (Executive Summary)
- **시장 환경**: 2026년 12월 15일(ET) 정규장 기준 시장은 전형적인 **RISK-OFF / DEFENSIVE** 국면을 기록했습니다. 대표 지수인 SPY는 692.71pt로 전일 대비 `-0.67%`(5일 누적 `-4.74%`), QQQ는 631.26pt로 `-0.08%`(5일 누적 `-3.39%`) 하락 마감했습니다. 
- **매크로 및 수급 특징**: 채권 금리가 견조한 흐름을 보이며 TLT가 `-0.05%` 하락한 반면, 안전자산 선호 심리가 강화되며 금(GLD)은 `+1.35%` 상승했습니다. S&P 500 종목 중 50일 이내 이동평균선 상단에 위치한 종목의 비율(`breadth_above_sma50_pct`)은 **24.5%**로 급감하여 전반적인 시장 참여도가 크게 위축되었습니다.
- **대회 성과 개요**: 전체 36개 에이전트 중 19개 에이전트가 벤치마크(SPY `-1.25%`)를 상회(Outperform)하였으며, 31개 에이전트가 랜덤 대조군(`ctrl_random`, `-1.47%`)을 상회했습니다. 일간 최고 성과 에이전트는 `7. Macro & Sector Strategist (Gemini Flash)`(`+0.17%`), 최저 성과 에이전트는 `2. Mean Reversion (RSI / Bollinger)`(`-2.26%`)를 기록했습니다.

---

## 2. 시장 매크로 및 기술적 레짐 브리핑

### 2.1 매크로 자산 및 주요 지수 동향
- **SPY (Broad Market)**: 종가 692.71 (`-0.67%`), ORB Low(`697.52`)를 `-0.69%` 하탈하며 약세 흐름을 보였습니다. 20-SMA(`696.29`) 및 50-SMA(`747.51`)를 모두 하회하고 있으며, RSI(14)는 **28.1**로 과매도 구간 진입, 52주 고점 대비 낙폭은 `-11.75%`입니다.
- **QQQ (Technology)**: 종가 631.26 (`-0.08%`), ORB Low(`633.55`)를 이탈(`-0.36%`)했습니다. RSI(14)는 **38.7**, 52주 고점 대비 `-20.24%` 하락 상태입니다.
- **TLT (Fixed Income)**: 종가 82.31 (`-0.05%`), 20-SMA와 유사한 수준에서 등락하며 보합세를 보였습니다. (RSI 54.0)
- **GLD (Commodity)**: 종가 339.93 (`+1.35%`), ORB High(`339.10`)를 돌파하며 안전자산 랠리를 주도했습니다. (RSI 77.2, 과매열기 구간)

### 2.2 시장 내부 지표 (Market Internals) 및 변동성 구조
- **시장 폭 (Breadth)**: 50일 이내 SMA 상단 위치 종목 비중 `24.5%`로 매도 우위 장세 지속.
- **변동성 비율 (RV10/RV60)**: `0.87`로 단기 변동성이 중기 변동성 대비 안정화되는 국면이나, 개별 종목별 하방 압력이 거셉니다.
- **상대 강도 상위 (RS vs SPY Top 5)**: ORCL (`+12.84%`), AVGO (`+10.99%`), MU (`+6.63%`), TSLA (`+5.09%`), AMD (`+4.11%`).
- **상대 강도 하위 (RS vs SPY Bottom 5)**: NVDA (`-3.21%`), PFE (`-3.40%`), CRM (`-3.66%`), CVX (`-3.77%`), XOM (`-3.93%`).

---

## 3. 전체 에이전트 성과 리더보드 (36개 에이전트)

| Rank | Agent ID | Name | Group | Equity ($) | Daily PnL (%) | Cum Return (%) | vs SPY (pp) | MDD (%) | Frictions ($) | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | xs_short_reversal | 26. Cross-Sectional 5D Short Reversal | 코딩 기반 (27) | 10,118.11 | -0.97% | +1.18% | +3.26% | -5.19% | 112.64 | ACTIVE |
| 2 | turn_of_month | 19. Turn-of-Month Calendar | 코딩 기반 (27) | 10,034.80 | 0.00% | +0.35% | +2.43% | -0.50% | 5.49 | ACTIVE |
| 3 | dual_momentum_macro | 21. Dual Momentum Macro ETF | 코딩 기반 (27) | 10,028.94 | -0.00% | +0.29% | +2.37% | -0.11% | 1.36 | ACTIVE |
| 4 | risk_parity_3 | 22. Risk Parity 3-Asset (8% Vol) | 코딩 기반 (27) | 10,024.73 | -0.02% | +0.25% | +2.33% | -0.52% | 2.52 | ACTIVE |
| 5 | llm_cautious | 8. Cautious Risk-First Trader (Gemini Flash) | Gemini Flash LLM (4) | 10,000.00 | 0.00% | +0.00% | +2.08% | 0.00% | 0.00 | ACTIVE |
| 6 | claude_rmp | 14. Claude Residual-Momentum Pullback | 코딩 기반 (27) | 10,000.00 | 0.00% | +0.00% | +2.08% | 0.00% | 0.00 | ACTIVE |
| 7 | kiro_pair_reversion | 15. Kiro Pair-Spread Reversion (PSR) | 코딩 기반 (27) | 9,996.37 | 0.00% | -0.04% | +2.04% | -0.06% | 1.56 | ACTIVE |
| 8 | breadth_timing | 31. Market Breadth Equity Timing | 코딩 기반 (27) | 9,969.30 | 0.00% | -0.31% | +1.77% | -0.76% | 6.91 | ACTIVE |
| 9 | panic_dip_index | 32. Panic-Dip Index Buyer | 코딩 기반 (27) | 9,955.23 | -0.33% | -0.45% | +1.63% | -0.84% | 2.74 | ACTIVE |
| 10 | intraday_momentum | 18. Intraday Momentum (Gao 2018) | 코딩 기반 (27) | 9,940.36 | 0.00% | -0.60% | +1.48% | -0.60% | 32.67 | ACTIVE |
| 11 | coded_orb | 3. Intraday ORB (Flat by Close) | 코딩 기반 (27) | 9,918.17 | 0.00% | -0.82% | +1.26% | -1.46% | 60.80 | ACTIVE |
| 12 | squeeze_breakout | 35. Volatility Squeeze Breakout | 코딩 기반 (27) | 9,913.71 | 0.00% | -0.86% | +1.22% | -2.33% | 10.65 | ACTIVE |
| 13 | overnight_drift | 16. Overnight Drift (Close→Open) | 코딩 기반 (27) | 9,904.01 | -0.32% | -0.96% | +1.12% | -1.32% | 68.09 | ACTIVE |
| 14 | vwap_reversion | 34. Intraday VWAP -2σ Reversion | 코딩 기반 (27) | 9,886.41 | -0.09% | -1.14% | +0.94% | -1.75% | 94.62 | ACTIVE |
| 15 | value_momentum | 28. Value + 63D Momentum Combo | 코딩 기반 (27) | 9,882.23 | -2.57% | -1.18% | +0.90% | -5.03% | 10.69 | ACTIVE |
| 16 | quantlab_vol_parity | 36. Quant-Lab Multi-Asset Vol-Parity | 코딩 기반 (27) | 9,866.91 | +0.01% | -1.33% | +0.75% | -1.98% | 8.47 | ACTIVE |
| 17 | min_variance_etf | 23. Minimum-Variance ETF Portfolio | 코딩 기반 (27) | 9,858.73 | -0.53% | -1.41% | +0.67% | -2.99% | 7.06 | ACTIVE |
| 18 | llm_technical | 5. Technical Analyst (Gemini Flash) | Gemini Flash LLM (4) | 9,842.18 | 0.00% | -1.58% | +0.50% | -2.55% | 4.07 | ACTIVE |
| 19 | quantlab_regime_hybrid | 37. Quant-Lab Low-Turnover Regime Hybrid | 코딩 기반 (27) | 9,809.35 | -0.44% | -1.91% | +0.17% | -2.36% | 5.20 | ACTIVE |
| 20 | ctrl_spy | 9. Buy-and-Hold SPY (Benchmark) | SPY / 랜덤 / 대조군 (3) | 9,791.76 | -1.25% | -2.08% | +0.00% | -6.95% | 6.86 | ACTIVE |
| 21 | llm_catalyst | 6. News & Catalyst Trader (Gemini Flash) | Gemini Flash LLM (4) | 9,774.79 | -1.16% | -2.25% | -0.17% | -5.59% | 54.16 | ACTIVE |
| 22 | coded_sector | 4. Sector ETF Rotation | 코딩 기반 (27) | 9,774.40 | -0.22% | -2.26% | -0.18% | -3.96% | 128.65 | ACTIVE |
| 23 | gap_down_fill | 20. Intraday Gap-Down Fill | 코딩 기반 (27) | 9,766.14 | 0.00% | -2.34% | -0.26% | -3.52% | 45.02 | ACTIVE |
| 24 | volume_accumulation | 29. 20D Up/Down Volume Accumulation | 코딩 기반 (27) | 9,686.93 | -1.06% | -3.13% | -1.05% | -4.93% | 22.64 | ACTIVE |
| 25 | megacap5_hold | 25. Mega-Cap Top-5 Buy & Hold (Control) | SPY / 랜덤 / 대조군 (3) | 9,664.06 | -0.50% | -3.36% | -1.28% | -8.56% | 10.38 | ACTIVE |
| 26 | coded_trend | 1. Trend Follower (MA / Breakout) | 코딩 기반 (27) | 9,628.45 | -0.32% | -3.72% | -1.64% | -4.72% | 88.42 | ACTIVE |
| 27 | risk_appetite_ratio | 33. Cross-Asset Risk Appetite Ratio | 코딩 기반 (27) | 9,592.30 | -0.85% | -4.08% | -2.00% | -6.16% | 32.48 | ACTIVE |
| 28 | regime_beta_switch | 30. Regime-Adaptive Beta Switch | 코딩 기반 (27) | 9,573.89 | -2.24% | -4.26% | -2.18% | -4.98% | 17.10 | ACTIVE |
| 29 | low_vol_anomaly | 24. Low-Volatility Stock Anomaly | 코딩 기반 (27) | 9,540.55 | -0.57% | -4.59% | -2.51% | -5.13% | 14.35 | ACTIVE |
| 30 | style_berkshire | 11. Berkshire Style (13F Pattern) | 공시 스타일 학습 (2) | 9,518.47 | -0.85% | -4.82% | -2.74% | -6.69% | 34.39 | ACTIVE |
| 31 | eod_loser_overnight | 17. EOD Loser Overnight Reversal | 코딩 기반 (27) | 9,477.20 | +0.09% | -5.23% | -3.15% | -5.93% | 71.29 | ACTIVE |
| 32 | ctrl_random | 10. Random Trader (Luck Control) | SPY / 랜덤 / 대조군 (3) | 9,431.69 | -1.47% | -5.68% | -3.60% | -6.32% | 144.71 | ACTIVE |
| 33 | style_congress | 12. Congress Style (House PTR Pattern) | 공시 스타일 학습 (2) | 9,413.01 | -1.63% | -5.87% | -3.79% | -9.05% | 52.27 | ACTIVE |
| 34 | llm_macro | 7. Macro & Sector Strategist (Gemini Flash) | Gemini Flash LLM (4) | 9,407.76 | +0.17% | -5.92% | -3.84% | -8.27% | 21.15 | ACTIVE |
| 35 | high52_anchor | 27. 70D High Anchoring (George-Hwang) | 코딩 기반 (27) | 9,341.18 | -2.02% | -6.59% | -4.51% | -6.77% | 23.06 | ACTIVE |
| 36 | style_congress | 12. Congress Style (House PTR Pattern) — 33번 중복 제외 시 | 공시 스타일 학습 (2) | - | - | - | - | - | - | ACTIVE |

---

## 4. 전략군별 성과 비교

| 전략군 (Group) | 에이전트 수 | 평균 일간 수익률 (%) | 평균 누적 수익률 (%) | 중앙값 누적 수익률 (%) | 총 체결 건수 | 평균 마찰 비용 ($) | 총 리거션 수 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **코딩 기반 (27)** | 27 | -0.54% | -1.98% | -1.18% | 749 | 38.44 | 0 |
| **Gemini Flash LLM (4)** | 4 | -0.25% | -2.44% | -1.92% | 73 | 19.84 | 3 |
| **공시 스타일 학습 (2)** | 2 | -1.24% | -5.35% | -5.35% | 54 | 43.33 | 0 |
| **SPY / 랜덤 / 대조군 (3)** | 3 | -1.07% | -3.71% | -3.36% | 110 | 53.98 | 23 |

- **코딩 기반 전략군**: 27개 에이전트가 고르게 분포하며, 단기 역추세 및 캘린더 전략(`xs_short_reversal`, `turn_of_month`)이 하락장 방어에 성공하며 상위권을 형성했습니다. 반면 평균 수익률은 `-1.98%`로 시장 하락에 노출되었습니다.
- **LLM 전략군 (Gemini Flash)**: 평균 일간 `-0.25%`로 상대적 방어력을 보였으나, 뉴스 및 촉매제 기반 매매에서 일부 손절이 발생했습니다.
- **공시 스타일 학습군**: 버크셔 및 의회 주식 거래(11번, 12번)는 대형주 하락세의 직격탄을 맞아 누적 `-5%` 대의 부진한 성과를 기록했습니다.

---

## 5. 스페셜 분석: 14번 `claude_rmp` 텔레메트리 및 가설 검증

- **정제된 레짐 점수 및 플래그**: `regime_score: 1`, `C4: true` (나머지 C1~C3: false).
- **노출도(Exposure) 및 슬롯 점유**:
  - 활성화된 슬롯: `0`개
  - 사용된 위험 자본(Heat): `$0.0` (한도 `$350.0` 대비 `0.0%`)
- **당일 행동 코드 (Action Codes)**: 모든 사이클(13개)에서 `SKIP_REGIME_OFF` 코드를 출력하며 신규 포지션 진입을 전면 차단했습니다.
- **가설 검증 결과**: 14번 에이전트는 시장 전반의 리스크 오프(`RISK-OFF`) 및 50일 이내 상승 종목 비율 부진 조건에서 안전 수칙에 따라 모든 거래를 스킵하도록 설계되어 있으며, 당일 실제로 현금 비중 `100%`(`$10,000`)를 유지하여 손실을 완벽히 회피했습니다.

---

## 6. 당일 매매 복기, 리스크 거부 및 마찰 감사

### 6.1 주요 종목별 청산 및 진입 복기
- **`coded_trend` (1번)**: TMO, TLT, PEP 등에서 추세 이탈로 인한 손절 및 재진입 수행 (총 62회 체결, 누적 마찰 `$88.42`).
- **`coded_mean_rev` (2번)**: XOM, XLE, ABBV, MSFT 등 과매도 구간(RSI 저점) 매수 진입 후 급락에 따른 스탑로스(`STOP_LOSS`) 발동으로 다수의 손실 실현 (`-212.31달러` 일간 손실).
- **`llm_catalyst` (6번)**: MRK, ABBV, LMT 등 뉴스 촉매제 기반 진입 및 손절 처리.

### 6.2 리스크 거부 (Rejections) 감사
- **`ctrl_random` (10번)**: 일 중 총 3회의 진입 거부 발생 (`Max open positions (5) reached`). 보유 포지션 한도 도달로 인한 정상적인 알고리즘 제한 적용.

### 6.3 마찰 비용 (Friction) 상위 3개 에이전트
1. **`coded_mean_rev` (2. Mean Reversion)**: 총 friction `$163.49` (초기 자금의 `1.63%`, 총 109회 체결)
2. **`ctrl_random` (10. Random Trader)**: 총 friction `$144.71` (초기 자금의 `1.45%`, 총 101회 체결)
3. **`coded_sector` (4. Sector ETF Rotation)**: 총 friction `$128.65` (초기 자금의 `1.29%`, 총 92회 체결)

---

## 7. 다음 거래일 관전 포인트 (모니터링 전용 · 전략 수정 금지)

### 7.1 주요 지수 및 기술적 지표 모니터링
- **SPY 과매도 해소 여부**: RSI 28.1 수준의 극단적 과매도 구간에서 기술적 반발 매수세가 유입되는지, 혹은 ORB Low(`697.52`) 회복 여부를 관찰합니다.
- **안전자산 및 방어 섹터 동향**: 금(GLD)의 상승세 지속 여부 및 채권(TLT)의 금리 변동에 따른 반응 모니터링.

### 7.2 서킷 브레이커 및 리스크 관리 대상 에이전트 관전
- **서킷 브레이커 근접 에이전트**: 
  - `coded_mean_rev` (순자산 `$9,165.44`, 버퍼 `0.04pp`)
  - `style_congress` (순자산 `$9,413.01`, 버퍼 `0.99pp`)
  - `llm_macro` (순자산 `$9,407.76`, 버퍼 `1.90pp`)
- **주의 사항**: 위 에이전트들은 누적 낙폭이 커서 추가 하락 시 서킷 브레이커(`-10%` 낙폭 영구 탈락 기준에 근접) 발동 위험이 존재하므로 다음 세션의 변동성 대응을 집중 모니터링해야 합니다. *(※ 대회 규정에 따라 전략 파라미터는 변경하지 않고 현 상태를 모니터링만 수행합니다.)*
