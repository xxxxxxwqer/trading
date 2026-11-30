"""End-to-end: the pipeline must FIND a planted effect and must NOT find one when there is none."""
import pytest

from quantlab.backtest import metrics as M
from quantlab.backtest import validation as V
from quantlab.data import SyntheticSource
from quantlab.strategies import IntradayMomentum, KalmanPairs


def test_detects_planted_intraday_momentum(bars_momentum):
    wf = V.walk_forward(IntradayMomentum(), {"SPY": bars_momentum}, train_days=120, test_days=60)
    assert M.sharpe(wf.oos.daily_net) > 2
    assert wf.cost_stress["2x"] > 1


def test_no_false_discovery_without_effect(bars_null):
    wf = V.walk_forward(IntradayMomentum(), {"SPY": bars_null}, train_days=120, test_days=60)
    assert M.sharpe(wf.oos.daily_net) < 1.5
    dsr = M.deflated_sharpe_ratio(wf.oos.daily_net, n_trials=4)
    assert dsr < 0.9


def test_pairs_gross_edge_but_costs_matter():
    s = SyntheticSource(seed=4)
    bars = {"PAIR_B": s.fetch("PAIR_B", "2023-01-02", "2023-04-28"), "PAIR_A": s.fetch("PAIR_A", "2023-01-02", "2023-04-28")}
    wf = V.walk_forward(KalmanPairs(), bars, train_days=40, test_days=20)
    assert wf.cost_stress["0x"] > 3          # strong mean reversion is there before costs
    assert wf.cost_stress["1x"] < wf.cost_stress["0x"]
