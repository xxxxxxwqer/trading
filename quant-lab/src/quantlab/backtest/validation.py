"""Out-of-sample validation: walk-forward, PBO (CSCV), sign-randomisation null, purged k-fold, cost stress."""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.calendar import session_dates
from .costs import CostModel
from .engine import BacktestResult, run_backtest
from .metrics import sharpe


# ----------------------------------------------------------------------------- walk-forward
@dataclass
class WalkForwardResult:
    oos: BacktestResult                       # stitched out-of-sample backtest (cost 1x)
    folds: list[dict]                         # per fold: train/test dates, chosen params, IS/OOS sharpe
    trial_daily: pd.DataFrame                 # sessions x trials (net daily), for PBO / DSR
    oos_weights: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame | None = None
    cost_stress: dict = field(default_factory=dict)
    flat_eod: bool = True                     # False for strategies that hold overnight (daily bars)


def _close_panel(bars: dict[str, pd.DataFrame], field_: str = "close") -> pd.DataFrame:
    from ..data.base import panel
    return panel(bars, field_)


def walk_forward(strategy, bars: dict[str, pd.DataFrame], train_days: int = 120, test_days: int = 40,
                 costs: CostModel | None = None, min_train_days: int | None = None) -> WalkForwardResult:
    """Rolling walk-forward: choose params on [train], trade them on the next [test] block, roll.

    Parameter choice uses in-sample Sharpe after costs. Only the test blocks are reported as OOS.
    """
    costs = costs or CostModel()
    eod = getattr(strategy, "flat_eod", True)
    close = _close_panel(bars)
    volume = _close_panel(bars, "volume")
    sess = np.array(sorted(set(session_dates(close.index))))
    if len(sess) < train_days + 5:
        raise ValueError(f"need > {train_days + 5} sessions, have {len(sess)}")

    grid = strategy.param_grid
    full_w: dict[int, pd.DataFrame] = {}
    if not strategy.needs_fit:
        for j, p in enumerate(grid):
            full_w[j] = strategy.weights(bars, p, fit_end=None).reindex(close.index).fillna(0.0)

    trial_daily = pd.DataFrame({j: run_backtest(close, full_w[j], costs, flat_eod=eod).daily_net for j in full_w}) if full_w else None
    folds, pieces = [], []
    bar_sess = np.asarray(session_dates(close.index))
    i = train_days
    while i < len(sess):
        tr, te = sess[i - train_days:i], sess[i:i + test_days]
        tr_mask = np.isin(bar_sess, tr)
        te_mask = np.isin(bar_sess, te)
        best_j, best_s, fold_w = 0, -np.inf, {}
        for j, p in enumerate(grid):
            if strategy.needs_fit:
                window = {s: b.loc[(b.index.date >= tr[0]) & (b.index.date <= te[-1])] for s, b in bars.items()}
                fit_end = pd.Timestamp(te[0]).tz_localize(close.index.tz)
                w = strategy.weights(window, p, fit_end=fit_end).reindex(close.index).fillna(0.0)
            else:
                w = full_w[j]
            fold_w[j] = w
            s_is = sharpe(run_backtest(close.loc[tr_mask], w.loc[tr_mask], costs, flat_eod=eod).daily_net)
            if s_is > best_s:
                best_j, best_s = j, s_is
        w_te = fold_w[best_j].loc[te_mask]
        pieces.append(w_te)
        s_oos = sharpe(run_backtest(close.loc[te_mask], w_te, costs, flat_eod=eod).daily_net)
        folds.append({"train": (str(tr[0]), str(tr[-1])), "test": (str(te[0]), str(te[-1])),
                      "params": grid[best_j], "param_idx": best_j, "is_sharpe": best_s, "oos_sharpe": s_oos})
        if strategy.needs_fit and trial_daily is None:
            trial_daily = pd.DataFrame({j: run_backtest(close.loc[te_mask], fold_w[j].loc[te_mask], costs, flat_eod=eod).daily_net
                                        for j in fold_w})
        elif strategy.needs_fit:
            add = pd.DataFrame({j: run_backtest(close.loc[te_mask], fold_w[j].loc[te_mask], costs, flat_eod=eod).daily_net
                                for j in fold_w})
            trial_daily = pd.concat([trial_daily, add])
        i += test_days

    oos_w = pd.concat(pieces)
    oos_mask = close.index.isin(oos_w.index)
    oos = run_backtest(close.loc[oos_mask], oos_w, costs, flat_eod=eod, volume=volume.loc[oos_mask])
    res = WalkForwardResult(oos=oos, folds=folds, trial_daily=trial_daily, oos_weights=oos_w,
                            close=close.loc[oos_mask], volume=volume.loc[oos_mask], flat_eod=eod)
    res.cost_stress = cost_stress(res.close, oos_w, costs, flat_eod=eod)
    return res


def cost_stress(close: pd.DataFrame, weights: pd.DataFrame, costs: CostModel,
                multipliers=(0.0, 1.0, 2.0, 3.0), flat_eod: bool = True) -> dict:
    """Annualised Sharpe at several cost multiples. If 2x kills it, the edge is not robust."""
    return {f"{k:g}x": sharpe(run_backtest(close, weights, costs.scaled(k), flat_eod=flat_eod).daily_net)
            for k in multipliers}


# ----------------------------------------------------------------------------- PBO via CSCV
def pbo_cscv(trial_returns: pd.DataFrame, n_blocks: int | None = None) -> dict:
    """Probability of Backtest Overfitting (Bailey, Borwein, Lopez de Prado & Zhu 2017).

    trial_returns: T x N matrix (rows = periods, columns = strategy variants).
    For every way of picking half the blocks as in-sample: find the IS-best variant, compute its
    relative rank w in the other half, logit l = ln(w/(1-w)). PBO = share of combinations with l <= 0.
    """
    M = trial_returns.dropna(how="all").fillna(0.0).to_numpy()
    T, N = M.shape
    if N < 2:
        return {"pbo": float("nan"), "n_combinations": 0, "note": "need >= 2 trials"}
    if n_blocks is None:
        n_blocks = 16 if T >= 16 * 20 else 8 if T >= 8 * 10 else 4
    if T < n_blocks * 2:
        return {"pbo": float("nan"), "n_combinations": 0, "note": "too few periods"}
    blocks = np.array_split(np.arange(T), n_blocks)
    logits = []
    for is_blocks in itertools.combinations(range(n_blocks), n_blocks // 2):
        is_idx = np.concatenate([blocks[b] for b in is_blocks])
        oos_idx = np.concatenate([blocks[b] for b in range(n_blocks) if b not in is_blocks])
        is_sr = _col_sharpe(M[is_idx])
        oos_sr = _col_sharpe(M[oos_idx])
        best = int(np.argmax(is_sr))
        rank = (oos_sr < oos_sr[best]).sum() + 0.5 * ((oos_sr == oos_sr[best]).sum() - 1) + 1  # 1..N
        w = rank / (N + 1)
        logits.append(np.log(w / (1 - w)))
    logits = np.array(logits)
    return {"pbo": float((logits <= 0).mean()), "n_combinations": len(logits), "median_logit": float(np.median(logits))}


def _col_sharpe(m: np.ndarray) -> np.ndarray:
    sd = m.std(axis=0, ddof=1)
    return np.where(sd > 0, m.mean(axis=0) / np.where(sd > 0, sd, 1), 0.0)


# ----------------------------------------------------------------------------- random-sign null
def sign_randomization_test(daily_gross: pd.Series, daily_cost: pd.Series, n_draws: int = 1000,
                            seed: int = 0) -> dict:
    """Null: same trading days, same exposure, same costs, but a coin decides each day's direction.

    Answers "did the DIRECTION signal add anything beyond being in the market at those times?"
    (the 'compare against random strategies' idea from Instagram post #5).
    """
    rng = np.random.default_rng(seed)
    g, c = daily_gross.to_numpy(), daily_cost.to_numpy()
    actual = sharpe(pd.Series(g - c))
    signs = rng.choice([-1.0, 1.0], size=(n_draws, len(g)))
    sims = signs * g[None] - c[None]
    sd = sims.std(axis=1, ddof=1)
    null = np.where(sd > 0, sims.mean(axis=1) / np.where(sd > 0, sd, 1), 0) * np.sqrt(252)
    return {"actual_sharpe": actual, "percentile": float((null < actual).mean()),
            "null_mean": float(null.mean()), "null_p95": float(np.quantile(null, 0.95))}


# ----------------------------------------------------------------------------- purged k-fold
def purged_kfold_indices(n_samples: int, n_splits: int = 5, label_horizon: int = 1, embargo: int = 0):
    """Yield (train_idx, test_idx) for time-ordered samples (Lopez de Prado 2018, ch. 7).

    A sample at i has a label spanning [i, i+label_horizon). Training samples whose label window
    overlaps the test window are purged; `embargo` extra samples after the test block are dropped.
    """
    idx = np.arange(n_samples)
    for test in np.array_split(idx, n_splits):
        lo, hi = test[0], test[-1]
        keep = (idx + label_horizon - 1 < lo) | (idx > hi + embargo)
        keep &= ~np.isin(idx, test)
        # purge training samples before the test block whose labels reach into it
        yield idx[keep], test
