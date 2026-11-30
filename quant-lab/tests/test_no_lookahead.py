"""The most important tests in the repo: no value at time t may change when FUTURE data changes.

Method: compute on the full sample and on a truncated sample; values on the common prefix must match.
"""
import numpy as np
import pandas as pd
import pytest

from quantlab.features import intraday as F
from quantlab.features.regimes import GaussianHMM
from quantlab.features.stats import kalman_hedge_ratio
from quantlab.features.volatility import ewma_vol
from quantlab.strategies import IntradayMomentum, KalmanPairs, NoiseAreaMomentum, OpeningRangeBreakout
from quantlab.data import SyntheticSource

def truncate(df, frac=0.6):
    return df.iloc[: int(len(df) * frac)]


def _same_prefix(full: pd.Series | pd.DataFrame, part: pd.Series | pd.DataFrame):
    a = full.loc[part.index]
    pd.testing.assert_frame_equal(pd.DataFrame(a), pd.DataFrame(part), check_names=False, atol=1e-10, rtol=1e-8)


@pytest.mark.parametrize("fn", [F.session_vwap, F.noise_sigma, F.prev_session_close, F.relative_volume,
                                F.daily_atr, F.return_since_prev_close, F.session_open])
def test_intraday_features_causal(bars_60d, fn):
    _same_prefix(fn(bars_60d), fn(truncate(bars_60d, 0.55)))


def test_noise_sigma_excludes_today(bars_60d):
    """Changing today's prices must not change today's sigma (it is built from previous sessions)."""
    sig = F.noise_sigma(bars_60d)
    day = sorted(set(bars_60d.index.date))[30]
    shocked = bars_60d.copy()
    m = shocked.index.date == day
    shocked.loc[m, ["open", "high", "low", "close"]] *= 1.05
    pd.testing.assert_series_equal(sig[m], F.noise_sigma(shocked)[m])


def test_ewma_is_forecast(bars_60d):
    r = bars_60d["close"].pct_change()
    a, b = ewma_vol(r), ewma_vol(r.iloc[:5000])
    _same_prefix(a, b)
    # value at t must not depend on r_t
    r2 = r.copy()
    r2.iloc[4000] = 0.5
    assert ewma_vol(r2).iloc[4000] == pytest.approx(a.iloc[4000])


def test_hmm_filter_causal():
    rng = np.random.default_rng(0)
    r = pd.Series(np.r_[rng.normal(0, 0.005, 300), rng.normal(0, 0.02, 100), rng.normal(0, 0.005, 200)])
    hmm = GaussianHMM(2).fit(r.iloc[:400])
    _same_prefix(hmm.filter(r), hmm.filter(r.iloc[:350]))
    # and the high-vol regime is detected
    assert hmm.filter(r).iloc[320:400, 1].mean() > 0.7


def test_kalman_filter_causal():
    s = SyntheticSource(seed=1)
    a = s.fetch("PAIR_A", "2023-01-02", "2023-01-20")
    b = s.fetch("PAIR_B", "2023-01-02", "2023-01-20")
    full = kalman_hedge_ratio(np.log(b.close), np.log(a.close), delta=1e-8)
    part = kalman_hedge_ratio(np.log(b.close.iloc[:2000]), np.log(a.close.iloc[:2000]), delta=1e-8)
    _same_prefix(full, part)


@pytest.mark.parametrize("strategy", [IntradayMomentum(), NoiseAreaMomentum(), OpeningRangeBreakout()])
def test_strategy_weights_causal(bars_60d, strategy):
    for p in strategy.param_grid[:2]:
        full = strategy.weights({"X": bars_60d}, p)
        part = strategy.weights({"X": truncate(bars_60d, 0.7)}, p)
        _same_prefix(full, part)


def test_pairs_weights_causal():
    s = SyntheticSource(seed=2)
    a = s.fetch("PAIR_A", "2023-01-02", "2023-01-31")
    b = s.fetch("PAIR_B", "2023-01-02", "2023-01-31")
    st = KalmanPairs()
    p = st.param_grid[0]
    full = st.weights({"B": b, "A": a}, p)
    part = st.weights({"B": b.iloc[:5000], "A": a.iloc[:5000]}, p)
    _same_prefix(full, part)


def test_intraday_momentum_only_trades_after_predictor(bars_60d):
    w = IntradayMomentum().weights({"X": bars_60d}, {"predictor_end": "15:30", "entry": "15:30", "min_abs": 0})["X"]
    active_times = set(w[w != 0].index.strftime("%H:%M"))
    assert min(active_times) >= "15:29"  # decided at the close of the 15:29 bar (= 15:30)
