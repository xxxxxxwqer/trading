"""연습 1 모범답안: 페어 전략의 회전율은 어디서 오고, 어떻게 줄이는가.

진단(이 스크립트 첫 부분): 하루 약 12번 진입하고 평균 4분 보유한다. 즉 회전율은 β가 매 분 바뀌어서가 아니라
"짧게 자주 왕복"해서 생긴다. 1회 왕복의 기대 수익(손익분기 약 0.6bp)이 비용(약 1bp)보다 작다.
처방: 진입 임계값을 올려서 더 큰 괴리에서만 들어간다. 단, 임계값도 파라미터이므로 시도 횟수에 들어간다.
실행: python examples/exercise_pairs_turnover.py   (합성 데이터 1년치, 2~3분)
"""
import warnings

import numpy as np

from quantlab.backtest import CostModel
from quantlab.backtest.validation import walk_forward
from quantlab.data import SyntheticSource
from quantlab.strategies import KalmanPairs

warnings.simplefilter("ignore")
src = SyntheticSource(seed=7)
bars = {s: src.fetch(s, "2021-01-04", "2021-12-31") for s in ("PAIR_B", "PAIR_A")}

# 1) 진단: 진입 횟수와 평균 보유 시간
k = KalmanPairs()
w = k.weights(bars, k.param_grid[0])
side = np.sign(w.iloc[:, 0])
entries = ((side != 0) & (side.shift() == 0)).sum()
days = len(set(w.index.date))
print(f"진입 {entries / days:.1f}회/일, 평균 보유 {(side != 0).sum() / entries:.1f}분\n")

# 2) 처방: 진입 임계값 2 → 3 → 4
for entry in (2.0, 3.0, 4.0):
    strat = KalmanPairs(param_grid=[{"entry": entry, "exit": 0.5, "delta": 1e-8}])
    wf = walk_forward(strat, bars, train_days=60, test_days=20, costs=CostModel())
    r = wf.oos
    print(f"entry={entry}: Sharpe 0x {wf.cost_stress['0x']:6.2f}  1x {wf.cost_stress['1x']:6.2f}  "
          f"turnover/day {r.daily['turnover'].mean():5.2f}  break-even {r.break_even_bps:5.2f}bp")
