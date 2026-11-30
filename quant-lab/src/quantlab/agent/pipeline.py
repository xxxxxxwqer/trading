"""ResearchAgent: data -> strategies -> walk-forward OOS -> overfitting tests -> verdict -> report.

It is "agentic" in the sense of an automated, auditable research loop that a scheduler or another
LLM agent can call. It NEVER places orders. Every run appends its trials to reports/trials.jsonl so
the number of things you have tried is never forgotten (that count feeds the Deflated Sharpe Ratio).
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from ..backtest import metrics as M
from ..backtest import regimes as R
from ..backtest import validation as V
from ..backtest.costs import CostModel
from ..backtest.engine import run_backtest
from ..backtest.tax import annual_krw_after_tax
from ..config import is_daily
from ..data import get_source
from ..data.calendar import resample_bars, session_dates
from ..strategies import REGISTRY

# Verdict thresholds (docs/quant_context.md section G)
CRITERIA = {
    "oos_sharpe_1x": 0.5,
    "oos_sharpe_2x": 0.0,
    "dsr": 0.90,
    "pbo_max": 0.30,
    "random_percentile": 0.95,
    "t_stat": 3.0,
    "min_oos_days": 250,
    "alpha_t": 2.0,          # holding strategies only: Newey-West alpha t-stat vs their passive twin
}

# Account feasibility (docs/quant_context.md section G2). Reported next to the verdict above; a PROMISING
# strategy that fails it is shown as "PROMISING (US account only)".
ACCOUNT_CRITERIA = {
    "break_even_mult": 2.0,       # break-even bp >= 2 x one-way cost of the primary account
    "account_sharpe": 0.5,        # OOS Sharpe with the primary account's costs
    "long_only_sharpe": 0.0,      # if the strategy shorts: Sharpe with shorts removed (cash accounts can't short)
    "capped_sharpe": 0.0,         # if the strategy levers: Sharpe with gross exposure capped at 1x
    "min_decisions_warn": 60,     # fewer independent decisions than this -> warning only
}


@dataclass
class ResearchConfig:
    source: str = "synthetic"
    source_kwargs: dict = field(default_factory=dict)
    symbols: list[str] = field(default_factory=lambda: ["SPY"])
    pair: list[str] | None = None                 # e.g. ["XLE", "XOP"] for pairs strategies
    start: str = "2022-01-03"
    end: str = "2023-12-29"
    interval: str = "1min"
    strategies: list[str] = field(default_factory=lambda: ["intraday_momentum", "noise_area", "orb"])
    train_days: int = 120
    test_days: int = 40
    commission_per_share: float = 0.0035
    slippage_bps: float = 1.0
    commission_bps: float = 0.0                    # amount-based commission (Korean brokers: 7 or 25)
    accounts: list[str] = field(default_factory=lambda: ["us", "kr_event", "kr_base"])  # cost scenarios
    primary_account: str = "kr_event"              # account used for the feasibility check (G2)
    tax_account: str = "us_direct"                 # reporting only (O33/O40): "us_direct" or "kr_listed_etf"
    capital_krw: float = 50_000_000.0              # assumed KRW capital for annual tax reporting (not in verdict)
    fx_fallback: float = 1350.0                    # USD/KRW fallback when KRW=X is unavailable (synthetic/offline)
    regime_window: int = 20                        # sessions of trailing vol that define the regimes (AA6)
    out_dir: str = "reports"
    llm_summary: bool = False                      # needs ANTHROPIC_API_KEY (or `ant auth login`)

    @classmethod
    def from_json(cls, path: str | Path) -> "ResearchConfig":
        return cls(**json.loads(Path(path).read_text(encoding="utf-8")))


class ResearchAgent:
    def __init__(self, config: ResearchConfig):
        self.cfg = config
        self.costs = CostModel(commission_per_share=config.commission_per_share, slippage_bps=config.slippage_bps,
                               commission_bps=config.commission_bps)
        self.run_id = time.strftime("%Y%m%d-%H%M%S")
        self.out = Path(config.out_dir) / self.run_id
        self.log: list[str] = []
        self._fx_close: pd.Series | None = None

    def _load_fx(self) -> pd.Series | None:
        """Optionally load USD/KRW (`KRW=X`) for post-hoc KRW after-tax reporting only (never enters signals)."""
        if self.cfg.source != "yahoo":
            return None
        try:
            src = get_source("yahoo", **self.cfg.source_kwargs)
            fx_df = src.fetch("KRW=X", self.cfg.start, self.cfg.end, "1day")
            self._say(f"loaded KRW=X for KRW after-tax reporting: {len(fx_df):,} sessions")
            return fx_df["close"]
        except Exception:
            # Yahoo FX history occasionally has dirty OHLC highs/lows that trip validate_bars();
            # tax accounting only needs daily Close, so fall back to raw yfinance Close before constant fallback.
            try:
                import yfinance as yf
                raw = yf.download("KRW=X", start=self.cfg.start, end=self.cfg.end, interval="1d",
                                  auto_adjust=False, progress=False, threads=False)
                if isinstance(raw.columns, pd.MultiIndex):
                    raw.columns = raw.columns.get_level_values(0)
                col = "Close" if "Close" in raw.columns else ("close" if "close" in raw.columns else None)
                if col is not None:
                    s = raw[col].astype(float).dropna()
                    s = s[s > 0]
                    if len(s):
                        self._say(f"loaded KRW=X close directly for KRW after-tax reporting: {len(s):,} sessions")
                        return s
            except Exception as e2:
                self._say(f"KRW=X unavailable ({e2}); using constant {self.cfg.fx_fallback:g} KRW/USD for tax table")
                return None
            self._say(f"KRW=X empty; using constant {self.cfg.fx_fallback:g} KRW/USD for tax table")
            return None

    # ------------------------------------------------------------------ steps
    def _say(self, msg: str):
        self.log.append(msg)
        print(f"[agent] {msg}", flush=True)

    def load(self) -> dict[str, pd.DataFrame]:
        src = get_source(self.cfg.source, **self.cfg.source_kwargs)
        syms = list(dict.fromkeys(self.cfg.symbols + (self.cfg.pair or [])))
        bars = {}
        daily = is_daily(self.cfg.interval)
        for s in syms:
            synth_minute = self.cfg.source == "synthetic" and not daily
            b = src.fetch(s, self.cfg.start, self.cfg.end, "1min" if synth_minute else self.cfg.interval)
            if synth_minute and self.cfg.interval != "1min":
                b = resample_bars(b, self.cfg.interval)
            n_days = len(set(b.index.date))
            self._say(f"loaded {s}: {len(b):,} bars, {n_days} sessions ({self.cfg.source}, {self.cfg.interval})")
            bars[s] = b
        return bars

    def evaluate(self, name: str, bars: dict[str, pd.DataFrame], universe: list[str]) -> list[dict]:
        strat = REGISTRY[name]()
        results = []
        groups = [[s] for s in universe] if strat.n_symbols == 1 else [universe]
        for g in groups:
            sub = {s: bars[s] for s in g}
            label = f"{name}[{','.join(g)}]"
            try:
                wf = V.walk_forward(strat, sub, self.cfg.train_days, self.cfg.test_days, self.costs)
            except ValueError as e:
                self._say(f"{label}: skipped ({e})")
                results.append({"label": label, "strategy": strat.describe(), "verdict": "INSUFFICIENT_DATA",
                                "reasons": [str(e)]})
                continue
            results.append(self._score(label, strat, wf, sub))
        return results

    def _account_check(self, wf: V.WalkForwardResult) -> dict:
        """G2: could this run in the user's account? Costs per account, shorting and leverage dependence."""
        c, cfg = ACCOUNT_CRITERIA, self.cfg
        w, close, eod = wf.oos_weights, wf.close, wf.flat_eod
        cms = {a: CostModel.for_account(a, slippage_bps=cfg.slippage_bps) for a in dict.fromkeys(cfg.accounts + [cfg.primary_account])}
        prim = cms[cfg.primary_account]
        sh = {a: M.sharpe(run_backtest(close, w, cm, flat_eod=eod).daily_net) for a, cm in cms.items()}
        price = float(close.stack().median()) if close.size else None
        one_way = prim.one_way_bps(price)
        be = wf.oos.break_even_bps
        has_short = bool((w < -1e-12).any().any())
        long_only = M.sharpe(run_backtest(close, w.clip(lower=0), prim, flat_eod=eod).daily_net) if has_short else None
        gross = w.abs().sum(axis=1)
        levered = bool((gross > 1 + 1e-9).any())
        scale = (1.0 / gross.replace(0, np.nan)).clip(upper=1.0).fillna(1.0)
        capped = M.sharpe(run_backtest(close, w.mul(scale, axis=0), prim, flat_eod=eod).daily_net) if levered else None
        reasons = []
        if not (be >= c["break_even_mult"] * one_way):
            reasons.append(f"break-even {be:.1f} bp < {c['break_even_mult']:g} x {cfg.primary_account} one-way cost "
                           f"{one_way:.1f} bp")
        if not (sh[cfg.primary_account] > c["account_sharpe"]):
            reasons.append(f"OOS Sharpe with {cfg.primary_account} costs {sh[cfg.primary_account]:.2f} <= {c['account_sharpe']}")
        if long_only is not None and not (long_only > c["long_only_sharpe"]):
            reasons.append(f"needs short selling: long-only Sharpe {long_only:.2f} <= {c['long_only_sharpe']}")
        if capped is not None and not (capped > c["capped_sharpe"]):
            reasons.append(f"needs leverage: Sharpe at 1x gross cap {capped:.2f} <= {c['capped_sharpe']}")
        return {"primary_account": cfg.primary_account, "one_way_bps": one_way, "sharpe_by_account": sh,
                "has_short": has_short, "long_only_sharpe": long_only, "levered": levered, "capped_sharpe": capped,
                "verdict": "FEASIBLE" if not reasons else "NOT_FEASIBLE", "reasons": reasons}

    def _regimes(self, daily: pd.Series, sub: dict[str, pd.DataFrame]) -> dict:
        """AA6: performance by trailing-vol tercile of the first symbol (known at t-1, expanding cut-offs)."""
        first = next(iter(sub.values()))
        d_close = first["close"].groupby(session_dates(first.index)).last()
        d_close.index = pd.to_datetime(d_close.index)
        labels = R.regime_labels(R.trailing_vol(d_close, self.cfg.regime_window))
        tab = R.regime_table(daily, labels)
        return {"variable": f"{self.cfg.regime_window}-session trailing vol of {next(iter(sub))} (t-1)",
                "table": tab.reset_index(names="regime").to_dict(orient="records"),
                "top_k": R.drop_top_k_sharpe(daily)}

    def _benchmark(self, strat, wf: V.WalkForwardResult, sub: dict[str, pd.DataFrame], net: pd.Series) -> dict | None:
        """Holding strategies: regress OOS net returns on the passive twin's net returns (same costs)."""
        bw = strat.benchmark_weights(sub, strat.param_grid[0])
        if bw is None:
            return None
        bw = bw.reindex(wf.close.index).fillna(0.0)
        b_net = run_backtest(wf.close, bw, self.costs, flat_eod=False).daily_net
        out = M.alpha_vs_benchmark(net, b_net)
        out["description"] = (strat.benchmark_weights.__doc__ or "").strip().splitlines()[0].rstrip(".")
        return out

    def _subperiods(self, strat, wf: V.WalkForwardResult, sub: dict[str, pd.DataFrame] | None,
                    net: pd.Series) -> dict | None:
        """Split OOS into pre-publication vs post-publication subperiods when strategy defines post_pub_date (W1/O38)."""
        split_str = getattr(strat, "post_pub_date", None)
        if not split_str:
            return None
        split_ts = pd.Timestamp(split_str)
        idx = pd.DatetimeIndex(pd.to_datetime(net.index))
        if idx.tz is not None:
            idx = idx.tz_localize(None)
        s_net = pd.Series(net.to_numpy(), index=idx)

        bench_net = None
        if sub is not None and not strat.flat_eod:
            try:
                bw = strat.benchmark_weights(sub, strat.param_grid[0])
                if bw is not None:
                    bw = bw.reindex(wf.close.index).fillna(0.0)
                    b_raw = run_backtest(wf.close, bw, self.costs, flat_eod=False).daily_net
                    b_idx = pd.DatetimeIndex(pd.to_datetime(b_raw.index))
                    if b_idx.tz is not None:
                        b_idx = b_idx.tz_localize(None)
                    bench_net = pd.Series(b_raw.to_numpy(), index=b_idx)
            except Exception:
                bench_net = None

        parts = []
        for label, mask in ((f"pre-{split_str}", idx < split_ts), (f"post-{split_str}", idx >= split_ts)):
            sub_r = s_net.loc[mask]
            if len(sub_r) == 0:
                continue
            sm = M.summary(sub_r)
            rec = {"period": label, "days": sm["days"], "sharpe": sm["sharpe"],
                   "cagr": sm["cagr"], "t_stat": sm["t_stat"], "max_drawdown": sm["max_drawdown"]}
            if bench_net is not None:
                ab = M.alpha_vs_benchmark(sub_r, bench_net.loc[mask])
                rec["alpha_t"] = ab["alpha_t"]
                rec["bench_sharpe"] = ab["bench_sharpe"]
            parts.append(rec)
        return {"split_date": split_str, "rows": parts} if parts else None

    def _tax_krw(self, wf: V.WalkForwardResult) -> dict:
        """Compute KRW after-tax annual P&L on primary-account net returns (O33/O40; reporting only, not in verdict)."""
        prim_cm = CostModel.for_account(self.cfg.primary_account, slippage_bps=self.cfg.slippage_bps)
        prim_net = run_backtest(wf.close, wf.oos_weights, prim_cm, flat_eod=wf.flat_eod).daily_net
        out = annual_krw_after_tax(
            prim_net,
            fx_close=self._fx_close,
            capital_krw=self.cfg.capital_krw,
            tax_account=self.cfg.tax_account,
            fx_fallback=self.cfg.fx_fallback,
        )
        out["cost_account"] = self.cfg.primary_account
        return out

    def _score(self, label, strat, wf: V.WalkForwardResult, sub: dict[str, pd.DataFrame] | None = None) -> dict:
        daily = wf.oos.daily
        summ = M.summary(daily["net"], daily["turnover"])
        n_trials = self._total_trials() + len(strat.param_grid)
        td = wf.trial_daily
        per_period = [M.sharpe(td[c], annualise=False) for c in td.columns] if td is not None else None
        dsr = M.deflated_sharpe_ratio(daily["net"], n_trials=n_trials, trial_sharpes=per_period)
        pbo = V.pbo_cscv(td) if td is not None else {"pbo": float("nan")}
        rnd = V.sign_randomization_test(daily["gross"], daily["cost"])
        row = {
            "label": label,
            "strategy": strat.describe(),
            "summary": summ,
            "cost_stress": wf.cost_stress,
            "break_even_bps": wf.oos.break_even_bps,
            "n_trades": wf.oos.n_trades,
            "dsr": dsr,
            "n_trials_counted": n_trials,
            "pbo": pbo,
            "random_test": rnd,
            "folds": wf.folds,
            "equity": (1 + daily["net"]).cumprod(),
            "equity_gross": (1 + daily["gross"]).cumprod(),
        }
        if sub is not None and not strat.flat_eod:
            try:
                row["benchmark"] = self._benchmark(strat, wf, sub, daily["net"])
            except Exception as e:  # a broken benchmark is reported, and the alpha check is then skipped
                row["benchmark"] = {"error": str(e)}
        row["verdict"], row["reasons"] = self._verdict(row)
        row["account"] = self._account_check(wf)
        decisions = int((wf.oos_weights.diff().abs().sum(axis=1) > 1e-12).sum())
        row["n_decisions"] = decisions
        row["warnings"] = []
        if not strat.flat_eod and decisions < ACCOUNT_CRITERIA["min_decisions_warn"]:
            row["warnings"].append(f"only {decisions} rebalancing decisions out of sample: the effective sample is "
                                   f"decisions, not days")
        row["verdict_display"] = (f"{row['verdict']} (US account only)"
                                  if row["verdict"] == "PROMISING" and row["account"]["verdict"] != "FEASIBLE"
                                  else row["verdict"])
        if sub is not None:
            try:
                row["regimes"] = self._regimes(daily["net"], sub)
            except Exception as e:  # diagnostics must never kill a run
                row["regimes"] = {"error": str(e)}
        try:
            sp = self._subperiods(strat, wf, sub, daily["net"])
            if sp is not None:
                row["subperiods"] = sp
        except Exception as e:
            row["subperiods"] = {"error": str(e)}
        try:
            row["tax_krw"] = self._tax_krw(wf)
        except Exception as e:
            row["tax_krw"] = {"error": str(e)}
        self._say(f"{label}: OOS Sharpe {summ['sharpe']:.2f} (2x cost {wf.cost_stress['2x']:.2f}), "
                  f"DSR {dsr:.2f}, PBO {pbo['pbo']:.2f}, random pct {rnd['percentile']:.2f} -> {row['verdict']}")
        self._append_trials(label, strat, row)
        return row

    @staticmethod
    def _verdict(r) -> tuple[str, list[str]]:
        c, s, reasons = CRITERIA, r["summary"], []
        if s["days"] < c["min_oos_days"]:
            reasons.append(f"only {s['days']} OOS days (< {c['min_oos_days']}): statistics are not reliable")
        checks = [
            (s["sharpe"] > c["oos_sharpe_1x"], f"OOS Sharpe {s['sharpe']:.2f} <= {c['oos_sharpe_1x']}"),
            (r["cost_stress"]["2x"] > c["oos_sharpe_2x"], f"Sharpe at 2x costs {r['cost_stress']['2x']:.2f} <= 0"),
            (r["dsr"] > c["dsr"], f"Deflated Sharpe {r['dsr']:.2f} <= {c['dsr']}"),
            (not (r["pbo"]["pbo"] >= c["pbo_max"]), f"PBO {r['pbo']['pbo']:.2f} >= {c['pbo_max']}"),
            (r["random_test"]["percentile"] > c["random_percentile"],
             f"beats only {r['random_test']['percentile']:.0%} of random-direction twins"),
            (s["t_stat"] > c["t_stat"], f"t-stat {s['t_stat']:.2f} <= {c['t_stat']} (Harvey-Liu-Zhu hurdle)"),
        ]
        b = r.get("benchmark")
        if b and "alpha_t" in b:
            checks.append((b["alpha_t"] > c["alpha_t"],
                           f"alpha t-stat vs passive twin {b['alpha_t']:.2f} <= {c['alpha_t']} (beta "
                           f"{b['beta']:.2f}): the Sharpe is mostly the risk premium, not timing"))
        reasons += [msg for ok, msg in checks if not ok]
        if s["days"] < c["min_oos_days"]:
            return "INSUFFICIENT_DATA", reasons
        return ("PROMISING" if not reasons else "REJECT"), reasons

    # ------------------------------------------------------------------ trial ledger
    def _ledger(self) -> Path:
        return Path(self.cfg.out_dir) / "trials.jsonl"

    def _total_trials(self) -> int:
        p = self._ledger()
        if not p.exists():
            return 0
        return sum(json.loads(l).get("n_params", 1) for l in p.read_text(encoding="utf-8").splitlines() if l.strip())

    def _append_trials(self, label, strat, row):
        p = self._ledger()
        p.parent.mkdir(parents=True, exist_ok=True)
        rec = {"run_id": self.run_id, "label": label, "n_params": len(strat.param_grid),
               "source": self.cfg.source, "period": [self.cfg.start, self.cfg.end],
               "oos_sharpe": row["summary"]["sharpe"], "verdict": row.get("verdict")}
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")

    # ------------------------------------------------------------------ main
    def run(self) -> dict:
        self.out.mkdir(parents=True, exist_ok=True)
        self._say(f"run {self.run_id}: config {asdict(self.cfg)}")
        bars = self.load()
        self._fx_close = self._load_fx()
        rows = []
        for name in self.cfg.strategies:
            universe = self.cfg.pair if REGISTRY[name]().n_symbols == 2 else self.cfg.symbols
            if not universe:
                self._say(f"{name}: needs `pair` in config, skipped")
                continue
            rows += self.evaluate(name, bars, universe)
        from .report import write_report
        paths = write_report(self, rows)
        if self.cfg.llm_summary:
            from .llm import narrate
            try:
                text = narrate(paths["json"])
                (self.out / "commentary_ko.md").write_text(text, encoding="utf-8")
                paths["commentary"] = self.out / "commentary_ko.md"
            except Exception as e:  # the numeric report is the product; commentary is optional
                self._say(f"LLM commentary skipped: {e}")
        self._say(f"report: {paths['markdown']}")
        return {"rows": rows, "paths": paths}


def combine_strategies(daily_returns: pd.DataFrame, shrink: float = 0.1) -> pd.Series:
    """Inverse-variance-style blend with a shrunk covariance (Pedersen, Babu & Levine 2021).

    Sigma_s = (1-shrink) Sigma + shrink diag(Sigma); w ~ Sigma_s^-1 1, normalised to sum 1.
    Fit the weights on training data and apply them out of sample.
    """
    S = daily_returns.cov().to_numpy()
    Ss = (1 - shrink) * S + shrink * np.diag(np.diag(S))
    w = np.linalg.solve(Ss, np.ones(len(S)))
    w = w / w.sum()
    return pd.Series(w, index=daily_returns.columns, name="weight")
