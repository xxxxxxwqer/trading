import numpy as np
import pandas as pd
import pytest

from quantlab.backtest import CostModel, run_backtest
from quantlab.config import TZ


def _two_days():
    idx = pd.DatetimeIndex(["2024-01-02 15:58", "2024-01-02 15:59", "2024-01-03 09:30", "2024-01-03 09:31"]).tz_localize(TZ)
    close = pd.DataFrame({"X": [100.0, 101.0, 110.0, 121.0]}, index=idx)
    return idx, close


def test_weight_at_t_earns_return_of_t_plus_1():
    idx = pd.date_range("2024-01-02 09:30", periods=4, freq="1min", tz=TZ)
    close = pd.DataFrame({"X": [100.0, 110.0, 99.0, 99.0]}, index=idx)
    w = pd.DataFrame({"X": [1.0, 0.0, 0.0, 0.0]}, index=idx)
    res = run_backtest(close, w, CostModel(0, 0), flat_eod=False)
    # decided at the close of bar 0, so it earns bar 1's +10%, NOT bar 0's return
    assert res.bar_gross.iloc[1] == pytest.approx(0.10)
    assert res.bar_gross.iloc[0] == 0.0
    assert res.bar_gross.iloc[2] == 0.0


def test_flat_eod_blocks_overnight_gap():
    idx, close = _two_days()
    w = pd.DataFrame({"X": [1.0, 1.0, 1.0, 1.0]}, index=idx)
    res = run_backtest(close, w, CostModel(0, 0), flat_eod=True)
    # last bar of day 1 forced flat -> the +8.9% overnight gap (101->110) is not earned
    assert res.bar_gross.iloc[2] == 0.0
    assert res.bar_gross.iloc[1] == pytest.approx(0.01)
    # without EOD flattening the gap IS earned
    res2 = run_backtest(close, w, CostModel(0, 0), flat_eod=False)
    assert res2.bar_gross.iloc[2] == pytest.approx(110 / 101 - 1)


def test_costs_charged_on_each_change():
    idx = pd.date_range("2024-01-02 09:30", periods=4, freq="1min", tz=TZ)
    close = pd.DataFrame({"X": [100.0] * 4}, index=idx)
    w = pd.DataFrame({"X": [1.0, -1.0, 0.0, 0.0]}, index=idx)
    cm = CostModel(commission_per_share=0.01, slippage_bps=2.0)
    res = run_backtest(close, w, cm, flat_eod=False)
    rate = 0.01 / 100 + 2e-4
    assert res.bar_costs.tolist() == pytest.approx([1 * rate, 2 * rate, 1 * rate, 0])
    assert res.daily["turnover"].iloc[0] == pytest.approx(4.0)


def test_delay_bars_shifts_signal_without_crossing_days():
    idx = pd.date_range("2024-01-02 09:30", periods=3, freq="1min", tz=TZ)
    close = pd.DataFrame({"X": [100.0, 110.0, 121.0]}, index=idx)
    w = pd.DataFrame({"X": [1.0, 0.0, 0.0]}, index=idx)
    res = run_backtest(close, w, CostModel(0, 0), flat_eod=False, delay_bars=1)
    assert res.bar_gross.iloc[1] == 0.0          # one bar late: misses the first +10%
    assert res.bar_gross.iloc[2] == pytest.approx(0.10)


def test_cost_scaling():
    cm = CostModel(0.0035, 1.0)
    assert cm.scaled(0).slippage_bps == 0 and cm.scaled(2).commission_per_share == pytest.approx(0.007)


def test_break_even_bps():
    idx = pd.date_range("2024-01-02 09:30", periods=3, freq="1min", tz=TZ)
    close = pd.DataFrame({"X": [100.0, 100.1, 100.1]}, index=idx)  # +10 bp
    w = pd.DataFrame({"X": [1.0, 0.0, 0.0]}, index=idx)
    res = run_backtest(close, w, CostModel(0, 0), flat_eod=False)
    # gross 10 bp, turnover 2 (in and out) -> break-even 5 bp per unit traded
    assert res.break_even_bps == pytest.approx(5.0, rel=1e-3)
