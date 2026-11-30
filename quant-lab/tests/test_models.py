import numpy as np
import pandas as pd
import pytest

from quantlab.data import LocalFileSource, SyntheticSource, resample_bars, validate_bars
from quantlab.features.stats import fit_ou
from quantlab.features.volatility import fit_garch11, realized_variance_daily, fit_har


def test_fit_ou_recovers_half_life():
    rng = np.random.default_rng(0)
    b = np.exp(-0.1)
    x = np.zeros(20000)
    for i in range(1, len(x)):
        x[i] = b * x[i - 1] + rng.normal(0, 0.01)
    fit = fit_ou(x)
    assert fit.half_life == pytest.approx(np.log(2) / 0.1, rel=0.1)


def test_garch_recovers_persistence():
    rng = np.random.default_rng(1)
    w, a, b = 1e-6, 0.08, 0.9
    n = 4000
    r = np.zeros(n)
    s2 = w / (1 - a - b)
    for t in range(n):
        r[t] = np.sqrt(s2) * rng.standard_normal()
        s2 = w + a * r[t] ** 2 + b * s2
    g = fit_garch11(r)
    assert g.persistence == pytest.approx(a + b, abs=0.04)
    assert g.forecast(r, 5)[-1] > 0


def test_realized_variance_and_har(bars_60d):
    rv = realized_variance_daily(bars_60d)
    assert (rv > 0).all() and len(rv) == len(set(bars_60d.index.date))
    model, _ = fit_har(rv)
    assert "rv_d" in model.params.index


def test_validate_rejects_naive_index(bars_60d):
    bad = bars_60d.copy()
    bad.index = bad.index.tz_localize(None)
    with pytest.raises(ValueError):
        validate_bars(bad)


def test_resample_30min(bars_60d):
    r = resample_bars(bars_60d, "30min")
    day = r[r.index.date == r.index.date[0]]
    assert len(day) == 13 and day.index[0].strftime("%H:%M") == "09:30"


def test_local_file_roundtrip(tmp_path, bars_60d):
    df = bars_60d.iloc[:2000].copy()
    out = df.copy()
    out.index = out.index.tz_localize(None)  # vendors usually export naive NY time
    out.index.name = "timestamp"
    out.reset_index().to_csv(tmp_path / "ABC.csv", index=False)
    got = LocalFileSource(root=tmp_path).fetch("ABC", "2023-01-01", "2023-12-31")
    assert len(got) == len(df)
    assert got["close"].iloc[-1] == pytest.approx(df["close"].iloc[-1])
