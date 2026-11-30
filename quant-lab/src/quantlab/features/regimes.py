"""Gaussian Hidden Markov Model with a FORWARD FILTER only (Hamilton 1989; Instagram post #4).

Why no smoother in the public API: smoothed probabilities P(S_t | r_1..r_T) use returns after t.
Trading on them is look-ahead bias. `filter()` returns P(S_t | r_1..r_t).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.stats import norm


@dataclass
class GaussianHMM:
    n_states: int = 2
    max_iter: int = 200
    tol: float = 1e-6
    seed: int = 0
    pi: np.ndarray = field(default=None, repr=False)
    A: np.ndarray = field(default=None, repr=False)
    mu: np.ndarray = field(default=None, repr=False)
    sigma: np.ndarray = field(default=None, repr=False)

    # ---------------- fitting (Baum-Welch EM) on TRAINING data only ----------------
    def fit(self, r: pd.Series | np.ndarray) -> "GaussianHMM":
        x = np.asarray(pd.Series(r).dropna(), float)
        k = self.n_states
        qs = np.quantile(x, np.linspace(0.2, 0.8, k))
        self.mu = np.zeros(k) + qs * 0.1
        self.sigma = x.std() * np.linspace(0.6, 1.8, k)
        self.A = np.full((k, k), 0.05 / max(1, k - 1)) + np.eye(k) * (0.95 - 0.05 / max(1, k - 1))
        self.pi = np.full(k, 1 / k)
        prev = -np.inf
        for _ in range(self.max_iter):
            B = self._emission(x)
            alpha, c = self._forward(B)
            beta = self._backward(B, c)
            gamma = alpha * beta
            gamma /= gamma.sum(1, keepdims=True)
            xi = (alpha[:-1, :, None] * self.A[None] * (B[1:] * beta[1:])[:, None, :]) / c[1:, None, None]
            self.pi = gamma[0]
            self.A = xi.sum(0) / xi.sum((0, 2))[:, None]
            w = gamma / gamma.sum(0)
            self.mu = (w * x[:, None]).sum(0)
            self.sigma = np.sqrt((w * (x[:, None] - self.mu) ** 2).sum(0)) + 1e-12
            ll = np.log(c).sum()
            if ll - prev < self.tol:
                break
            prev = ll
        order = np.argsort(self.sigma)  # state 0 = calm (low vol), last = stressed
        self.mu, self.sigma, self.pi = self.mu[order], self.sigma[order], self.pi[order]
        self.A = self.A[np.ix_(order, order)]
        self.loglik_ = prev
        return self

    def bic(self, r) -> float:
        n = len(pd.Series(r).dropna())
        k = self.n_states
        n_params = k * k - 1 + 2 * k
        return -2 * self.loglik_ + n_params * np.log(n)

    # ---------------- causal inference ----------------
    def filter(self, r: pd.Series) -> pd.DataFrame:
        """P(state_t | r_1..r_t). Row t depends only on r up to t (tested)."""
        r = pd.Series(r)
        x = r.to_numpy(float)
        B = self._emission(np.nan_to_num(x))
        B[np.isnan(x)] = 1.0  # missing observation: no update
        alpha, _ = self._forward(B)
        return pd.DataFrame(alpha, index=r.index, columns=[f"p_state{i}" for i in range(self.n_states)])

    # ---------------- internals ----------------
    def _emission(self, x):
        return norm.pdf(x[:, None], self.mu[None], self.sigma[None]) + 1e-300

    def _forward(self, B):
        n, k = B.shape
        alpha = np.empty((n, k))
        c = np.empty(n)
        a = self.pi * B[0]
        c[0] = a.sum()
        alpha[0] = a / c[0]
        for t in range(1, n):
            a = (alpha[t - 1] @ self.A) * B[t]
            c[t] = a.sum()
            alpha[t] = a / c[t]
        return alpha, c

    def _backward(self, B, c):
        n, k = B.shape
        beta = np.ones((n, k))
        for t in range(n - 2, -1, -1):
            beta[t] = (self.A @ (B[t + 1] * beta[t + 1])) / c[t + 1]
        return beta
