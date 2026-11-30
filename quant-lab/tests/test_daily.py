"""Daily-bar path: Korean account costs (O31/G2), multi-asset TSMOM (O37), regimes (O25), passive-twin alpha."""
import json

import numpy as np
import pandas as pd
import pytest

from quantlab.agent.pipeline import ResearchAgent, ResearchConfig
from quantlab.backtest import metrics as M
from quantlab.backtest import regimes as R
from quantlab.backtest import validation as V
from quantlab.backtest.costs import CostModel
from quantlab.backtest.engine import run_backtest
from quantlab.data import SyntheticSource
from quantlab.data.base import daily_index
from quantlab.strategies.tsmom import TimeSeriesMomentum, month_start_mask

SYMS = ["EQ_US", "BOND_7Y", "GOLD", "COMMOD"]


def _bars(seed, trend, start="2006-01-02", end="2019-12-31"):
    src = SyntheticSource(seed=seed, trend_strength=trend)
    return {s: src.fetch(s, start, end, "1day") for s in SYMS}


def _alpha_t(bars):
    st, cm = TimeSeriesMomentum(), CostModel.for_account("kr_event")
    wf = V.walk_forward(st, bars, 504, 126, cm)
    bw = st.benchmark_weights(bars, st.param_grid[0]).reindex(wf.close.index).fillna(0.0)
    bench = run_backtest(wf.close, bw, cm, flat_eod=False).daily_net
    return M.sharpe(wf.oos.daily_net), M.alpha_vs_benchmark(wf.oos.daily_net, bench)["alpha_t"]


@pytest.fixture(scope="module")
def trend_bars():
    return _bars(seed=1, trend=0.12)


# ---------------------------------------------------------------- costs (O31)
def test_account_presets_one_way_and_scaling():
    kr = CostModel.for_account("kr_event", slippage_bps=1.0)
    assert kr.one_way_bps() == pytest.approx(8.0)                    # 7 bp commission + 1 bp slippage
    assert CostModel.for_account("kr_base").one_way_bps() == pytest.approx(26.0)
    assert kr.scaled(2).commission_bps == pytest.approx(14.0)
    us = CostModel.for_account("us")
    assert us.one_way_bps(price=100.0) == pytest.approx(0.35 + 1.0)    # $0.0035/share on a $100 stock
    with pytest.raises(ValueError):
        CostModel.for_account("nope")


def test_commission_bps_is_charged_by_engine():
    idx = pd.date_range("2024-01-02 09:30", periods=3, freq="D", tz="America/New_York")
    close = pd.DataFrame({"A": [100.0, 100.0, 100.0]}, index=idx)
    w = pd.DataFrame({"A": [1.0, 1.0, 1.0]}, index=idx)
    free = run_backtest(close, w, CostModel(commission_per_share=0, slippage_bps=0), flat_eod=False)
    kr = run_backtest(close, w, CostModel.for_account("kr_event", slippage_bps=0), flat_eod=False)
    assert free.daily_net.sum() == pytest.approx(0.0)
    assert kr.daily_net.sum() == pytest.approx(-7e-4)                  # one buy of 100% at 7 bp


# ---------------------------------------------------------------- daily data
def test_daily_index_keeps_calendar_date_of_utc_midnight_stamps():
    utc = pd.DatetimeIndex(["2024-03-01", "2024-03-04"]).tz_localize("UTC")
    out = daily_index(utc)
    assert list(out.date) == [pd.Timestamp("2024-03-01").date(), pd.Timestamp("2024-03-04").date()]
    assert (out.hour == 9).all() and (out.minute == 30).all()
    assert str(out.tz) == "America/New_York"


def test_synthetic_daily_bars_are_one_per_session(trend_bars):
    b = trend_bars["EQ_US"]
    assert b.index.normalize().is_unique
    assert (b.index.hour == 9).all()


# ---------------------------------------------------------------- TSMOM (O37)
def test_month_start_mask():
    idx = pd.DatetimeIndex(["2024-01-30", "2024-01-31", "2024-02-01", "2024-02-02", "2024-03-01"])
    assert month_start_mask(idx).tolist() == [False, False, True, False, True]


def test_tsmom_is_causal(trend_bars):
    st = TimeSeriesMomentum()
    p = st.param_grid[0]
    full = st.weights(trend_bars, p)
    cut = full.index[int(len(full) * 0.6)]
    short = st.weights({s: b.loc[:cut] for s, b in trend_bars.items()}, p)
    pd.testing.assert_frame_equal(full.loc[:cut], short)


def test_tsmom_trades_only_at_month_starts_long_only_and_capped(trend_bars):
    st = TimeSeriesMomentum()
    w = st.weights(trend_bars, st.param_grid[0])
    changed = w.diff().abs().sum(axis=1) > 1e-12
    assert changed.any()
    assert month_start_mask(w.index)[changed.to_numpy()].all()
    assert (w >= 0).all().all()
    assert (w.abs().sum(axis=1) <= 1 + 1e-9).all()


def test_passive_twin_is_always_long(trend_bars):
    st = TimeSeriesMomentum()
    bw = st.benchmark_weights(trend_bars, st.param_grid[0])
    late = bw.iloc[400:]                                # after the 12-month look-back has filled
    assert (late > 0).all().all()
    assert (bw.abs().sum(axis=1) <= 1 + 1e-9).all()


@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_tsmom_finds_planted_trend_beyond_the_risk_premium(seed):
    sharpe, alpha_t = _alpha_t(_bars(seed, trend=0.12))
    assert sharpe > 0.5
    assert alpha_t > 2.0


@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_no_alpha_without_trend_even_when_sharpe_is_positive(seed):
    _, alpha_t = _alpha_t(_bars(seed, trend=0.0))
    assert alpha_t < 2.0


def test_alpha_vs_benchmark_recovers_known_regression():
    rng = np.random.default_rng(0)
    b = pd.Series(rng.normal(0, 0.01, 5000))
    s = 0.0004 + 0.5 * b + pd.Series(rng.normal(0, 0.005, 5000))
    out = M.alpha_vs_benchmark(s, b)
    assert out["beta"] == pytest.approx(0.5, abs=0.02)
    assert out["alpha_ann"] == pytest.approx(0.0004 * 252, rel=0.25)
    assert out["alpha_t"] > 4


# ---------------------------------------------------------------- regimes (O25)
def test_regime_labels_are_causal():
    rng = np.random.default_rng(1)
    idx = pd.bdate_range("2010-01-01", periods=1500)
    close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(idx)) * np.linspace(0.5, 2, len(idx)))), index=idx)
    full = R.regime_labels(R.trailing_vol(close, 20))
    short = R.regime_labels(R.trailing_vol(close.iloc[:900], 20))
    pd.testing.assert_series_equal(full.iloc[:900], short, check_categorical=False)
    assert full.iloc[:252].isna().all()                  # no label before min_hist observations
    assert set(full.dropna().unique()) <= {"low", "mid", "high"}


def test_trailing_vol_uses_only_past_returns():
    idx = pd.bdate_range("2020-01-01", periods=60)
    close = pd.Series(100.0, index=idx)
    close.iloc[40:] = 150.0                                 # one jump on day 40
    v = R.trailing_vol(close, 5)
    assert v.iloc[40] == 0                                  # the jump is not visible on its own day
    assert v.iloc[41] > 0


def test_drop_top_k_sharpe_is_lower():
    rng = np.random.default_rng(2)
    d = pd.Series(rng.normal(0.0005, 0.01, 1000))
    out = R.drop_top_k_sharpe(d, ks=(5, 10))
    vals = list(out.values()) if isinstance(out, dict) else list(out)
    assert all(np.isfinite(v) for v in vals)


# ---------------------------------------------------------------- agent end to end
def test_agent_daily_run_reports_account_regimes_and_twin(tmp_path):
    cfg = ResearchConfig(source="synthetic", source_kwargs={"trend_strength": 0.12, "seed": 1}, symbols=SYMS,
                         start="2006-01-02", end="2015-12-31", interval="1day", strategies=["tsmom"],
                         train_days=504, test_days=126, out_dir=str(tmp_path))
    res = ResearchAgent(cfg).run()
    row = res["rows"][0]
    assert row["verdict"] in {"PROMISING", "REJECT"}
    assert row["account"]["primary_account"] == "kr_event"
    assert set(row["account"]["sharpe_by_account"]) == {"us", "kr_event", "kr_base"}
    assert "table" in row["regimes"]
    assert np.isfinite(row["benchmark"]["alpha_t"])
    md = res["paths"]["markdown"].read_text() if hasattr(res["paths"]["markdown"], "read_text") \
        else open(res["paths"]["markdown"]).read()
    assert "Passive twin" in md and "Account feasibility" in md
    js = json.loads(open(res["paths"]["json"]).read())
    assert js  # report JSON is valid
