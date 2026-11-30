# 06. 리서치 에이전트, 새 전략 추가, 실데이터 계획, 연습문제

## 1. 에이전트는 무엇을 하는가 (그리고 하지 않는가)

`agent/pipeline.py`의 `ResearchAgent`는 **사람이 손으로 하던 연구 절차를 순서대로 자동 실행**합니다. 스스로 전략을 지어내거나 주문을 내지 않습니다.

```
ResearchAgent.run()
 ├─ load()                     설정된 소스에서 종목·페어 데이터 로드 + validate_bars()
 ├─ for 전략 in cfg.strategies:
 │    evaluate()               종목마다(페어는 한 쌍으로) walk_forward() 실행
 │     └─ _score()             요약통계, 비용 스트레스, DSR(누적 시도 횟수), PBO, 무작위 쌍둥이
 │          ├─ _verdict()      CRITERIA 6개 + OOS 일수 → PROMISING / REJECT / INSUFFICIENT_DATA + 이유
 │          └─ _append_trials()  trials.jsonl에 시도 기록 (다음 전략의 DSR 기준이 올라감)
 ├─ write_report()             report.md / report.json / equity.png
 └─ (선택) narrate()           Claude가 report.json을 읽고 한국어 비평 → commentary_ko.md
```

### 왜 "LLM이 매매하는 에이전트"가 아닌가

인스타그램 #15("Claude 에이전트가 매매 신호를 낸다")와 #16("분석만 하게 하라")이 반대 방향을 가리킵니다. 이 저장소는 #16을 따랐습니다. 이유는 세 가지입니다.

1. **기억 누수(컨텍스트 A7):** LLM은 학습 데이터에 포함된 과거 가격과 뉴스를 알고 있습니다. 과거 구간에서 LLM이 내린 판단은 "예측"이 아니라 "회상"일 수 있습니다. 백테스트로 검증할 방법이 없습니다.
2. **재현성:** 같은 입력에 다른 답이 나올 수 있어 DSR의 시도 횟수를 셀 수 없습니다.
3. **비용:** 1분마다 API를 호출하면 하루 390번입니다.

그래서 LLM은 **이미 계산된 숫자를 읽고 비평하는 역할**만 맡습니다(`agent/llm.py`). 시스템 프롬프트가 매수·매도 추천과 가격 예측을 금지합니다.

### 설정 파일 필드 (`ResearchConfig`)

| 필드 | 기본값 | 설명 |
|---|---|---|
| `source` | `"synthetic"` | `synthetic` / `yahoo` / `alpaca` / `local` |
| `source_kwargs` | `{}` | 소스별 옵션. 합성: `momentum_beta`, `seed`. Alpaca: `feed`. 로컬: `root` |
| `symbols` | `["SPY"]` | 단일 종목 전략을 돌릴 종목들 |
| `pair` | 없음 | 페어 전략용 `[Y, X]` |
| `start`, `end`, `interval` | | 기간과 봉 간격(`1min`, `5min`, `60min` 등) |
| `strategies` | 3종 | `quantlab list`의 이름들 |
| `train_days`, `test_days` | 120, 40 | 워크포워드 창 |
| `commission_per_share`, `slippage_bps` | 0.0035, 1.0 | 비용(02번 문서) |
| `out_dir` | `"reports"` | **연구 주제마다 다르게.** 이 폴더의 `trials.jsonl`이 시도 횟수를 기억함 |
| `llm_summary` | false | `--llm`과 같음 |

## 2. 리포트 읽는 순서

1. **판정표** 맨 오른쪽 "OOS days"부터 봅니다. 250 미만이면 나머지 숫자는 참고만 하세요.
2. **2x cost** 열: 0 이하면 다른 숫자는 볼 필요가 없습니다.
3. **break-even bp**: 대상 종목의 실제 편도 비용의 3배를 넘는지 확인합니다.
4. **DSR, PBO, random pct, t-stat**: 04번 문서.
5. **Walk-forward folds 표**: 고른 파라미터가 구간마다 계속 바뀌면 불안정한 신호입니다. IS와 OOS의 차이도 봅니다.
6. **equity.png**: 비용 전(gross)과 후(net) 곡선 사이의 간격이 비용입니다. 간격이 시간이 갈수록 벌어지는 것은 정상입니다. net 곡선이 수평이거나 내려가면 비용이 신호를 먹고 있다는 뜻입니다.
7. **Agent log**: 건너뛴 전략과 그 이유(데이터 부족 등).

## 3. 새 전략 추가하기

모범 예시: [`examples/new_strategy_same_slot.py`](../../examples/new_strategy_same_slot.py)

1. `Strategy`를 상속하고 `name`, `rationale`, `reference`, `param_grid`를 채웁니다.
2. `weights(bars, params, fit_end)`를 구현합니다. **t번 봉 종가까지의 정보만** 씁니다. shift는 하지 않습니다.
3. `tests/test_no_lookahead.py`의 `test_strategy_weights_causal` 목록에 추가하고 `pytest`를 돌립니다.
4. `strategies/__init__.py`의 `REGISTRY`에 등록합니다.
5. **먼저 `configs/synthetic_null.json`(효과 없음)으로 돌려서 REJECT가 나오는지 확인합니다.** 귀무에서 통과하면 누수입니다.
6. 그다음 실데이터로 돌립니다. 새 `out_dir`을 씁니다.

### 직접 겪은 사례: 귀무 데이터에서 Sharpe 1.58

위 예시 전략(HKS 같은 시간대 효과)을 효과가 없는 합성 데이터(seed 11)로 돌렸더니 비용 0 Sharpe가 **1.58**이 나왔습니다. 누수를 의심해서 두 가지를 확인했습니다.

1. 잘라내기 테스트(01번 문서): 통과. 미래 데이터를 쓰지 않습니다.
2. 다른 시드 6개로 같은 실험: −0.97, −0.32, −0.15, 0.25, 0.57, 1.33. 평균은 거의 0이고 ±1 이상 흔들립니다.

결론: **1.58은 운입니다.** 1년 남짓의 OOS에서 실력 0인 전략의 Sharpe가 ±1.5까지 흔들리는 것은 정상입니다. 시드 하나만 보고 결론을 내렸다면 "귀무에서도 Sharpe 1.58이니 엔진에 누수가 있다"고 잘못 판단했을 것입니다. 반대로 실데이터에서 1.58이 나왔다면 "효과가 있다"고 잘못 판단했을 것입니다.

> 숫자 하나가 이상하면 ① 잘라내기 테스트로 누수를 확인하고 ② 같은 실험을 여러 번 반복해 분포를 보세요.

## 4. 실데이터 계획 (본인 PC에서)

| 단계 | 할 일 | 기대할 수 있는 것 |
|---|---|---|
| 1 | `pip install -e ".[yahoo]"` → `quantlab run --config configs/yahoo_60m.json` | 60분봉 약 730일. 장 마감 모멘텀의 거친 근사. OOS가 약 1.5년이라 t>3은 어렵다. **방향(부호)이 논문과 같은지**만 본다 |
| 2 | Alpaca 무료 가입 → 키를 환경변수로 → `configs/alpaca_1m.json` | 1분봉 2019년~. OOS 약 6년. 본 검증 |
| 3 | 2번에서 `source_kwargs`의 `feed`를 `"sip"`으로 바꿔 시도 | 무료 계정도 **15분 이상 지난 과거** SIP(전체 거래소) 데이터를 받을 수 있는 경우가 있다. 거부되면 IEX로 돌아간다 |
| 4 | 같은 전략을 QQQ, IWM, DIA에 | 효과가 SPY 한 종목의 우연인지 확인 |
| 5 | 1~4 결과를 `--llm`으로 비평 받기 | 놓친 함정 점검 |

**IEX 한계를 숫자로:** IEX는 미국 주식 거래량의 약 2~3%를 처리합니다. 가격은 다른 거래소와 차익거래로 연결되어 있어서 대체로 맞습니다. 하지만 **거래량, VWAP, 1분봉의 고가·저가**는 실제와 다릅니다. 그래서 VWAP을 쓰는 `noise_area`와 RVOL을 쓰는 `orb`는 IEX 데이터로 돌리면 결과가 왜곡될 수 있습니다. 종가만 쓰는 `intraday_momentum`이 가장 덜 영향을 받습니다.

## 5. 연습문제

각 문제는 "예상 → 실행 → 왜 그런지 설명" 순서로 하세요. 예상을 먼저 적어 두는 것이 핵심입니다.

**연습 1. 페어 전략을 비용에서 살리기** (모범답안 [`examples/exercise_pairs_turnover.py`](../../examples/exercise_pairs_turnover.py))
진입 임계값을 2 → 3 → 4로 올리면 회전율과 손익분기가 어떻게 바뀌나? entry=4의 결과를 믿어도 되는가? (답은 05번 문서 4절)

**연습 2. 변동성 목표 사이징** (모범답안 [`examples/exercise_delay_and_voltarget.py`](../../examples/exercise_delay_and_voltarget.py))
`NoiseAreaMomentum(sizing="voltarget")`은 Sharpe를 올릴까, 낙폭을 키울까? 합성 2년 결과:

| 사이징 | Sharpe | 최대낙폭 | 하루 회전율 |
|---|---|---|---|
| unit (1배) | 1.21 | −6.7% | 2.06 |
| voltarget (최대 4배) | 1.39 | −11.2% | 3.37 |

Sharpe는 조금 올랐지만 낙폭과 비용이 함께 커졌습니다. 레버리지는 Sharpe를 바꾸지 않습니다. 사이징이 Sharpe를 올리는 경로는 "변동성이 낮을 때 더 많이 걸기"뿐이고, 그 대가로 회전율이 늘어납니다.

**연습 3. 1분 지연** (같은 파일)
장 마감 모멘텀을 0, 1, 5봉 늦게 실행하면? 결과: Sharpe 6.69 → 6.73 → 5.90. 1분 지연은 거의 영향이 없습니다. 심어 둔 효과가 30분에 걸쳐 고르게 나타나기 때문입니다. **실데이터에서 1분 지연만으로 크게 무너지는 전략이 있다면, 그 수익은 진입 직후 몇 분에 몰려 있다는 뜻이고 실전에서 재현하기 어렵습니다.**

**연습 4. 머신러닝으로 확장 (purged k-fold)**
특징 3개(전일 종가→10:00 수익률, 직전 14일 실현변동성, 10:00까지의 RVOL)로 "15:30→16:00 수익률의 부호"를 로지스틱 회귀로 예측하세요. 교차검증은 `validation.purged_kfold_indices(n, 5, label_horizon=1, embargo=5)`를 쓰세요(하루 1샘플 기준). 일반 k-fold와 정확도를 비교하세요. 일반 k-fold가 더 좋게 나오면 그 차이가 누수의 크기입니다. 이 모델의 파라미터(정규화 강도 등)를 고른 횟수도 `trials.jsonl`에 넣어야 합니다.

**연습 5. 손절가 체결**
`orb.py`는 손절을 "그 봉 종가"에 체결합니다. 손절가에 체결하도록 바꾸려면 엔진에 무엇이 필요한가? (힌트: 비중만으로는 체결가를 표현할 수 없습니다. 봉 안의 체결가를 따로 넘기거나, 봉마다 "수익률 보정값"을 더하는 방법이 있습니다.) 바꾼 뒤 결과가 좋아지면 의심하세요. 갭이나 급락 때는 실제로 손절가보다 나쁜 가격에 체결됩니다.

**연습 6. 같은 시간대 효과 (HKS 2010)** ([`examples/new_strategy_same_slot.py`](../../examples/new_strategy_same_slot.py))
템플릿을 `REGISTRY`에 정식 등록하고 테스트를 추가한 뒤 실데이터로 돌리세요. 원 논문은 개별주 **횡단면**(같은 시간대에 어제 많이 오른 종목을 사고 많이 내린 종목을 판다) 결과입니다. 단일 종목 시계열로 근사하면 무엇을 잃는가?

**연습 7. 전략 결합**
`agent/pipeline.py`의 `combine_strategies(daily_returns, shrink=0.1)`는 전략들의 공분산을 축소(Pedersen-Babu-Levine 2021)해서 비중을 정합니다. **학습 구간**의 일수익률로 비중을 정하고 **다음 구간**에 적용하세요. 전체 기간 수익률로 비중을 정하면 그 자체가 미래 정보 누수입니다.

## 6. 다음에 공부할 것

1. 실데이터 결과가 나오면 [../quant_context.md](../quant_context.md)의 해당 논문 "실전 한계" 항목과 비교하기.
2. López de Prado *Advances in Financial Machine Learning* 7장(교차검증), 11장(백테스트의 위험), 14장(백테스트 통계).
3. 이벤트 기반 백테스터로 한 전략을 다시 구현해서 벡터화 엔진 결과와 비교하기(인스타 #6).
4. 종가 경매(MOC) 데이터와 규칙(15:50 주문 마감, 불균형 공시) 조사. Kaggle "Optiver: Trading at the Close"(인스타 #11)가 좋은 출발점입니다.
