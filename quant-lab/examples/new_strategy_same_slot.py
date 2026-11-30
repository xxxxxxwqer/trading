"""새 전략 추가 템플릿 + 연습 6: Heston, Korajczyk & Sadka (2010) "같은 시간대" 효과.

가설: 어제 10:00~10:30에 오른 종목은 오늘 10:00~10:30에도 오르는 경향이 있다
(기관이 매일 같은 시각에 나눠서 주문을 내기 때문). 원 논문은 개별주 횡단면이고, 여기서는 단일 종목 시계열 근사다.

새 전략을 만드는 4단계:
  1. Strategy를 상속하고 name, rationale, reference, param_grid를 채운다 (근거 없는 전략 금지).
  2. weights(bars, params, fit_end) -> DataFrame: t번 봉 종가까지의 정보만으로 비중을 만든다. shift는 엔진이 한다.
  3. tests/test_no_lookahead.py의 test_strategy_weights_causal 목록에 추가한다.
  4. REGISTRY에 등록하면 `quantlab run --strategies same_slot`으로 에이전트가 평가한다.

실행: python examples/new_strategy_same_slot.py   (합성 데이터, 약 1분)
"""
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from quantlab.backtest import CostModel
from quantlab.backtest.validation import walk_forward
from quantlab.data import SyntheticSource
from quantlab.data.calendar import session_dates
from quantlab.features.intraday import same_slot_lag_return
from quantlab.strategies import REGISTRY, Strategy

warnings.simplefilter("ignore")


@dataclass
class SameSlotMomentum(Strategy):
    name: str = "same_slot"
    rationale: str = ("Institutions split large orders across days at the same time of day, so a slot's "
                      "return tends to repeat in the same slot on following days.")
    reference: str = "Heston, Korajczyk & Sadka (2010) JF 65(4)"
    param_grid: list[dict] = field(default_factory=lambda: [
        {"slot": "30min", "lag_days": 1, "min_abs": 0.0},
        {"slot": "30min", "lag_days": 1, "min_abs": 0.001},
    ])

    def weights(self, bars, params, fit_end=None):
        out = {}
        for sym, df in bars.items():
            lag = same_slot_lag_return(df, params["slot"], params["lag_days"])   # 30분 구간 시작 시각에 표시됨
            # 1분봉으로 펼치기: 같은 30분 구간의 모든 봉에 같은 값을 채운다 (세션 경계는 넘지 않음)
            per_bar = lag.reindex(df.index).groupby(np.asarray(session_dates(df.index))).ffill()
            sig = np.sign(per_bar).where(per_bar.abs() >= params["min_abs"], 0.0)
            # 근사: 구간 첫 봉 종가에서 결정 → 구간 둘째 분부터 다음 구간 첫 분까지 보유 (1분 어긋남)
            out[sym] = sig.fillna(0.0)
        return pd.DataFrame(out)


REGISTRY["same_slot"] = SameSlotMomentum    # 이 프로세스 안에서만 등록. 영구 등록은 strategies/__init__.py에

if __name__ == "__main__":
    bars = {"SPY": SyntheticSource(seed=11).fetch("SPY", "2021-01-04", "2022-06-30")}   # 효과 없는 데이터
    wf = walk_forward(SameSlotMomentum(), bars, train_days=120, test_days=40, costs=CostModel())
    print("합성 귀무 데이터(효과 없음)에서 같은 시간대 전략:")
    print({k: round(v, 2) for k, v in wf.cost_stress.items()},
          f"turnover/day {wf.oos.daily['turnover'].mean():.1f}  break-even {wf.oos.break_even_bps:.2f}bp")
