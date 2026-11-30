# 00. 학습 로드맵: 이 프로젝트를 어떤 순서로 이해할 것인가

이 문서 묶음은 "퀀트가 무엇인가"나 "파이썬 문법"은 건너뜁니다. 대신 **이 저장소의 코드가 왜 이렇게 생겼는지**를 처음부터 차례로 설명합니다. 각 문서는 같은 순서를 따릅니다.

> 직관(비유) → 숫자 예시 → 코드 위치 → 함정과 대안

## 1. 전체 그림: 데이터가 판정이 되기까지

```
 [data/]            [strategies/]           [backtest/engine.py]         [backtest/validation.py]       [agent/]
 1분봉 OHLCV  ──▶  목표 비중 w[t]  ──▶  수익 = w[t-1] × r[t] − 비용  ──▶  워크포워드 OOS + DSR/PBO/무작위  ──▶  판정 + 리포트
 (뉴욕시간, 정규장)  (-1 ~ +1, 봉마다)     (타이밍 규칙을 강제)              (과최적화 검사)                  (PROMISING/REJECT)
```

모든 전략은 **"매 봉 종가 시점에 내가 들고 싶은 비중"**이라는 표 하나만 만듭니다. 주문, 체결, 수익 계산은 전략이 하지 않고 엔진이 합니다. 이렇게 나누면 미래 정보 누수를 엔진 한 곳에서만 막으면 됩니다. 01번 문서의 주제입니다.

## 2. 읽는 순서

| 순서 | 문서 | 다루는 질문 | 같이 볼 코드 |
|---|---|---|---|
| 1 | [01_timing_and_lookahead.md](01_timing_and_lookahead.md) | 언제 결정하고 언제 수익이 나는가? 미래를 훔쳐보는 7가지 방법 | `backtest/engine.py`, `tests/test_no_lookahead.py` |
| 2 | [02_costs.md](02_costs.md) | bp 계산, 손익분기 비용, 왜 기본값을 일부러 비싸게 잡았나 | `backtest/costs.py` |
| 3 | [03_backtest_engine.md](03_backtest_engine.md) | 엔진 30줄을 한 줄씩 | `backtest/engine.py`, `strategies/base.py` |
| 4 | [04_validation.md](04_validation.md) | 운과 실력을 어떻게 구분하나 (워크포워드, DSR, PBO, 무작위 쌍둥이, t>3) | `backtest/validation.py`, `backtest/metrics.py` |
| 5 | [05_strategies.md](05_strategies.md) | 전략 5종의 논리, 규칙, 코드, 결과 | `strategies/*.py`, `features/*.py` |
| 6 | [06_agent_and_next_steps.md](06_agent_and_next_steps.md) | 에이전트가 판정을 내리는 방식, 새 전략 추가법, 실데이터 계획, 연습문제 | `agent/*.py` |

논문 쪽 근거는 [../quant_context.md](../quant_context.md)에 있습니다. 학습 문서에서 "(컨텍스트 B1)"처럼 표시하면 그 문서의 해당 절을 뜻합니다.

## 3. 최소한의 용어 (이 문서들에서 정확히 이 뜻으로 씀)

- **bp(베이시스 포인트)**: 0.01%. 가격 $600의 1bp는 6센트다.
- **봉(bar)**: 1분 동안의 시가·고가·저가·종가·거래량. 이 저장소는 봉에 **시작 시각**을 붙인다. 15:59 봉 = 15:59:00~15:59:59.
- **비중(weight)**: 자본 대비 포지션 크기. +1 = 자본 100%만큼 매수, −0.5 = 50%만큼 공매도.
- **회전율(turnover)**: 하루 동안 비중이 바뀐 양의 절댓값 합. 0→+1→0이면 2.
- **Sharpe**: 일수익률 평균 ÷ 일수익률 표준편차 × √252. "변동성 1단위당 수익". 연 Sharpe 1이면 1년 중 손실 연도가 대략 6번 중 1번꼴이다.
- **IS / OOS**: In-Sample(파라미터를 고른 구간) / Out-of-Sample(고른 뒤 처음 보는 구간). **리포트의 모든 성과는 OOS다.**

## 4. 처음 1시간에 할 일

```bash
pip install -e ".[dev]"
pytest -q                                              # 39개 통과 확인
quantlab run --config configs/synthetic_demo.json     # 효과를 심어 둔 데이터
quantlab run --config configs/synthetic_null.json     # 효과가 없는 데이터
```

그다음 `reports/synthetic_demo/<시각>/report.md`와 `reports/synthetic_null/<시각>/report.md`의 판정표를 나란히 놓고 보세요. 04번 문서가 이 두 표를 한 칸씩 해설합니다.

## 5. 수학은 어디까지 필요한가 (인스타그램 #13, #14, #17 정리)

이 프로젝트를 **이해**하는 데 필요한 것과 **확장**하는 데 필요한 것을 나눴습니다.

| 단계 | 필요한 것 | 이 저장소에서 쓰이는 곳 | 추천 자료 (게시물에서 언급된 것) |
|---|---|---|---|
| 이해 | 평균·분산·표준편차, 정규분포의 누적확률 Φ | Sharpe, PSR, DSR | Blitzstein & Hwang *Introduction to Probability* 1~5장 |
| 이해 | 선형회귀와 t-통계량 | Gao 회귀, HAR, t>3 기준 | 같은 책 + 아무 회귀 교재 |
| 확장 | 시계열: AR(1), 정상성, 공적분 | OU 반감기, Engle-Granger | Tsay *Analysis of Financial Time Series* |
| 확장 | 상태공간 모형 (칼만 필터, HMM) | `kalman_hedge_ratio`, `GaussianHMM` | 칼만은 블로그 수준으로 충분, HMM은 Rabiner(1989) 튜토리얼 |
| 확장 | 최적화와 선형대수 | GARCH 최대우도, 포트폴리오 결합 | Strang 선형대수, Boyd *Convex Optimization* |
| 불필요 | 확률미적분, PDE, 측도론 | 옵션 가격결정용. 이 프로젝트에는 옵션이 없다 | Shreve (나중에) |

인스타그램 #12의 Huff *How to Lie with Statistics*와 Hand *Dark Data*는 수식이 없지만 04번 문서의 정신과 같습니다. "좋아 보이는 숫자를 어떻게 의심할 것인가"를 다룹니다. 먼저 읽어도 좋습니다.

## 6. 이 문서들이 약속하는 것과 약속하지 않는 것

- **약속함:** 코드의 모든 수식에 숫자 예시가 있고, 모든 전략에 "이게 안 되는 이유" 목록이 있다.
- **약속하지 않음:** 돈을 버는 전략. 합성 데이터에서 `PROMISING`이 나온 것은 **우리가 그 효과를 심었기 때문**이다. 실제 시장에서 같은 판정이 나올지는 아무도 모른다. 05번 문서가 각 전략에 대해 실제 논문 수치와 그 한계를 함께 적어 두었다.
