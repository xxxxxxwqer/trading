#!/usr/bin/env python3
"""
AI Trading Arena 30-Day Operational Post-Mortem (Pre-Registered & Sealed).

Spec: hedge-fund/research/specs/arena_30d_postmortem_spec.md (v1.0-sealed)
Pure Python stdlib. 100% read-only on state/ and git history.

Hard guardrails:
  - Fails closed (exit code 2, COMPETITION_IN_PROGRESS_GUARD) when
    trading_days_completed < total_trading_days (30), unless --allow-incomplete
    is explicitly supplied for testing.
  - Strictly separates Control/Benchmark agents from Rule-Based Quant,
    Filing-Style Learned, and LLM agents.
  - Reconstructs full Day 1..30 state/llm_cycle_logs.json from git history
    because live state/llm_cycle_logs.json retains only the latest 120 rows.
  - Never quotes Arena dashboard's broken luck_vs_skill (|t| >= 1.96 vs
    ctrl_random) as evidence of skill.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SPEC_VERSION = "v1.0-sealed"
DEFAULT_SEED = 20270108
DEFAULT_BOOTSTRAP_DRAWS = 5000
EXIT_INCOMPLETE_GUARD = 2

ISOLATED_CONTROL_IDS = frozenset({"ctrl_spy", "ctrl_random"})
STATIC_BENCHMARK_IDS = frozenset({"megacap5_hold"})
ALL_CONTROL_IDS = ISOLATED_CONTROL_IDS | STATIC_BENCHMARK_IDS

Z_POWER_80 = 0.8416212335729143  # Phi^{-1}(0.80)


def sha256_lf(path: Path) -> Optional[str]:
    """Return SHA-256 of a file with CRLF normalized to LF, or None if missing."""
    if not path.is_file():
        return None
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse standard normal CDF via bisection (1e-12 precision, pure stdlib)."""
    if not (0.0 < p < 1.0):
        raise ValueError(f"p must be in (0, 1), got {p}")
    lo, hi = -10.0, 10.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def expected_max_iid_normal(m: int, n_steps: int = 800) -> float:
    """Exact E[max(Z_1..Z_m)] for i.i.d. N(0,1) via composite Simpson quadrature."""
    if m <= 1:
        return 0.0
    if n_steps % 2 == 1:
        n_steps += 1
    a, b = -8.0, 8.0
    h = (b - a) / n_steps

    def integrand(x: float) -> float:
        c = norm_cdf(x)
        if c <= 0.0:
            return 0.0
        return x * m * (c ** (m - 1)) * norm_pdf(x)

    total = integrand(a) + integrand(b)
    for k in range(1, n_steps):
        x = a + k * h
        total += (4.0 if k % 2 == 1 else 2.0) * integrand(x)
    return total * h / 3.0


def sample_std(values: Sequence[float]) -> float:
    if len(values) < 2:
        return 0.0
    return statistics.stdev(values)


def pearson_corr(xs: Sequence[float], ys: Sequence[float]) -> Optional[float]:
    n = min(len(xs), len(ys))
    if n < 3:
        return None
    mx = sum(xs[:n]) / n
    my = sum(ys[:n]) / n
    num = 0.0
    dx2 = 0.0
    dy2 = 0.0
    for i in range(n):
        dx = xs[i] - mx
        dy = ys[i] - my
        num += dx * dy
        dx2 += dx * dx
        dy2 += dy * dy
    denom = math.sqrt(dx2 * dy2)
    if denom <= 1e-15:
        return None
    return max(-1.0, min(1.0, num / denom))


def compound_returns(rets: Sequence[float]) -> float:
    val = 1.0
    for r in rets:
        val *= 1.0 + r
    return val - 1.0


def percentile_sorted(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def classify_cohort(agent_id: str, raw_category: str) -> Tuple[str, str]:
    """Return (cohort_label, role_group) with strict control isolation."""
    cat_low = (raw_category or "").strip().lower()
    if agent_id in ISOLATED_CONTROL_IDS:
        return ("Control — Market / Random", "control")
    if agent_id in STATIC_BENCHMARK_IDS:
        return ("Benchmark — Static Hold", "control")
    if "control" in cat_low or "benchmark" in cat_low:
        return ("Control / Benchmark (Other)", "control")
    if "llm" in cat_low or "gemini" in cat_low:
        return ("LLM Trader (Gemini Flash)", "llm")
    if "filing" in cat_low or "style" in cat_low:
        return ("Filing-Style Learned", "rule_based")
    if "coded" in cat_low:
        return ("Rule-Based Quant", "rule_based")
    return (raw_category or "Other", "rule_based")


def classify_fallback_reason(reasoning: str) -> str:
    low = (reasoning or "").lower()
    if "429" in low or "resource_exhausted" in low or "quota" in low or "rate limit" in low:
        return "HTTP_429_QUOTA"
    if "503" in low or "unavailable" in low or "overloaded" in low:
        return "HTTP_503_UNAVAILABLE"
    if "timeout" in low or "timed out" in low:
        return "TIMEOUT"
    return "OTHER_FALLBACK"


def merge_llm_log_snapshots(
    snapshots: Sequence[Sequence[Dict[str, Any]]]
) -> List[Dict[str, Any]]:
    """
    Merge multiple chronological snapshots of llm_cycle_logs.json and deduplicate
    on (timestamp_utc, agent_id). Later snapshots overwrite only if identical key
    exists; entries are returned sorted by (timestamp_utc, agent_id).
    """
    merged: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for snap in snapshots:
        if not isinstance(snap, list):
            continue
        for row in snap:
            if not isinstance(row, dict):
                continue
            ts = str(row.get("timestamp_utc") or "").strip()
            aid = str(row.get("agent_id") or "").strip()
            if not ts or not aid:
                continue
            merged[(ts, aid)] = row
    return [merged[k] for k in sorted(merged.keys())]


def reconstruct_llm_logs_from_git(
    repo_root: Path,
    rel_log_path: str,
    live_log_file: Path,
    use_git_history: bool = True,
) -> Dict[str, Any]:
    """
    Reconstruct full unique LLM cycle logs across git history (oldest -> newest)
    plus the current live JSON file using a single `git cat-file --batch` pass.
    """
    snapshots: List[List[Dict[str, Any]]] = []
    commits_scanned = 0
    commits_parsed = 0
    git_error: Optional[str] = None

    if use_git_history and (repo_root / ".git").exists():
        try:
            log_proc = subprocess.run(
                [
                    "git",
                    "-C",
                    str(repo_root),
                    "log",
                    "--reverse",
                    "--format=%H",
                    "--",
                    rel_log_path,
                ],
                capture_output=True,
                check=False,
            )
            if log_proc.returncode == 0:
                shas = [
                    line.strip()
                    for line in log_proc.stdout.decode("utf-8", errors="replace").splitlines()
                    if line.strip()
                ]
                commits_scanned = len(shas)
                if shas:
                    queries = "".join(f"{sha}:{rel_log_path}\n" for sha in shas).encode("utf-8")
                    batch_proc = subprocess.run(
                        ["git", "-C", str(repo_root), "cat-file", "--batch"],
                        input=queries,
                        capture_output=True,
                        check=False,
                    )
                    if batch_proc.returncode == 0:
                        raw = batch_proc.stdout
                        pos = 0
                        total_len = len(raw)
                        while pos < total_len:
                            nl = raw.find(b"\n", pos)
                            if nl == -1:
                                break
                            header = raw[pos:nl].decode("utf-8", errors="replace").strip()
                            pos = nl + 1
                            if not header:
                                continue
                            parts = header.split()
                            if len(parts) >= 2 and parts[-1] == "missing":
                                continue
                            if len(parts) < 3:
                                break
                            size = int(parts[2])
                            blob = raw[pos : pos + size]
                            pos += size
                            if pos < total_len and raw[pos : pos + 1] == b"\n":
                                pos += 1
                            try:
                                parsed = json.loads(blob.decode("utf-8", errors="replace"))
                                if isinstance(parsed, list):
                                    snapshots.append(parsed)
                                    commits_parsed += 1
                            except json.JSONDecodeError:
                                continue
                    else:
                        git_error = batch_proc.stderr.decode("utf-8", errors="replace").strip()
            else:
                git_error = log_proc.stderr.decode("utf-8", errors="replace").strip()
        except OSError as exc:
            git_error = str(exc)

    live_count = 0
    if live_log_file.is_file():
        try:
            live_data = json.loads(live_log_file.read_text(encoding="utf-8"))
            if isinstance(live_data, list):
                live_count = len(live_data)
                snapshots.append(live_data)
        except (OSError, json.JSONDecodeError):
            pass

    records = merge_llm_log_snapshots(snapshots)
    dates = sorted({str(r.get("trading_date_et") or "") for r in records if r.get("trading_date_et")})
    return {
        "records": records,
        "commits_scanned": commits_scanned,
        "commits_parsed": commits_parsed,
        "live_file_entries": live_count,
        "total_unique_entries": len(records),
        "first_date_et": dates[0] if dates else None,
        "last_date_et": dates[-1] if dates else None,
        "distinct_dates": len(dates),
        "git_history_used": use_git_history and commits_scanned > 0,
        "git_error": git_error,
    }


def extract_eod_daily_returns(
    agent: Dict[str, Any],
    active_dates: Sequence[str],
) -> Tuple[List[float], List[float], int, float]:
    """
    Collapse intraday equity_curve snapshots to one EOD equity per active_dates
    entry (last timestamp per trading_date_et). Carry forward prior EOD equity
    if a date is missing and count missing_dates.
    Returns (daily_returns, eod_equities, missing_dates, final_eq_diff_usd).
    """
    initial_cash = float(agent.get("initial_cash", 10000.0))
    latest_by_date: Dict[str, Tuple[str, int, float]] = {}
    for idx, pt in enumerate(agent.get("equity_curve") or []):
        d = str(pt.get("trading_date_et") or "").strip()
        if not d:
            continue
        ts = str(pt.get("timestamp") or "")
        eq = float(pt.get("equity", initial_cash))
        prev = latest_by_date.get(d)
        if prev is None or (ts, idx) >= (prev[0], prev[1]):
            latest_by_date[d] = (ts, idx, eq)

    daily_rets: List[float] = []
    eod_eqs: List[float] = []
    missing = 0
    prev_eq = initial_cash
    for d in active_dates:
        if d in latest_by_date:
            eq = latest_by_date[d][2]
            r = (eq / prev_eq - 1.0) if prev_eq > 0.0 else 0.0
            prev_eq = eq
        else:
            missing += 1
            r = 0.0
            eq = prev_eq
        daily_rets.append(r)
        eod_eqs.append(eq)

    reported_eq = float(agent.get("equity", prev_eq))
    final_diff = abs(reported_eq - prev_eq)
    return daily_rets, eod_eqs, missing, final_diff


def analyze_agent(
    agent: Dict[str, Any],
    active_dates: Sequence[str],
) -> Dict[str, Any]:
    aid = str(agent.get("agent_id") or "")
    name = str(agent.get("name") or aid)
    raw_cat = str(agent.get("category") or "")
    cohort, role_group = classify_cohort(aid, raw_cat)

    initial_cash = float(agent.get("initial_cash", 10000.0))
    equity = float(agent.get("equity", initial_cash))
    net_return_pct = ((equity / initial_cash) - 1.0) * 100.0 if initial_cash > 0 else 0.0
    max_dd_pct = float(agent.get("max_drawdown_pct", 0.0))

    daily_rets, _eod_eqs, missing_dates, final_eq_diff = extract_eod_daily_returns(
        agent, active_dates
    )
    daily_std_pct = sample_std(daily_rets) * 100.0

    trades = agent.get("trades") or []
    buys = [t for t in trades if str(t.get("side") or "").upper() == "BUY"]
    sells = [t for t in trades if str(t.get("side") or "").upper() == "SELL"]
    positions = agent.get("positions") or {}
    open_positions = len(positions) if isinstance(positions, dict) else 0

    spread_usd = sum(float(t.get("spread_cost_dollars") or 0.0) for t in trades)
    slippage_usd = sum(float(t.get("slippage_cost_dollars") or 0.0) for t in trades)
    commission_usd = sum(float(t.get("commission_dollars") or 0.0) for t in trades)
    total_friction_usd = spread_usd + slippage_usd + commission_usd
    friction_drag_pct = (total_friction_usd / initial_cash * 100.0) if initial_cash > 0 else 0.0
    gross_notional_usd = sum(float(t.get("notional_dollars") or 0.0) for t in trades)
    gross_turnover_x = (gross_notional_usd / initial_cash) if initial_cash > 0 else 0.0

    exit_counts: Counter[str] = Counter()
    ticker_pnl: Dict[str, float] = defaultdict(float)
    wins = 0
    for t in sells:
        ex = str(t.get("exit_reason") or "UNSPECIFIED").strip() or "UNSPECIFIED"
        exit_counts[ex] += 1
        rpnl = float(t.get("realized_pnl") or 0.0)
        if rpnl > 0.0:
            wins += 1
        tk = str(t.get("ticker") or "UNKNOWN")
        ticker_pnl[tk] += rpnl

    if isinstance(positions, dict):
        for tk, pos in positions.items():
            if isinstance(pos, dict):
                ticker_pnl[str(pos.get("ticker") or tk)] += float(pos.get("unrealized_pnl") or 0.0)

    abs_sum = sum(abs(v) for v in ticker_pnl.values())
    if ticker_pnl and abs_sum > 1e-9:
        top1_ticker, top1_pnl = max(ticker_pnl.items(), key=lambda kv: abs(kv[1]))
        top1_abs_share_pct = abs(top1_pnl) / abs_sum * 100.0
    else:
        top1_ticker = None
        top1_pnl = 0.0
        top1_abs_share_pct = 0.0

    rejections = agent.get("rejections") or []
    rej_reasons: Counter[str] = Counter(
        str(r.get("reason") or "UNSPECIFIED") for r in rejections if isinstance(r, dict)
    )

    return {
        "agent_id": aid,
        "name": name,
        "raw_category": raw_cat,
        "cohort": cohort,
        "role_group": role_group,
        "status": str(agent.get("status") or ""),
        "initial_cash": round(initial_cash, 2),
        "equity": round(equity, 2),
        "net_return_pct": round(net_return_pct, 4),
        "max_drawdown_pct": round(max_dd_pct, 4),
        "daily_std_pct": round(daily_std_pct, 4),
        "missing_trading_dates": missing_dates,
        "final_eq_curve_diff_usd": round(final_eq_diff, 4),
        "total_trades": len(trades),
        "buy_fills": len(buys),
        "closed_trades": len(sells),
        "win_rate_closed_pct": round(100.0 * wins / len(sells), 2) if sells else None,
        "open_positions": open_positions,
        "zero_trade_flag": len(trades) == 0,
        "gross_notional_usd": round(gross_notional_usd, 2),
        "gross_turnover_x": round(gross_turnover_x, 3),
        "spread_usd": round(spread_usd, 2),
        "slippage_usd": round(slippage_usd, 2),
        "commission_usd": round(commission_usd, 2),
        "total_friction_usd": round(total_friction_usd, 2),
        "friction_drag_pct": round(friction_drag_pct, 4),
        "top1_ticker": top1_ticker,
        "top1_net_pnl_usd": round(top1_pnl, 2),
        "top1_abs_pnl_share_pct": round(top1_abs_share_pct, 2),
        "exit_reasons": dict(sorted(exit_counts.items())),
        "rejections_count": len(rejections),
        "rejection_reasons": dict(sorted(rej_reasons.items())),
        "_daily_returns": daily_rets,
    }


def compute_zero_skill_null_and_power(
    agent_metrics: Sequence[Dict[str, Any]],
    active_dates: Sequence[str],
    n_draws: int = DEFAULT_BOOTSTRAP_DRAWS,
    seed: int = DEFAULT_SEED,
) -> Dict[str, Any]:
    """Compute pre-registered Zero-Skill Null (A & B) and 80%-power MDEs."""
    n_days = len(active_dates)
    strat_all = [a for a in agent_metrics if a["role_group"] != "control"]
    strat_active = [a for a in strat_all if not a["zero_trade_flag"]]

    # Observed daily stds & pairwise correlations over active non-control strategies
    active_series = [
        (a["agent_id"], a["_daily_returns"])
        for a in strat_active
        if sample_std(a["_daily_returns"]) > 1e-12
    ]
    stds = [sample_std(s) for _, s in active_series]
    median_std_d = statistics.median(stds) if stds else 0.0
    mean_std_d = statistics.mean(stds) if stds else 0.0

    corrs: List[float] = []
    for i in range(len(active_series)):
        for j in range(i + 1, len(active_series)):
            c = pearson_corr(active_series[i][1], active_series[j][1])
            if c is not None:
                corrs.append(c)
    mean_rho = statistics.mean(corrs) if corrs else 0.0
    rho_eff = max(0.0, min(0.9999, mean_rho))

    obs_max_strat_pct = max((a["net_return_pct"] for a in strat_all), default=0.0)
    obs_max_agent = max(strat_all, key=lambda a: a["net_return_pct"])["agent_id"] if strat_all else None

    def equicorr_null_for_m(m: int, rng_seed: int) -> Dict[str, Any]:
        if m <= 0 or n_days <= 0 or median_std_d <= 0.0:
            return {"m": m, "e_max_pct": 0.0, "mc_e_max_pct": 0.0, "p95_max_pct": 0.0}
        sigma_t = median_std_d * math.sqrt(n_days)
        e_max = sigma_t * math.sqrt(1.0 - rho_eff) * expected_max_iid_normal(m)
        rng = random.Random(rng_seed)
        s_common = sigma_t * math.sqrt(rho_eff)
        s_idio = sigma_t * math.sqrt(1.0 - rho_eff)
        maxima: List[float] = []
        for _ in range(n_draws):
            z0 = rng.gauss(0.0, 1.0)
            z_max = max(rng.gauss(0.0, 1.0) for _ in range(m))
            maxima.append((s_common * z0 + s_idio * z_max) * 100.0)
        maxima.sort()
        return {
            "m": m,
            "e_max_pct": round(e_max * 100.0, 2),
            "mc_e_max_pct": round(statistics.mean(maxima), 2),
            "p95_max_pct": round(percentile_sorted(maxima, 0.95), 2),
        }

    null_a_active = equicorr_null_for_m(len(strat_active), seed)
    null_a_all = equicorr_null_for_m(len(strat_all), seed + 1)

    # Null (B): Zero-Centered Paired-Date Rademacher Bootstrap over all strat_all
    boot_maxima: List[float] = []
    if strat_all and n_days > 0:
        centered = []
        for a in strat_all:
            rets = a["_daily_returns"]
            mu = sum(rets) / len(rets) if rets else 0.0
            centered.append([r - mu for r in rets])
        rng = random.Random(seed + 2)
        for _ in range(n_draws):
            idxs = [rng.randrange(n_days) for _ in range(n_days)]
            signs = [1.0 if rng.getrandbits(1) else -1.0 for _ in range(n_days)]
            best = -1e9
            for series in centered:
                prod = 1.0
                for idx, sgn in zip(idxs, signs):
                    r = sgn * series[idx]
                    prod *= max(0.01, 1.0 + r)
                cum_pct = (prod - 1.0) * 100.0
                if cum_pct > best:
                    best = cum_pct
            boot_maxima.append(best)
        boot_maxima.sort()
        exceed = sum(1 for x in boot_maxima if x >= obs_max_strat_pct)
        p_max = (1 + exceed) / (len(boot_maxima) + 1)
        null_b = {
            "m": len(strat_all),
            "draws": n_draws,
            "seed": seed + 2,
            "e_max_pct": round(statistics.mean(boot_maxima), 2),
            "p95_max_pct": round(percentile_sorted(boot_maxima, 0.95), 2),
            "empirical_p_max": round(p_max, 4),
        }
    else:
        null_b = {
            "m": len(strat_all),
            "draws": 0,
            "seed": seed + 2,
            "e_max_pct": 0.0,
            "p95_max_pct": 0.0,
            "empirical_p_max": 1.0,
        }

    # 80%-power MDEs (two-sided alpha=0.05)
    by_id = {a["agent_id"]: a for a in agent_metrics}
    spy = by_id.get("ctrl_spy")
    mde_vs_spy_unadj_pct = None
    mde_vs_spy_bonf_pct = None
    median_active_te_daily_pct = None
    if spy and strat_active and n_days >= 2:
        spy_r = spy["_daily_returns"]
        te_stds = [
            sample_std([a["_daily_returns"][t] - spy_r[t] for t in range(n_days)])
            for a in strat_active
        ]
        med_te = statistics.median(te_stds)
        median_active_te_daily_pct = round(med_te * 100.0, 4)
        z_unadj = norm_ppf(1.0 - 0.05 / 2.0)
        z_bonf = norm_ppf(1.0 - 0.05 / (2.0 * max(1, len(strat_all))))
        mde_vs_spy_unadj_pct = round((z_unadj + Z_POWER_80) * med_te * math.sqrt(n_days) * 100.0, 2)
        mde_vs_spy_bonf_pct = round((z_bonf + Z_POWER_80) * med_te * math.sqrt(n_days) * 100.0, 2)

    llm_agents = [a for a in strat_all if a["role_group"] == "llm"]
    rule_agents = [a for a in strat_all if a["role_group"] == "rule_based"]
    mde_llm_vs_rule_pct = None
    obs_llm_minus_rule_pct = None
    if llm_agents and rule_agents and n_days >= 2:
        spread_series = []
        for t in range(n_days):
            llm_t = sum(a["_daily_returns"][t] for a in llm_agents) / len(llm_agents)
            rule_t = sum(a["_daily_returns"][t] for a in rule_agents) / len(rule_agents)
            spread_series.append(llm_t - rule_t)
        spread_std_d = sample_std(spread_series)
        z_unadj = norm_ppf(1.0 - 0.05 / 2.0)
        mde_llm_vs_rule_pct = round((z_unadj + Z_POWER_80) * spread_std_d * math.sqrt(n_days) * 100.0, 2)
        obs_llm_minus_rule_pct = round(
            statistics.mean(a["net_return_pct"] for a in llm_agents)
            - statistics.mean(a["net_return_pct"] for a in rule_agents),
            2,
        )

    return {
        "n_trading_days": n_days,
        "n_non_control_strategies": len(strat_all),
        "n_active_trading_strategies": len(strat_active),
        "observed_max_strategy_id": obs_max_agent,
        "observed_max_strategy_return_pct": round(obs_max_strat_pct, 2),
        "median_daily_vol_active_pct": round(median_std_d * 100.0, 4),
        "mean_daily_vol_active_pct": round(mean_std_d * 100.0, 4),
        "mean_pairwise_corr_active": round(mean_rho, 4),
        "null_a_equicorr_active": null_a_active,
        "null_a_equicorr_all": null_a_all,
        "null_b_paired_rademacher_bootstrap": null_b,
        "mde_80pct_power": {
            "median_daily_te_vs_spy_pct": median_active_te_daily_pct,
            "single_agent_vs_spy_unadj_pct": mde_vs_spy_unadj_pct,
            "single_agent_vs_spy_bonferroni_pct": mde_vs_spy_bonf_pct,
            "llm_mean_vs_rule_mean_pct": mde_llm_vs_rule_pct,
            "observed_llm_minus_rule_pct": obs_llm_minus_rule_pct,
        },
    }


def analyze_llm_diagnostics(
    llm_records: Sequence[Dict[str, Any]],
    agent_metrics: Sequence[Dict[str, Any]],
    active_dates: Sequence[str],
) -> Dict[str, Any]:
    """Build dual LLM diagnostics: All-Days/All-Decisions vs Clean-Days/Non-Fallback."""
    llm_agents = {a["agent_id"]: a for a in agent_metrics if a["role_group"] == "llm"}
    by_agent: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    reason_counts: Counter[str] = Counter()
    dates_with_429: set[str] = set()
    dates_with_503: set[str] = set()
    dates_with_any_fallback: set[str] = set()

    for rec in llm_records:
        aid = str(rec.get("agent_id") or "")
        by_agent[aid].append(rec)
        if rec.get("is_fallback"):
            cat = classify_fallback_reason(str(rec.get("reasoning") or ""))
            reason_counts[cat] += 1
            dt = str(rec.get("trading_date_et") or "")
            if dt:
                dates_with_any_fallback.add(dt)
                if cat == "HTTP_429_QUOTA":
                    dates_with_429.add(dt)
                elif cat == "HTTP_503_UNAVAILABLE":
                    dates_with_503.add(dt)

    per_agent: List[Dict[str, Any]] = []
    for aid in sorted(llm_agents.keys()):
        a = llm_agents[aid]
        recs = by_agent.get(aid, [])
        all_actions: Counter[str] = Counter()
        clean_actions: Counter[str] = Counter()
        agent_fb_reasons: Counter[str] = Counter()
        fb_dates: set[str] = set()
        fb_count = 0

        for rec in recs:
            act = str(rec.get("action") or "HOLD").upper()
            all_actions[act] += 1
            if rec.get("is_fallback"):
                fb_count += 1
                agent_fb_reasons[classify_fallback_reason(str(rec.get("reasoning") or ""))] += 1
                dt = str(rec.get("trading_date_et") or "")
                if dt:
                    fb_dates.add(dt)
            else:
                clean_actions[act] += 1

        daily_rets = a["_daily_returns"]
        clean_rets = [r for d, r in zip(active_dates, daily_rets) if d not in fb_dates]
        fb_rets = [r for d, r in zip(active_dates, daily_rets) if d in fb_dates]

        per_agent.append(
            {
                "agent_id": aid,
                "name": a["name"],
                "all_days_return_pct": round(a["net_return_pct"], 2),
                "clean_days_return_pct_diagnostic": round(compound_returns(clean_rets) * 100.0, 2),
                "fallback_days_return_pct_diagnostic": round(compound_returns(fb_rets) * 100.0, 2),
                "clean_days_count": len(clean_rets),
                "fallback_days_count": len(fb_rets),
                "total_decisions": len(recs),
                "fallback_decisions": fb_count,
                "fallback_rate_pct": round(100.0 * fb_count / len(recs), 2) if recs else 0.0,
                "fallback_reasons": dict(sorted(agent_fb_reasons.items())),
                "actions_all_including_forced_hold": dict(sorted(all_actions.items())),
                "actions_valid_api_excluding_forced_hold": dict(sorted(clean_actions.items())),
                "buy_fills_executed": a["buy_fills"],
                "closed_trades": a["closed_trades"],
                "zero_trade_flag": a["zero_trade_flag"],
            }
        )

    total_dec = sum(x["total_decisions"] for x in per_agent)
    total_fb = sum(x["fallback_decisions"] for x in per_agent)
    return {
        "total_llm_decisions": total_dec,
        "total_forced_hold_fallbacks": total_fb,
        "overall_fallback_rate_pct": round(100.0 * total_fb / total_dec, 2) if total_dec else 0.0,
        "fallback_reason_breakdown": dict(sorted(reason_counts.items())),
        "distinct_dates_with_any_fallback": len(dates_with_any_fallback),
        "distinct_dates_with_429": len(dates_with_429),
        "distinct_dates_with_503": len(dates_with_503),
        "cohort_mean_all_days_return_pct": round(
            statistics.mean(x["all_days_return_pct"] for x in per_agent), 2
        )
        if per_agent
        else 0.0,
        "cohort_mean_clean_days_diagnostic_pct": round(
            statistics.mean(x["clean_days_return_pct_diagnostic"] for x in per_agent), 2
        )
        if per_agent
        else 0.0,
        "per_agent": per_agent,
        "caveat": (
            "clean_days_return_pct_diagnostic excludes dates with >=1 API fallback for that agent; "
            "it is an operational exposure diagnostic ONLY, NOT a counterfactual return."
        ),
    }


def summarize_cohorts(agent_metrics: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    order = [
        "Control — Market / Random",
        "Benchmark — Static Hold",
        "Rule-Based Quant",
        "Filing-Style Learned",
        "LLM Trader (Gemini Flash)",
    ]
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for a in agent_metrics:
        grouped[a["cohort"]].append(a)
    for k in sorted(grouped.keys()):
        if k not in order:
            order.append(k)

    rows: List[Dict[str, Any]] = []
    for label in order:
        members = grouped.get(label)
        if not members:
            continue
        rets = [m["net_return_pct"] for m in members]
        dds = [m["max_drawdown_pct"] for m in members]
        closed = [m["closed_trades"] for m in members]
        frictions = [m["total_friction_usd"] for m in members]
        turnovers = [m["gross_turnover_x"] for m in members]
        rows.append(
            {
                "cohort": label,
                "count": len(members),
                "zero_trade_count": sum(1 for m in members if m["zero_trade_flag"]),
                "mean_return_pct": round(statistics.mean(rets), 2),
                "median_return_pct": round(statistics.median(rets), 2),
                "min_return_pct": round(min(rets), 2),
                "max_return_pct": round(max(rets), 2),
                "median_max_dd_pct": round(statistics.median(dds), 2),
                "median_closed_trades": round(statistics.median(closed), 1),
                "total_closed_trades": sum(closed),
                "mean_turnover_x": round(statistics.mean(turnovers), 2),
                "total_friction_usd": round(sum(frictions), 2),
                "total_rejections": sum(m["rejections_count"] for m in members),
            }
        )

    # Also add combined non-control Rule-Based (Coded 27 + Filing-Style 2 = 29)
    rule_all = [m for m in agent_metrics if m["role_group"] == "rule_based"]
    if rule_all:
        rows.append(
            {
                "cohort": "Combined Rule-Based (Coded + Filing-Style, Ex-Controls)",
                "count": len(rule_all),
                "zero_trade_count": sum(1 for m in rule_all if m["zero_trade_flag"]),
                "mean_return_pct": round(statistics.mean(m["net_return_pct"] for m in rule_all), 2),
                "median_return_pct": round(statistics.median(m["net_return_pct"] for m in rule_all), 2),
                "min_return_pct": round(min(m["net_return_pct"] for m in rule_all), 2),
                "max_return_pct": round(max(m["net_return_pct"] for m in rule_all), 2),
                "median_max_dd_pct": round(statistics.median(m["max_drawdown_pct"] for m in rule_all), 2),
                "median_closed_trades": round(statistics.median(m["closed_trades"] for m in rule_all), 1),
                "total_closed_trades": sum(m["closed_trades"] for m in rule_all),
                "mean_turnover_x": round(statistics.mean(m["gross_turnover_x"] for m in rule_all), 2),
                "total_friction_usd": round(sum(m["total_friction_usd"] for m in rule_all), 2),
                "total_rejections": sum(m["rejections_count"] for m in rule_all),
            }
        )
    return rows


def run_postmortem(
    repo_root: Path,
    state_dir: Path,
    allow_incomplete: bool = False,
    use_git_history: bool = True,
    bootstrap_draws: int = DEFAULT_BOOTSTRAP_DRAWS,
    seed: int = DEFAULT_SEED,
) -> Dict[str, Any]:
    comp_path = state_dir / "competition_state.json"
    if not comp_path.is_file():
        raise FileNotFoundError(f"Missing competition state: {comp_path}")

    comp = json.loads(comp_path.read_text(encoding="utf-8"))
    days_done = int(comp.get("trading_days_completed", 0))
    days_total = int(comp.get("total_trading_days", 30))

    if days_done < days_total and not allow_incomplete:
        raise RuntimeError(
            f"COMPETITION_IN_PROGRESS_GUARD: trading_days_completed={days_done} < "
            f"total_trading_days={days_total}. Pre-registered spec forbids premature "
            f"post-mortem execution before Day {days_total} completion."
        )

    agents_dir = state_dir / "agents"
    agent_files = sorted(agents_dir.glob("*.json"))
    if not agent_files:
        raise FileNotFoundError(f"No agent JSON files found in {agents_dir}")

    raw_agents = [json.loads(p.read_text(encoding="utf-8")) for p in agent_files]

    active_dates = list(comp.get("active_trading_dates") or [])
    if not active_dates:
        date_set = set()
        for a in raw_agents:
            for pt in a.get("equity_curve") or []:
                if pt.get("trading_date_et"):
                    date_set.add(str(pt["trading_date_et"]))
        active_dates = sorted(date_set)
    else:
        active_dates = sorted(set(str(d) for d in active_dates))

    agent_metrics = [analyze_agent(a, active_dates) for a in raw_agents]
    agent_metrics.sort(key=lambda x: (-x["net_return_pct"], x["agent_id"]))

    # Reconstruct LLM logs (rel path relative to repo_root when inside repo)
    live_llm_file = state_dir / "llm_cycle_logs.json"
    try:
        rel_llm_path = live_llm_file.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        rel_llm_path = "state/llm_cycle_logs.json"

    llm_recon = reconstruct_llm_logs_from_git(
        repo_root=repo_root,
        rel_log_path=rel_llm_path,
        live_log_file=live_llm_file,
        use_git_history=use_git_history,
    )
    llm_diag = analyze_llm_diagnostics(llm_recon["records"], agent_metrics, active_dates)
    cohorts = summarize_cohorts(agent_metrics)
    null_and_power = compute_zero_skill_null_and_power(
        agent_metrics, active_dates, n_draws=bootstrap_draws, seed=seed
    )

    # Operational summaries
    zero_trade_agents = [
        {"agent_id": a["agent_id"], "cohort": a["cohort"], "net_return_pct": a["net_return_pct"]}
        for a in agent_metrics
        if a["zero_trade_flag"]
    ]
    total_rejections_all = sum(a["rejections_count"] for a in agent_metrics)
    ctrl_random_rej = sum(a["rejections_count"] for a in agent_metrics if a["agent_id"] == "ctrl_random")
    ex_random_rej = [
        {
            "agent_id": a["agent_id"],
            "cohort": a["cohort"],
            "rejections_count": a["rejections_count"],
            "reasons": a["rejection_reasons"],
        }
        for a in agent_metrics
        if a["agent_id"] != "ctrl_random" and a["rejections_count"] > 0
    ]

    exit_totals: Counter[str] = Counter()
    for a in agent_metrics:
        if a["role_group"] != "control":
            for k, v in a["exit_reasons"].items():
                exit_totals[k] += v

    spec_path = repo_root / "hedge-fund" / "research" / "specs" / "arena_30d_postmortem_spec.md"
    script_path = Path(__file__).resolve()

    # Strip internal daily return arrays from serialized agent rows
    public_agents = [
        {k: v for k, v in a.items() if not k.startswith("_")}
        for a in agent_metrics
    ]

    return {
        "schema_version": "arena_30d_postmortem.v1",
        "spec_version": SPEC_VERSION,
        "premature_run_invalid": days_done < days_total,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seal_fingerprints": {
            "spec_sha256_lf": sha256_lf(spec_path),
            "script_sha256_lf": sha256_lf(script_path),
        },
        "competition": {
            "status": comp.get("status"),
            "trading_days_completed": days_done,
            "total_trading_days": days_total,
            "current_trading_date_et": comp.get("current_trading_date_et"),
            "started_at_utc": comp.get("started_at_utc"),
            "completed_at_utc": comp.get("completed_at_utc"),
            "cycles_run": comp.get("cycles_run"),
            "monitor_ticks_run": comp.get("monitor_ticks_run"),
            "strategy_integrity_verified": comp.get("strategy_integrity_verified"),
            "n_agents": len(public_agents),
            "active_dates_count": len(active_dates),
            "first_active_date_et": active_dates[0] if active_dates else None,
            "last_active_date_et": active_dates[-1] if active_dates else None,
        },
        "mandatory_disclaimers": {
            "non_proof_banner": "서술 통계 — 통계적 승패·알파 판정 아님 (30거래일 표본 한계)",
            "luck_vs_skill_warning": (
                "Arena 대시보드의 기존 luck_vs_skill(builder.py:1264, |t_stat_vs_random| >= 1.96)은 "
                "거래 0건 에이전트까지 '95% 유의'로 오분류하므로 본 보고서에서 인용을 금지합니다."
            ),
            "rule_compliance_untestable": (
                "리스크 관리자가 규칙을 중앙 강제하므로 ctrl_random 제외 거부 건수가 희소하여 "
                "'규칙 준수가 성과를 만들었는가'는 본 데이터로 검정 불가합니다."
            ),
        },
        "cohorts": cohorts,
        "zero_skill_null_and_power": null_and_power,
        "operational_audit": {
            "zero_trade_agents": zero_trade_agents,
            "total_friction_all_agents_usd": round(
                sum(a["total_friction_usd"] for a in public_agents), 2
            ),
            "total_friction_non_control_usd": round(
                sum(a["total_friction_usd"] for a in public_agents if a["role_group"] != "control"),
                2,
            ),
            "rejections_total_all": total_rejections_all,
            "rejections_ctrl_random": ctrl_random_rej,
            "rejections_ex_ctrl_random_total": total_rejections_all - ctrl_random_rej,
            "rejections_ex_ctrl_random_by_agent": ex_random_rej,
            "exit_reasons_non_control": dict(sorted(exit_totals.items())),
            "max_eod_curve_equity_diff_usd": round(
                max((a["final_eq_curve_diff_usd"] for a in public_agents), default=0.0), 4
            ),
        },
        "llm_log_reconstruction": {
            k: v for k, v in llm_recon.items() if k != "records"
        },
        "llm_diagnostics": llm_diag,
        "agents": public_agents,
    }


def render_markdown(report: Dict[str, Any]) -> str:
    comp = report["competition"]
    op = report["operational_audit"]
    npw = report["zero_skill_null_and_power"]
    llm_rec = report["llm_log_reconstruction"]
    llm = report["llm_diagnostics"]
    seals = report["seal_fingerprints"]

    lines: List[str] = []
    if report["premature_run_invalid"]:
        lines.append("> **[INVALID_PREMATURE_RUN]** Competition incomplete (`--allow-incomplete` override). Do NOT cite as Day-30 result.\n")

    lines.append("# AI Trading Arena 30-Day Operational Post-Mortem")
    lines.append("")
    lines.append(f"- **Banner:** **{report['mandatory_disclaimers']['non_proof_banner']}**")
    lines.append(f"- **Spec Version:** `{report['spec_version']}` | **Generated (UTC):** `{report['generated_at_utc']}`")
    lines.append(
        f"- **Competition Status:** `{comp['status']}` — "
        f"`{comp['trading_days_completed']} / {comp['total_trading_days']}` trading days "
        f"(`{comp['first_active_date_et']}` ~ `{comp['last_active_date_et']}`), "
        f"`{comp['n_agents']}` agents, `strategy_integrity_verified={comp['strategy_integrity_verified']}`"
    )
    lines.append(
        f"- **Seal Fingerprints (SHA-256 LF):** spec=`{(seals['spec_sha256_lf'] or 'N/A')[:16]}`, "
        f"script=`{(seals['script_sha256_lf'] or 'N/A')[:16]}`"
    )
    lines.append("- **Disclaimer:** 가상 페이퍼 트레이딩 운영 결산이며 투자 조언이나 실거래 알파 증명이 아닙니다.")
    lines.append("")
    lines.append("> **기존 대시보드 `luck_vs_skill` 경고:** " + report["mandatory_disclaimers"]["luck_vs_skill_warning"])
    lines.append("")

    # Section 1: Cohort Summary
    lines.append("## 1. 코호트별 운영 요약 (서술 통계 — 통계적 승패·알파 판정 아님)")
    lines.append("")
    lines.append("| 코호트 | 수 | 0거래 수 | 평균 수익% | 중앙 수익% | 최저~최고% | 중앙 MDD% | 중앙 청산수 | 평균 회전율(x) | 총 마찰비용(USD) | 거부수 |")
    lines.append("|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|")
    for c in report["cohorts"]:
        lines.append(
            f"| {c['cohort']} | {c['count']} | {c['zero_trade_count']} | "
            f"{c['mean_return_pct']:+.2f}% | {c['median_return_pct']:+.2f}% | "
            f"{c['min_return_pct']:+.2f}% ~ {c['max_return_pct']:+.2f}% | "
            f"{c['median_max_dd_pct']:.2f}% | {c['median_closed_trades']:.1f} | "
            f"{c['mean_turnover_x']:.2f}x | {c['total_friction_usd']:,.2f} | {c['total_rejections']} |"
        )
    lines.append("")

    # Section 2: Zero-Skill Null & Power
    lines.append("## 2. 실력 0 귀무 기준선 & 30거래일 검정력 (왜 승패 판정이 불가한가)")
    lines.append("")
    na = npw["null_a_equicorr_active"]
    nb = npw["null_b_paired_rademacher_bootstrap"]
    mde = npw["mde_80pct_power"]
    lines.append(f"- **비통제 전략 실제 1등:** `{npw['observed_max_strategy_id']}` (**{npw['observed_max_strategy_return_pct']:+.2f}%**) — 활동 전략 `{npw['n_active_trading_strategies']}` / 전체 비통제 `{npw['n_non_control_strategies']}`개")
    lines.append(f"- **관측 일간 변동성(활동 중앙/평균) · 평균 상관:** `{npw['median_daily_vol_active_pct']:.3f}%` / `{npw['mean_daily_vol_active_pct']:.3f}%` · `rho={npw['mean_pairwise_corr_active']:+.3f}`")
    lines.append(f"- **Null (A) 동일상관 정규 귀무 (`M={na['m']}`):** 기대 1등 `E[max]={na['e_max_pct']:+.2f}%` (MC `{na['mc_e_max_pct']:+.2f}%`), 상위 5% `P95={na['p95_max_pct']:+.2f}%`")
    lines.append(f"- **Null (B) 영중심 짝지은 날짜 Rademacher 부트스트랩 (`M={nb['m']}`, `{nb['draws']}`회, seed `{nb['seed']}`):** `E[max]={nb['e_max_pct']:+.2f}%`, `P95={nb['p95_max_pct']:+.2f}%`, 경험적 `p_max={nb['empirical_p_max']:.4f}`")
    lines.append(
        f"- **80% 검정력 최소검출효과(MDE, 양측 5%):** "
        f"단일 vs SPY 미보정 `{mde['single_agent_vs_spy_unadj_pct']}%p` / Bonferroni `{mde['single_agent_vs_spy_bonferroni_pct']}%p`, "
        f"LLM 평균 − 규칙 평균 MDE `{mde['llm_mean_vs_rule_mean_pct']}%p` (실측 차이 `{mde['observed_llm_minus_rule_pct']}%p`)"
    )
    lines.append("")

    # Section 3: LLM Git-History Reconstruction & Dual Diagnostics
    lines.append("## 3. LLM 로그 Git 이력 복원 & 강제 HOLD 이중 진단")
    lines.append("")
    lines.append(
        f"- **복원 커버리지:** Git 커밋 `{llm_rec['commits_scanned']}`개 스캔 (`{llm_rec['commits_parsed']}`개 파싱) + 라이브 파일 `{llm_rec['live_file_entries']}`건 → "
        f"고유 결정 **`{llm_rec['total_unique_entries']}`건** (`{llm_rec['first_date_et']}` ~ `{llm_rec['last_date_et']}`, `{llm_rec['distinct_dates']}`거래일)"
    )
    lines.append(
        f"- **강제 HOLD (`is_fallback=True`):** `{llm['total_forced_hold_fallbacks']} / {llm['total_llm_decisions']}`건 (`{llm['overall_fallback_rate_pct']:.2f}%`) — "
        f"분류 `{llm['fallback_reason_breakdown']}` | `429` 발생일 `{llm['distinct_dates_with_429']}`일, `503` 발생일 `{llm['distinct_dates_with_503']}`일"
    )
    lines.append(f"- **주의:** {llm['caveat']}")
    lines.append("")
    lines.append("| LLM 에이전트 | 전체 수익%(강제HOLD포함) | 정상일 진단수익%(제외) | 오류일 수익% | 정상/오류일 | 결정(오류/비율) | 매수/청산 |")
    lines.append("|---|---:|---:|---:|---|---:|---:|")
    for p in llm["per_agent"]:
        lines.append(
            f"| `{p['agent_id']}` | {p['all_days_return_pct']:+.2f}% | "
            f"{p['clean_days_return_pct_diagnostic']:+.2f}% | {p['fallback_days_return_pct_diagnostic']:+.2f}% | "
            f"{p['clean_days_count']}d / {p['fallback_days_count']}d | "
            f"{p['total_decisions']} ({p['fallback_decisions']} / {p['fallback_rate_pct']:.1f}%) | "
            f"{p['buy_fills_executed']} / {p['closed_trades']} |"
        )
    lines.append("")

    # Section 4: Operational Findings
    lines.append("## 4. 핵심 운영 사실 (거래 0건 · 리스크 거부 · 청산 사유)")
    lines.append("")
    zt_str = ", ".join(f"`{z['agent_id']}` ({z['cohort']})" for z in op["zero_trade_agents"]) or "없음"
    lines.append(f"- **거래 0건 에이전트 ({len(op['zero_trade_agents'])}개):** {zt_str}")
    lines.append(
        f"- **리스크 관리자 거부:** 전체 `{op['rejections_total_all']}`건 — "
        f"`ctrl_random` `{op['rejections_ctrl_random']}`건, **`ctrl_random` 제외 `{op['rejections_ex_ctrl_random_total']}`건**"
    )
    if op["rejections_ex_ctrl_random_by_agent"]:
        for r in op["rejections_ex_ctrl_random_by_agent"]:
            lines.append(f"  - `{r['agent_id']}` ({r['cohort']}): `{r['rejections_count']}`건 `{r['reasons']}`")
    lines.append(f"- **비통제 전략 청산 사유 분포:** `{op['exit_reasons_non_control']}`")
    lines.append(f"- **비통제 총 거래 마찰비용 (스프레드+슬리피지+수수료):** `{op['total_friction_non_control_usd']:,.2f} USD` (전체 36개 `{op['total_friction_all_agents_usd']:,.2f} USD`)")
    lines.append(f"- **데이터 무결성 점검:** EOD 커브 최종 자산 vs 보고 자산 최대 오차 `{op['max_eod_curve_equity_diff_usd']:.4f} USD`")
    lines.append("")

    # Section 5: Full 36-Agent Operational Table
    lines.append("## 5. 전체 36개 에이전트 운영 상세표 (서술 통계 — 승패 판정 아님)")
    lines.append("")
    lines.append("| # | Agent ID | 코호트 | 수익% | MDD% | 매수/청산/보유 | 회전율 | 마찰비용(USD) | Top1 종목(절대손익비중) | 거부 |")
    lines.append("|---:|---|---|---:|---:|---|---:|---:|---|---:|")
    for idx, a in enumerate(report["agents"], start=1):
        t1 = f"{a['top1_ticker']} ({a['top1_abs_pnl_share_pct']:.0f}%)" if a["top1_ticker"] else "—"
        lines.append(
            f"| {idx} | `{a['agent_id']}` | {a['cohort']} | "
            f"{a['net_return_pct']:+.2f}% | {a['max_drawdown_pct']:.2f}% | "
            f"{a['buy_fills']}/{a['closed_trades']}/{a['open_positions']} | "
            f"{a['gross_turnover_x']:.2f}x | {a['total_friction_usd']:,.2f} | {t1} | {a['rejections_count']} |"
        )
    lines.append("")
    return "\n".join(lines)


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Pre-registered AI Trading Arena 30-day operational post-mortem (read-only)."
    )
    default_repo = Path(__file__).resolve().parent.parent
    p.add_argument("--repo-root", type=Path, default=default_repo, help="Repository root path")
    p.add_argument("--state-dir", type=Path, default=None, help="Override state/ directory (default: <repo-root>/state)")
    p.add_argument("--out-md", type=Path, default=None, help="Output Markdown report path")
    p.add_argument("--out-json", type=Path, default=None, help="Output JSON report path")
    p.add_argument("--no-git-history", action="store_true", help="Skip git log reconstruction of llm_cycle_logs.json")
    p.add_argument("--bootstrap-draws", type=int, default=DEFAULT_BOOTSTRAP_DRAWS, help="Null bootstrap draws")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Deterministic RNG seed")
    p.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="Override Day-30 guard (stamps INVALID_PREMATURE_RUN; for tests only)",
    )
    return p.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    repo_root = args.repo_root.resolve()
    state_dir = (args.state_dir or (repo_root / "state")).resolve()

    try:
        report = run_postmortem(
            repo_root=repo_root,
            state_dir=state_dir,
            allow_incomplete=args.allow_incomplete,
            use_git_history=not args.no_git_history,
            bootstrap_draws=args.bootstrap_draws,
            seed=args.seed,
        )
    except RuntimeError as exc:
        if "COMPETITION_IN_PROGRESS_GUARD" in str(exc):
            print(str(exc), file=sys.stderr)
            return EXIT_INCOMPLETE_GUARD
        raise

    md_text = render_markdown(report)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md_text + "\n", encoding="utf-8")

    if not args.out_md and not args.out_json:
        print(md_text)
    else:
        print(
            f"POSTMORTEM_OK days={report['competition']['trading_days_completed']}/"
            f"{report['competition']['total_trading_days']} agents={report['competition']['n_agents']} "
            f"llm_unique={report['llm_log_reconstruction']['total_unique_entries']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
