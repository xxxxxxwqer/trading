# Colab 실데이터 및 국내 계좌(G2) 검증 리포트 요약 (2026-11-30)

> 연구 전용 백테스트 결과이며 실주문·투자 권유가 아니다.
> 데이터 출처: Yahoo Finance 일봉(`auto_adjust=True`, USD/KRW `KRW=X`), 미 연준 정기 FOMC 일정(`federalreserve.gov`), 일중 분봉은 합성 데이터(`SyntheticSource`, `momentum_beta=0.4`, `seed=7`).

## 1. 15-ETF 다자산 롱온리 TSMOM (`run 20261130-072419`, `yahoo_daily_tsmom_15.json`)
- **기간/표본:** 2007-03-01~2026-10-30, OOS 2009-03~2026-10 (4,446일, OOS 결정 173회, DSR 시도 수 `N=2`)
- **자산 15개:** `SPY, EFA, EEM, VNQ, IEF, TLT, TIP, LQD, GLD, SLV, DBC, USO, UUP, FXE, FXY`
- **판정:** **REJECT** | **G2 (`kr_event`):** **FEASIBLE** (손익분기 147.3 bp >= 16 bp)
- **핵심 지표:** OOS Sharpe 0.70 (`us` 0.70 / `kr_event` 0.67 / `kr_base` 0.58), 2x cost 0.69, CAGR 3.8%, Ann Vol 5.6%, MDD -11.2%, t-stat 2.94 (<= 3.0), DSR 0.99, Random pct 99.9%
- **패시브 쌍둥이 대비:** 쌍둥이 Sharpe **0.83** (> 전략 0.70), beta 0.78, alpha 연 0.5%, **Newey-West alpha t = 0.58** (<= 2.0), 상관 0.73
- **국면(SPY 20일 변동성 3분위):** low Sharpe 0.18 (P&L 11.3%), mid Sharpe 2.03 (P&L 86.6%), high Sharpe 0.05 (P&L 2.0%). 상위 5/10일 제거 Sharpe 0.62 / 0.55.
- **원화 세후(보고 전용, 초기 5,000만 원, `kr_event`, `KRW=X` 5,097세션):**
  - `us_direct`(250만 공제·22%·손실이월 없음): 기말 73,591,604원, 누적 세금 5,240,663원, 세전 CAGR 2.7% -> 세후 2.2%
  - `kr_listed_etf`(15.4%·공제 없음): 기말 69,687,777원, 누적 세금 7,442,784원, 세후 CAGR 1.9% (연 2,000만 초과 연도 없음)
- **결론:** 6-ETF(alpha t 1.01)에 이어 15-ETF(alpha t 0.58)도 REJECT. 사전 약속대로 파라미터 재튜닝 없이 국내 롱온리 ETF 12개월 TSMOM 방향은 종료.

## 2. 저회전 이벤트 전략 (`run 20261130-072437`, `yahoo_daily_events.json`, SPY 2000-01-03~2026-10-30, OOS 6,244일)
### 2-1. `turn_of_month[SPY]` (-1~+3 거래일, 4세션/월)
- **판정:** **REJECT** | **G2 (`kr_event`):** **NOT_FEASIBLE** (손익분기 11.3 bp < 16 bp, `kr_event` Sharpe 0.10 <= 0.5)
- **핵심 지표:** OOS Sharpe 0.31 (`us` 0.31 / `kr_event` 0.10 / `kr_base` -0.44), CAGR 2.1%, MDD -18.5%, t-stat 1.53, 패시브 쌍둥이 Sharpe 0.59, alpha t 0.35 (beta 0.17)
- **발표 전·후 분리 (`2008-01-01`):** pre-2008 Sharpe 0.27 (alpha t 0.23, 1,506일) | post-2008 Sharpe 0.32 (alpha t 0.28, 4,738일)
- **원화 세후(5,000만 원, `kr_event`, `KRW=X` 5,943세션):** `us_direct` 기말 58,812,596원(세금 3,307,165원, 세후 CAGR 0.7%) / `kr_listed_etf` 기말 55,405,842원(세금 6,093,679원, 세후 CAGR 0.4%)

### 2-2. `fomc_drift[SPY]` (정기 FOMC 직전 1일 보유, 연 8회)
- **판정:** **REJECT** | **G2 (`kr_event`):** **NOT_FEASIBLE** (손익분기 11.2 bp < 16 bp, `kr_event` Sharpe 0.14 <= 0.5)
- **핵심 지표:** OOS Sharpe 0.44 (`us` 0.44 / `kr_event` 0.14 / `kr_base` -0.65), CAGR 1.5%, MDD -9.3%, t-stat 2.21, 패시브 쌍둥이 Sharpe 0.59, alpha t 1.71 (beta 0.04)
- **발표 전·후 분리 (`2015-01-01`, Lucca & Moench 2015):**
  - **pre-2015 (2002~2014, 3,269일):** Sharpe **0.83**, CAGR **3.1%**, t-stat **3.00**, MDD -3.7%, **alpha t 2.86**
  - **post-2015 (2015~2026, 2,975일):** Sharpe **-0.04**, CAGR **-0.2%**, t-stat **-0.13**, MDD -9.3%, **alpha t -0.67** (논문 발표 후 완전 소멸)
- **원화 세후(5,000만 원, `kr_event`, `KRW=X`):** `us_direct` 기말 56,333,697원(세금 6,225,905원, 세후 CAGR 0.5%) / `kr_listed_etf` 기말 54,797,446원(세금 7,567,582원, 세후 CAGR 0.4%). 2024년 달러 수익 -2.4%인데 환율 상승(1278->1467)으로 원화 +710만 원 흑자 -> 세금 101만 원 발생(AF3 환차익 과세 실증).

## 3. 기존 일중 분봉 전략 국내 계좌(G2) 실패 예시 (`run 20261130-072452`, `synthetic_intraday_kr_check.json`)
- **설정:** 합성 1분봉 2021-01-04~2023-12-29 (OOS 660일, `momentum_beta=0.4`, `seed=7`), `primary_account="kr_event"`(편도 8.0 bp -> 손익분기 기준 16.0 bp)
- **결과: 5개 일중 전략 모두 G2 `NOT_FEASIBLE`**

| 전략 | 판정 | G2 (`kr_event`) | US Sharpe | `kr_event` Sharpe | `kr_base` Sharpe | 손익분기 bp | 일 회전율 |
|---|---|---|---|---|---|---|---|
| `intraday_momentum[SPY]` | **PROMISING (US account only)** | NOT_FEASIBLE | 6.73 | 3.19 | -6.76 | 13.7 (<16) | 1.55x |
| `intraday_momentum_hmm[SPY]` | **PROMISING (US account only)** | NOT_FEASIBLE | 3.38 | 1.44 | -4.03 | 12.5 (<16) | 0.65x |
| `noise_area[SPY]` | **REJECT** | NOT_FEASIBLE | 0.97 | -1.26 | -6.41 | 4.2 (<16) | 1.62x |
| `orb[SPY]` | **REJECT** | NOT_FEASIBLE | 0.93 | -0.91 | -5.75 | 4.7 (<16) | 1.34x |
| `pairs_kalman[PAIR_B,PAIR_A]` | **REJECT** | NOT_FEASIBLE | -19.74 | -64.46 | -69.84 | 0.7 (<16) | 23.24x |

- **시사점:** 시뮬레이터에 매우 강한 모멘텀(`momentum_beta=0.4`)을 인위적으로 심어 미국 계좌에서 Sharpe 6.73이 나와도, 국내 이벤트 수수료(7bp+슬리피지 1bp, 기준 16bp)에서 손익분기 13.7bp로 G2 `NOT_FEASIBLE`("US account only")에 걸린다. 일반 수수료(25bp)에서는 모든 일중 전략이 대폭 손실로 전환된다.
