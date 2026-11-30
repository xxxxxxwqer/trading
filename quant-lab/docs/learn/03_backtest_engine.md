# 03. 백테스트 엔진을 한 줄씩

엔진은 `src/quantlab/backtest/engine.py`의 `run_backtest()` 하나입니다. 30줄 남짓이지만 이 저장소의 모든 숫자가 여기서 나옵니다.

## 1. 입력과 출력

```python
run_backtest(close, weights, costs=CostModel(), flat_eod=True, delay_bars=0, volume=None) -> BacktestResult
```

| 인자 | 모양 | 뜻 |
|---|---|---|
| `close` | 시각 × 종목 표 | 각 봉의 종가 |
| `weights` | 같은 모양 | 각 봉 **종가 시점에 정한** 목표 비중 |
| `costs` | `CostModel` | 02번 문서 |
| `flat_eod` | bool | 장 마지막 봉에서 강제로 0 (오버나이트 보유 금지) |
| `delay_bars` | int | 결정이 몇 봉 늦게 반영되는지 (지연 시뮬레이션) |

`BacktestResult`는 봉 단위 순수익(`bar_returns`), 비용 차감 전 수익(`bar_gross`), 비용(`bar_costs`), 실제 사용된 비중(`weights`), 그리고 일 단위 표(`daily`: net, gross, cost, turnover)를 담습니다.

## 2. 4봉짜리 예제로 따라가기

아래 표는 실제로 엔진을 돌린 출력입니다(슬리피지 1bp, 수수료 0, `flat_eod=False`).

| 봉 | close | w (결정) | held (보유) | gross | cost | net |
|---|---|---|---|---|---|---|
| 15:57 | 100.0 | 0 | 0 | 0 | 0 | 0 |
| 15:58 | 101.0 | **1** | 0 | 0 | 0.0001 | −0.0001 |
| 15:59 | 102.0 | 1 | **1** | +0.009901 | 0 | +0.009901 |
| 16:00 | 101.5 | **0** | 1 | −0.004902 | 0.0001 | −0.005002 |

한 줄씩 읽으면 이렇습니다.

- **15:58:** 종가 101을 보고 "사자"(w=1)고 결정합니다. 아직 들고 있지 않아서(held=0) 수익은 0입니다. 대신 0→1로 거래했으니 비용 1bp가 나갑니다.
- **15:59:** 직전에 정한 1을 들고 있습니다. 101→102, +0.99%를 법니다.
- **16:00:** 102→101.5, −0.49%를 잃습니다. 이 봉 종가에서 0으로 정했으니(청산) 비용 1bp가 또 나갑니다.

**중요:** 16:00봉에서 w=0으로 정했지만 그 봉의 하락(−0.49%)은 피하지 못합니다. 결정은 봉이 **끝날 때** 하기 때문입니다. 이것이 타이밍 규칙입니다(01번 문서).

## 3. 코드 해설

```python
w = weights.reindex(index=close.index, columns=close.columns).fillna(0.0).astype(float)
```
비중 표를 가격 표와 같은 모양으로 맞춥니다. 전략이 값을 주지 않은 칸은 0(무포지션)입니다.

```python
if delay_bars:
    w = w.groupby(session_dates(w.index)).shift(delay_bars).fillna(0.0)
```
지연 시뮬레이션입니다. **세션별로 묶어서** 밀기 때문에, 15:59에 낸 신호가 다음 날 09:30으로 넘어가는 일이 없습니다.

```python
if flat_eod:
    w.loc[is_last_bar_of_session(w.index)] = 0.0
```
각 세션의 마지막 봉에서 비중을 0으로 만듭니다. 위 예제의 16:00 행과 같습니다. 하루 안에서 끝나는 전략은 이것으로 오버나이트 위험을 지지 않습니다.

```python
ret = close.pct_change().fillna(0.0)
held = w.shift(1).fillna(0.0)
gross = (held * ret).sum(axis=1)
```
**핵심 세 줄입니다.** `held`가 `w`를 한 칸 민 것이라는 점이 전부입니다. 종목이 여럿이면 종목별 기여를 더합니다(`sum(axis=1)`). 페어 전략은 Y 롱 + X 숏의 합이 여기서 계산됩니다.

> 주의: 다음 날 첫 봉의 `ret`에는 **오버나이트 갭**이 들어 있습니다. 하지만 전날 마지막 봉의 `w`가 0이므로 `held`=0이 되어 갭을 먹지 않습니다. `flat_eod=False`로 두면 갭 수익·손실이 들어옵니다.

```python
traded = w.diff(); traded.iloc[0] = w.iloc[0]
cost = (traded.abs() * costs.rate(close, ...)).sum(axis=1)
net = gross - cost
```
비중이 변한 만큼 거래한 것으로 보고 비용을 매깁니다.

```python
daily = DataFrame({
    "net":  (1 + net).groupby(sess).prod() - 1,     # 봉 수익을 복리로 묶어 일수익
    "gross": gross.groupby(sess).sum(),
    "cost":  cost.groupby(sess).sum(),
    "turnover": traded.abs().sum(axis=1).groupby(sess).sum(),
})
```
Sharpe, DSR 같은 모든 통계는 **일 단위**로 계산합니다. 분 단위로 Sharpe를 계산하면 자기상관과 장중 변동성 패턴(U자형) 때문에 숫자가 왜곡됩니다.

## 4. 왜 "벡터화" 엔진인가 (인스타 #6의 이벤트 기반과 비교)

| | 벡터화 (이 저장소) | 이벤트 기반 |
|---|---|---|
| 방식 | 비중 표 전체를 한 번에 계산 | 봉을 하나씩 흘려보내며 주문·체결 처리 |
| 속도 | 1분봉 3년치 전략 1개에 수 초 | 수십 배 느림 |
| 누수 방지 | `shift(1)` 한 곳 + 잘라내기 테스트 | 구조적으로 미래를 볼 수 없음 |
| 약점 | 지정가 주문, 부분 체결, 장중 손절 가격 체결을 표현하기 어려움 | 구현이 길고 버그가 숨기 쉬움 |

그래서 손절이 있는 전략(ORB, 노이즈 영역)은 "그 봉에서 손절가에 닿았으면 **그 봉 종가에** 청산"으로 근사합니다. 실제 손절가보다 불리한 가격일 수도, 유리한 가격일 수도 있습니다. 실전에 가까워질수록 이벤트 기반 시뮬레이터로 다시 검증해야 합니다(06번 연습 5).

## 5. 전략 인터페이스

`strategies/base.py`:

```python
@dataclass
class Strategy:
    name: str; rationale: str; reference: str
    bar: str = "1min"
    n_symbols: int = 1          # 페어는 2
    needs_fit: bool = False     # 학습이 필요한 모델(HMM 등)이면 True
    param_grid: list[dict]      # 워크포워드가 고를 후보들 = DSR의 시도 횟수

    def weights(self, bars: dict[str, DataFrame], params: dict, fit_end=None) -> DataFrame: ...
```

- `rationale`(경제적 근거)와 `reference`(논문)가 **필수 필드**입니다. 근거 없는 전략은 등록할 수 없게 하자는 의도입니다. Arnott-Harvey-Markowitz(2019)의 첫 원칙이 "먼저 경제적 근거를 세워라"입니다(컨텍스트 A1).
- `param_grid`를 일부러 2~4개로 작게 둡니다. 후보가 많을수록 운으로 좋아 보이는 조합이 섞일 확률이 커집니다(04번 DSR).
- `needs_fit=True`이면 워크포워드가 매 구간 `fit_end`를 넘겨 주고, 전략은 그 이전 데이터로만 학습해야 합니다.

## 6. 데이터 계층 요약

- 모든 소스는 `DataSource.fetch(symbol, start, end, interval)` → 뉴욕 시간대, 정규장만, OHLCV 열을 가진 DataFrame을 반환합니다.
- `validate_bars()`가 시간대, 정렬, 고가 ≥ 저가 같은 기본 무결성을 검사합니다. 실데이터에서 이 검사가 실패하면 백테스트를 시작하지 않습니다.
- 받은 데이터는 `data_cache/`에 parquet으로 저장됩니다. Yahoo/Alpaca를 반복 호출하지 않기 위해서입니다. 캐시가 의심되면 폴더를 지우세요.
- 합성 데이터(`data/synthetic.py`)는 U자형 장중 변동성, 2-상태 변동성 국면, 두꺼운 꼬리(Student-t), 그리고 선택적으로 **심어 둔 장 마감 모멘텀**(`momentum_beta`)과 **공적분 페어**(PAIR_A/PAIR_B)를 만듭니다. 정답을 알고 있는 데이터라서 엔진과 검증 도구를 시험하는 데 씁니다.
