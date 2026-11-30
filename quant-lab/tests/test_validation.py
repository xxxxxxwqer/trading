import itertools

import numpy as np
import pandas as pd
import pytest

from quantlab.backtest import validation as V


def test_pbo_noise_is_about_half():
    # 순수 잡음이면 IS 1등이 OOS 중앙값 아래로 떨어질 확률은 ~0.5.
    # 조합이 70개뿐이라 한 시드는 출렁이므로 여러 시드 평균으로 검증.
    vals = [V.pbo_cscv(pd.DataFrame(np.random.default_rng(s).normal(0, 0.01, (800, 30))), n_blocks=8)["pbo"] for s in range(10)]
    assert 0.35 < float(np.mean(vals)) < 0.65


def test_pbo_true_winner_is_low():
    rng = np.random.default_rng(1)
    M = pd.DataFrame(rng.normal(0, 0.01, (800, 30)))
    M[0] += 0.003
    assert V.pbo_cscv(M, n_blocks=8)["pbo"] < 0.1


def test_purged_kfold_no_overlap():
    n, h, emb = 200, 5, 3
    for tr, te in V.purged_kfold_indices(n, 5, label_horizon=h, embargo=emb):
        lo, hi = te.min(), te.max()
        assert not set(tr) & set(te)
        # no training label window [i, i+h) touches the test block
        assert not any((i < lo) and (i + h - 1 >= lo) for i in tr)
        assert not any(hi < i <= hi + emb for i in tr)


def test_sign_randomization_detects_direction_skill():
    rng = np.random.default_rng(2)
    gross = pd.Series(np.abs(rng.normal(0.001, 0.005, 300)))   # always right on direction
    cost = pd.Series(np.full(300, 0.0001))
    assert V.sign_randomization_test(gross, cost)["percentile"] > 0.99
    noise = pd.Series(rng.normal(0, 0.005, 300))
    assert V.sign_randomization_test(noise, cost)["percentile"] < 0.99
