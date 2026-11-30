"""연습 2·3: 1분 지연과 변동성 목표 사이징이 결과를 어떻게 바꾸는가.

실행: python examples/exercise_delay_and_voltarget.py
(합성 데이터 2년치, 약 1분)
"""
import warnings

from quantlab.backtest import CostModel, run_backtest
from quantlab.backtest.validation import walk_forward
from quantlab.backtest.metrics import sharpe, max_drawdown
from quantlab.data import SyntheticSource
from quantlab.strategies import IntradayMomentum, NoiseAreaMomentum

warnings.simplefilter("ignore")
src = SyntheticSource(momentum_beta=0.4, seed=7)
bars = {"SPY": src.fetch("SPY", "2021-01-04", "2022-12-30")}
costs = CostModel()

# 연습 3: 같은 OOS 비중을 0봉, 1봉, 5봉 늦게 실행
wf = walk_forward(IntradayMomentum(), bars, train_days=120, test_days=40, costs=costs)
for d in (0, 1, 5):
    r = run_backtest(wf.close, wf.oos_weights, costs, delay_bars=d)
    print(f"intraday_momentum delay={d}bar  Sharpe {sharpe(r.daily_net):5.2f}  break-even {r.break_even_bps:5.2f}bp")

# 연습 2: 노이즈 영역 1배 고정 vs 변동성 목표(최대 4배)
for sizing in ("unit", "voltarget"):
    wf = walk_forward(NoiseAreaMomentum(sizing=sizing), bars, train_days=120, test_days=40, costs=costs)
    d = wf.oos.daily_net
    print(f"noise_area sizing={sizing:9s} Sharpe {sharpe(d):5.2f}  MDD {max_drawdown(d):6.1%}  "
          f"turnover/day {wf.oos.daily['turnover'].mean():.2f}")
