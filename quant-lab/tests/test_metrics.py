import numpy as np
import pandas as pd
import pytest

from quantlab.backtest import metrics as M


def test_sharpe_and_drawdown():
    d = pd.Series([0.01, -0.02, 0.01, 0.01])
    assert M.max_drawdown(d) == pytest.approx(-0.02)
    assert M.sharpe(pd.Series([0.001] * 10 + [0.002] * 10)) > 10


def test_psr_half_at_benchmark():
    rng = np.random.default_rng(0)
    d = pd.Series(rng.normal(0, 0.01, 2000))
    d = d - d.mean()  # exactly zero Sharpe
    assert M.probabilistic_sharpe_ratio(d, 0.0) == pytest.approx(0.5, abs=1e-6)


def test_dsr_falls_with_more_trials():
    rng = np.random.default_rng(1)
    d = pd.Series(rng.normal(0.0008, 0.01, 500))
    dsr = [M.deflated_sharpe_ratio(d, n) for n in (1, 10, 100, 1000)]
    assert all(a >= b for a, b in zip(dsr, dsr[1:]))
    assert dsr[0] > dsr[-1] + 0.2


def test_expected_max_sharpe_grows_with_n():
    assert M.expected_max_sharpe(100, 0.01) > M.expected_max_sharpe(10, 0.01) > 0
    assert M.expected_max_sharpe(1, 0.01) == 0
