#!/usr/bin/env python3
"""
Read-only 21-Trading-Day Block-Bootstrap Risk & Capital-Sizing Reference
for Locked Production Sleeves (Core v1.2 + Track #2 v1.1 6 Sleeves) vs
Monthly 60/40 (SPY/IEF) and SPY Buy & Hold.

Hard guarantees:
  - 100% READ-ONLY on all locked files, live state/, and trials.jsonl.
  - Invokes the exact locked production engines (`step_live_fund` &
    `step_leveraged_fund`) in memory on the offline Yahoo total-return cache
    (2010-06-01 .. 2026-12-04, 4,155 trading days) with zero engine edits.
  - Pure Python stdlib only.
  - Strictly quantitative risk disclosure — NOT personalized investment advice.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
HEDGE_FUND_ROOT = SCRIPT_DIR.parent
REPO_ROOT = HEDGE_FUND_ROOT.parent
SRC_DIR = HEDGE_FUND_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from hedge_fund import engine, leveraged_engine  # noqa: E402

DEFAULT_CACHE_DIR = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)
START_DATE = "2010-06-01"
PRE_START_DATE = "2010-05-28"
DEFAULT_SEED = 20261228
DEFAULT_BLOCK_LEN = 21
DEFAULT_DRAWS = 2000
HORIZON_5Y_DAYS = 1260  # 5 years x 252 trading days
TRADING_DAYS_PER_MONTH = 21.0


def load_offline_bars(cache_dir: Path, symbols: Sequence[str]) -> Dict[str, Dict[str, Dict[str, Any]]]:
    bars: Dict[str, Dict[str, Dict[str, Any]]] = {}
    missing: List[str] = []
    for sym in sorted(set(symbols)):
        p = cache_dir / f"{sym}.json"
        if not p.is_file():
            missing.append(sym)
            continue
        rows = json.loads(p.read_text(encoding="utf-8"))
        bars[sym] = {str(r["d"]): r for r in rows}
    if missing:
        raise FileNotFoundError(f"Missing symbols in cache {cache_dir}: {missing}")
    return bars


def extract_daily_returns_from_history(
    equity_history: Sequence[Dict[str, Any]],
    inception_capital: float = 100000.0,
) -> Tuple[List[str], List[float], List[float]]:
    dates: List[str] = []
    equities: List[float] = []
    rets: List[float] = []
    prev_eq = float(inception_capital)
    for row in equity_history:
        d = str(row["date"])
        eq = float(row["equity_usd"])
        r = (eq / prev_eq - 1.0) if prev_eq > 0.0 else 0.0
        dates.append(d)
        equities.append(eq)
        rets.append(r)
        prev_eq = eq
    return dates, equities, rets


def compute_drawdown_and_underwater(rets: Sequence[float]) -> Tuple[float, int]:
    """Return (max_drawdown_pct <= 0.0, max_underwater_trading_days)."""
    eq = 1.0
    peak = 1.0
    max_dd = 0.0
    uw = 0
    max_uw = 0
    for r in rets:
        eq *= max(1e-9, 1.0 + r)
        if eq >= peak:
            peak = eq
            uw = 0
        else:
            dd = (eq / peak - 1.0) * 100.0
            if dd < max_dd:
                max_dd = dd
            uw += 1
            if uw > max_uw:
                max_uw = uw
    return max_dd, max_uw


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


def moving_block_bootstrap_risk(
    daily_rets: Sequence[float],
    horizon_days: int,
    block_len: int = DEFAULT_BLOCK_LEN,
    n_draws: int = DEFAULT_DRAWS,
    seed: int = DEFAULT_SEED,
) -> Dict[str, float]:
    """
    Moving Block Bootstrap (block_len=21 trading days) preserving volatility
    clustering and short-term serial dependence.
    Returns P50 / P95 / P99 worst drawdown (%) and P50 / P95 longest underwater
    duration (months = trading_days / 21).
    """
    n = len(daily_rets)
    if n < block_len or horizon_days <= 0:
        raise ValueError(f"Insufficient series length {n} for block_len={block_len}")
    max_start = n - block_len
    n_blocks = (horizon_days + block_len - 1) // block_len

    # Pre-slice overlapping blocks for fast pure-Python sampling
    blocks = [daily_rets[i : i + block_len] for i in range(max_start + 1)]
    rng = random.Random(seed)

    mdds: List[float] = []
    max_uws: List[int] = []
    for _ in range(n_draws):
        eq = 1.0
        peak = 1.0
        max_dd = 0.0
        uw = 0
        max_uw = 0
        rem = horizon_days
        for _b in range(n_blocks):
            blk = blocks[rng.randrange(max_start + 1)]
            take = blk if rem >= block_len else blk[:rem]
            for r in take:
                eq *= max(1e-9, 1.0 + r)
                if eq >= peak:
                    peak = eq
                    uw = 0
                else:
                    dd = (eq / peak - 1.0) * 100.0
                    if dd < max_dd:
                        max_dd = dd
                    uw += 1
                    if uw > max_uw:
                        max_uw = uw
            rem -= len(take)
            if rem <= 0:
                break
        mdds.append(max_dd)
        max_uws.append(max_uw)

    # Note: mdds are negative numbers (e.g. -25.0 is worse than -10.0).
    # Worst 5% tail = 5th percentile of negative mdds (q=0.05).
    # Worst 1% tail = 1st percentile of negative mdds (q=0.01).
    mdds.sort()
    max_uws.sort()
    return {
        "p50_mdd_pct": round(percentile_sorted(mdds, 0.50), 2),
        "p95_worst_mdd_pct": round(percentile_sorted(mdds, 0.05), 2),
        "p99_worst_mdd_pct": round(percentile_sorted(mdds, 0.01), 2),
        "p50_underwater_months": round(percentile_sorted(max_uws, 0.50) / TRADING_DAYS_PER_MONTH, 1),
        "p95_underwater_months": round(percentile_sorted(max_uws, 0.95) / TRADING_DAYS_PER_MONTH, 1),
    }


def compute_rolling_and_calendar_stats(
    dates: Sequence[str],
    equities: Sequence[float],
    daily_rets: Sequence[float],
) -> Dict[str, Any]:
    hist_mdd, hist_uw_days = compute_drawdown_and_underwater(daily_rets)

    # Exact annualized metrics over calendar span
    d0 = datetime.strptime(dates[0], "%Y-%m-%d").date()
    d1 = datetime.strptime(dates[-1], "%Y-%m-%d").date()
    years = max(1e-6, (d1 - d0).days / 365.25)
    total_mult = equities[-1] / 100000.0
    cagr_pct = (total_mult ** (1.0 / years) - 1.0) * 100.0

    mean_d = statistics.mean(daily_rets)
    std_d = statistics.stdev(daily_rets) if len(daily_rets) >= 2 else 0.0
    ann_vol_pct = std_d * math.sqrt(252.0) * 100.0
    sharpe = (mean_d / std_d * math.sqrt(252.0)) if std_d > 1e-12 else 0.0

    # Rolling 252-trading-day returns
    roll_12m: List[float] = []
    for i in range(252, len(equities)):
        roll_12m.append((equities[i] / equities[i - 252] - 1.0) * 100.0)
    roll_12m_sorted = sorted(roll_12m)

    # Full calendar year returns (2011..2025)
    by_year: Dict[str, List[float]] = defaultdict(list)
    for d, r in zip(dates, daily_rets):
        by_year[d[:4]].append(r)
    full_year_rets: Dict[str, float] = {}
    for yr, yr_rets in sorted(by_year.items()):
        if len(yr_rets) >= 200:
            prod = 1.0
            for r in yr_rets:
                prod *= 1.0 + r
            full_year_rets[yr] = round((prod - 1.0) * 100.0, 2)
    worst_yr, worst_yr_ret = min(full_year_rets.items(), key=lambda kv: kv[1]) if full_year_rets else ("N/A", 0.0)

    return {
        "years": round(years, 2),
        "end_equity_usd": round(equities[-1], 2),
        "cagr_pct": round(cagr_pct, 2),
        "ann_vol_pct": round(ann_vol_pct, 2),
        "sharpe": round(sharpe, 2),
        "hist_mdd_pct": round(hist_mdd, 2),
        "hist_underwater_months": round(hist_uw_days / TRADING_DAYS_PER_MONTH, 1),
        "worst_rolling_12m_pct": round(roll_12m_sorted[0], 2) if roll_12m_sorted else 0.0,
        "p05_rolling_12m_pct": round(percentile_sorted(roll_12m_sorted, 0.05), 2) if roll_12m_sorted else 0.0,
        "worst_full_cal_year": worst_yr,
        "worst_full_cal_year_pct": worst_yr_ret,
    }


def simulate_monthly_60_40(
    bars: Dict[str, Dict[str, Dict[str, Any]]],
    dates: Sequence[str],
    cost_bps_per_side: float,
    inception_capital: float = 100000.0,
) -> Tuple[List[float], List[float]]:
    """Causal Open[t] monthly-rebalanced 60% SPY / 40% IEF total-return benchmark."""
    eq = float(inception_capital)
    w_spy = 0.0
    w_ief = 0.0
    cost_rate = cost_bps_per_side / 10000.0
    prev_month = None
    equities: List[float] = []
    rets: List[float] = []

    for i, d in enumerate(dates):
        prev_eq = eq
        spy_b = bars["SPY"][d]
        ief_b = bars["IEF"][d]
        if i > 0:
            d_prev = dates[i - 1]
            r_o_spy = float(spy_b["o"]) / float(bars["SPY"][d_prev]["c"]) - 1.0
            r_o_ief = float(ief_b["o"]) / float(bars["IEF"][d_prev]["c"]) - 1.0
            port_o = w_spy * r_o_spy + w_ief * r_o_ief
            eq *= 1.0 + port_o
            if (1.0 + port_o) > 1e-9:
                w_spy = w_spy * (1.0 + r_o_spy) / (1.0 + port_o)
                w_ief = w_ief * (1.0 + r_o_ief) / (1.0 + port_o)

        ym = d[:7]
        if ym != prev_month:
            to = abs(0.60 - w_spy) + abs(0.40 - w_ief)
            eq *= 1.0 - to * cost_rate
            w_spy, w_ief = 0.60, 0.40
            prev_month = ym

        r_c_spy = float(spy_b["c"]) / float(spy_b["o"]) - 1.0
        r_c_ief = float(ief_b["c"]) / float(ief_b["o"]) - 1.0
        port_c = w_spy * r_c_spy + w_ief * r_c_ief
        eq *= 1.0 + port_c
        if (1.0 + port_c) > 1e-9:
            w_spy = w_spy * (1.0 + r_c_spy) / (1.0 + port_c)
            w_ief = w_ief * (1.0 + r_c_ief) / (1.0 + port_c)

        equities.append(eq)
        rets.append(eq / prev_eq - 1.0)
    return equities, rets


def simulate_spy_buy_hold(
    bars: Dict[str, Dict[str, Dict[str, Any]]],
    dates: Sequence[str],
    cost_bps_per_side: float,
    inception_capital: float = 100000.0,
) -> Tuple[List[float], List[float]]:
    cost_rate = cost_bps_per_side / 10000.0
    o0 = float(bars["SPY"][dates[0]]["o"])
    shares = (inception_capital * (1.0 - cost_rate)) / o0
    equities: List[float] = []
    rets: List[float] = []
    prev_eq = inception_capital
    for d in dates:
        eq = shares * float(bars["SPY"][d]["c"])
        equities.append(eq)
        rets.append(eq / prev_eq - 1.0)
        prev_eq = eq
    return equities, rets


def run_locked_suite_analysis(
    cache_dir: Path = DEFAULT_CACHE_DIR,
    block_len: int = DEFAULT_BLOCK_LEN,
    n_draws: int = DEFAULT_DRAWS,
    seed: int = DEFAULT_SEED,
) -> Dict[str, Any]:
    cfg_8 = engine.load_config()
    lcfg_8 = leveraged_engine.load_leveraged_config()

    cfg_26 = copy.deepcopy(cfg_8)
    cfg_26["cost_bps_per_side"] = 26.0
    lcfg_26 = copy.deepcopy(lcfg_8)
    lcfg_26["cost_bps_per_side"] = 26.0

    syms = sorted(
        set(engine.required_symbols(cfg_8))
        | set(leveraged_engine.required_leveraged_symbols(lcfg_8))
        | {"IEF"}
    )
    bars = load_offline_bars(cache_dir, syms)

    def run_core_step(cfg: Dict[str, Any]) -> Dict[str, Any]:
        st = engine.init_empty_state(cfg)
        st["last_processed_date"] = PRE_START_DATE
        st, _ = engine.step_live_fund(bars, cfg, st, allow_catchup=True)
        return st

    def run_lev_step(lcfg: Dict[str, Any]) -> Dict[str, Any]:
        st = leveraged_engine.init_empty_leveraged_state(lcfg)
        st["last_processed_date"] = PRE_START_DATE
        st, _ = leveraged_engine.step_leveraged_fund(bars, lcfg, st, allow_catchup=True)
        return st

    core_8 = run_core_step(cfg_8)
    core_26 = run_core_step(cfg_26)
    lev_8 = run_lev_step(lcfg_8)
    lev_26 = run_lev_step(lcfg_26)

    # Parity verification against run_historical_backtest & run_leveraged_suite_backtest
    ref_core = engine.run_historical_backtest(bars, cfg_8, start_date=START_DATE)
    ref_lev = leveraged_engine.run_leveraged_suite_backtest(bars, lcfg_8, start_date=START_DATE)
    max_parity_diff_usd = abs(core_8["equity_usd"] - ref_core["end_equity_usd"])
    for sid, ref_row in ref_lev.items():
        diff = abs(lev_8["sleeves"][sid]["equity_usd"] - ref_row["end_equity_usd"])
        if diff > max_parity_diff_usd:
            max_parity_diff_usd = diff

    dates, core8_eqs, core8_rets = extract_daily_returns_from_history(core_8["equity_history"])
    _, core26_eqs, core26_rets = extract_daily_returns_from_history(core_26["equity_history"])

    m6040_8_eqs, m6040_8_rets = simulate_monthly_60_40(bars, dates, 8.0)
    m6040_26_eqs, m6040_26_rets = simulate_monthly_60_40(bars, dates, 26.0)
    spy_8_eqs, spy_8_rets = simulate_spy_buy_hold(bars, dates, 8.0)
    spy_26_eqs, spy_26_rets = simulate_spy_buy_hold(bars, dates, 26.0)

    # Collect ordered entries
    entries: List[Tuple[str, str, str, List[float], List[float], List[float], List[float], Dict[str, Any]]] = [
        (
            "core_v1_2",
            "Core v1.2 (1.0x 기본형)",
            "locked_core",
            core8_eqs,
            core8_rets,
            core26_eqs,
            core26_rets,
            {
                "worst_intraday_eq_ratio": None,
                "forced_liquidations": 0,
                "kiro_trial19_8bp_at_cagr_pct": 7.28,
            },
        )
    ]

    # Known Kiro Trial #19 audited 8bp KR moving-avg after-tax CAGR (reference only)
    kiro_at8_map = {
        "cash_etf_conservative_1_5x": 7.70,
        "ibkr_margin_conservative_1_5x": 7.29,
        "cash_etf_balanced_2_0x": 8.05,
        "ibkr_margin_balanced_2_0x": 8.97,
        "cash_etf_aggressive_3_0x": 11.22,
        "ibkr_margin_aggressive_3_0x": 10.26,
    }

    for sl_cfg in lcfg_8["sleeves"]:
        sid = sl_cfg["id"]
        s8 = lev_8["sleeves"][sid]
        s26 = lev_26["sleeves"][sid]
        d8, eq8, r8 = extract_daily_returns_from_history(s8["equity_history"])
        _, eq26, r26 = extract_daily_returns_from_history(s26["equity_history"])
        if d8 != dates:
            raise RuntimeError(f"Date alignment mismatch on sleeve {sid}")
        entries.append(
            (
                sid,
                str(sl_cfg["label"]),
                str(sl_cfg["track"]),
                eq8,
                r8,
                eq26,
                r26,
                {
                    "worst_intraday_eq_ratio": s8.get("worst_intraday_eq_ratio")
                    if sl_cfg["track"] == "ibkr_margin"
                    else None,
                    "forced_liquidations": int(s8.get("forced_liquidations") or 0),
                    "kiro_trial19_8bp_at_cagr_pct": kiro_at8_map.get(sid),
                },
            )
        )

    entries.extend(
        [
            (
                "bench_monthly_60_40",
                "월간 60/40 (SPY/IEF 벤치마크)",
                "benchmark",
                m6040_8_eqs,
                m6040_8_rets,
                m6040_26_eqs,
                m6040_26_rets,
                {"worst_intraday_eq_ratio": None, "forced_liquidations": 0, "kiro_trial19_8bp_at_cagr_pct": 8.96},
            ),
            (
                "bench_spy_hold",
                "SPY 100% 보유 (벤치마크)",
                "benchmark",
                spy_8_eqs,
                spy_8_rets,
                spy_26_eqs,
                spy_26_rets,
                {"worst_intraday_eq_ratio": None, "forced_liquidations": 0, "kiro_trial19_8bp_at_cagr_pct": None},
            ),
        ]
    )

    results: List[Dict[str, Any]] = []
    for idx, (sid, label, kind, eq8, r8, eq26, r26, meta) in enumerate(entries):
        s8_stats = compute_rolling_and_calendar_stats(dates, eq8, r8)
        s26_stats = compute_rolling_and_calendar_stats(dates, eq26, r26)
        b5_8 = moving_block_bootstrap_risk(r8, HORIZON_5Y_DAYS, block_len, n_draws, seed + idx * 10 + 1)
        b16_8 = moving_block_bootstrap_risk(r8, len(r8), block_len, n_draws, seed + idx * 10 + 2)
        b5_26 = moving_block_bootstrap_risk(r26, HORIZON_5Y_DAYS, block_len, n_draws, seed + idx * 10 + 3)

        # Mathematical drawdown-limit scaling: max allocation (%) keeping 5y P95 MDD within budget
        p95_5y_abs = abs(b5_8["p95_worst_mdd_pct"])
        sizing_8bp = {
            "dd_limit_10pct_max_alloc_pct": round(min(100.0, 10.0 / p95_5y_abs * 100.0), 1) if p95_5y_abs > 0 else 100.0,
            "dd_limit_15pct_max_alloc_pct": round(min(100.0, 15.0 / p95_5y_abs * 100.0), 1) if p95_5y_abs > 0 else 100.0,
            "dd_limit_20pct_max_alloc_pct": round(min(100.0, 20.0 / p95_5y_abs * 100.0), 1) if p95_5y_abs > 0 else 100.0,
            "p95_to_hist_mdd_ratio_16_5y": round(abs(b16_8["p95_worst_mdd_pct"]) / max(0.01, abs(s8_stats["hist_mdd_pct"])), 2),
        }

        results.append(
            {
                "id": sid,
                "label": label,
                "kind": kind,
                "stats_8bp": s8_stats,
                "stats_26bp": s26_stats,
                "bootstrap_5y_8bp": b5_8,
                "bootstrap_16_5y_8bp": b16_8,
                "bootstrap_5y_26bp": b5_26,
                "math_sizing_from_5y_p95_8bp": sizing_8bp,
                "meta": meta,
            }
        )

    return {
        "schema_version": "locked_suite_risk_sizing.v1",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window": {"start_date": dates[0], "end_date": dates[-1], "trading_days": len(dates)},
        "bootstrap_config": {
            "method": "moving_block_bootstrap",
            "block_len_days": block_len,
            "n_draws": n_draws,
            "seed": seed,
            "horizon_5y_days": HORIZON_5Y_DAYS,
            "horizon_full_days": len(dates),
        },
        "engine_parity_max_diff_usd": round(max_parity_diff_usd, 4),
        "sleeves": results,
    }


def render_markdown(report: Dict[str, Any]) -> str:
    w = report["window"]
    bc = report["bootstrap_config"]
    lines: List[str] = [
        "# 잠긴 7개 전략 실전 리스크 · 자금 사이징 기준표 (21일 블록 부트스트랩)",
        "",
        f"- **생성 시각 (UTC):** `{report['generated_at_utc']}`",
        f"- **분석 구간:** `{w['start_date']} ~ {w['end_date']}` (`{w['trading_days']}` 거래일, 실제 ETF 총수익 캐시 100%, 합성 프록시 0건)",
        f"- **부트스트랩 설정:** 21거래일 Moving Block Bootstrap (`{bc['n_draws']}`회, seed `{bc['seed']}`) — 변동성 군집·단기 자기상관 보존",
        f"- **잠금 엔진 정합성:** Core v1.2(`fund-lock-v1.2`) · Track #2 v1.1(`fund-lev-lock-v1.1`) 원본 엔진 직접 실행 (최대 단말 오차 `{report['engine_parity_max_diff_usd']:.2f} USD`)",
        "- **면책:** 본 문서는 이미 잠긴 가상 페이퍼 전략들의 리스크·비용·낙폭 분포를 정리한 정량 참고표이며, **신규 전략 튜닝이나 개인 맞춤 투자 조언이 아닙니다.**",
        "",
        "## 1. 수익률 · 수수료(`8bp` vs `26bp`) · 역사적 MDD vs 21일 블록 부트스트랩 95% 최악 MDD",
        "",
        "| 전략 / 벤치마크 | 8bp CAGR / SR | 26bp CAGR / SR | Kiro 세후 8bp* | 역사 MDD | **5년 P95 MDD** | **16.5년 P95 MDD** (역사 대비) | **5년 P95 원금회복** | 최악 12개월 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in report["sleeves"]:
        s8 = s["stats_8bp"]
        s26 = s["stats_26bp"]
        b5 = s["bootstrap_5y_8bp"]
        b16 = s["bootstrap_16_5y_8bp"]
        sz = s["math_sizing_from_5y_p95_8bp"]
        kiro = f"{s['meta']['kiro_trial19_8bp_at_cagr_pct']:.2f}%" if s["meta"]["kiro_trial19_8bp_at_cagr_pct"] is not None else "—"
        lines.append(
            f"| {s['label']} | {s8['cagr_pct']:.2f}% / {s8['sharpe']:.2f} | "
            f"{s26['cagr_pct']:.2f}% / {s26['sharpe']:.2f} | {kiro} | "
            f"{s8['hist_mdd_pct']:.2f}% | **{b5['p95_worst_mdd_pct']:.2f}%** | "
            f"**{b16['p95_worst_mdd_pct']:.2f}%** ({sz['p95_to_hist_mdd_ratio_16_5y']:.2f}x) | "
            f"**{b5['p95_underwater_months']:.1f}개월** | {s8['worst_rolling_12m_pct']:+.2f}% |"
        )
    lines.extend(
        [
            "",
            "*`Kiro 세후 8bp`: `trials.jsonl` Trial #19 블라인드 클린룸(한국 이동평균 양도세 22% · 연 250만원 공제, 고정 환율 1,300원 가정) 참조치. `Core v1.2`는 Trial #19에서 `2010–2026` 기준 `7.28%`였으나 Kiro 클린룸 Core 버전과 프로덕션 Core v1.2(`7.36%` 세전) 간 미세 구조 차이가 존재합니다.",
            "",
            "## 2. 수학적 낙폭 예산별 최대 배분 참고표 (8bp 기준 · 5년 P95 MDD 역산)",
            "",
            "계산식: `최대 비중 = min(100%, 허용 MDD 한도 / |5년 P95 MDD|)` (나머지는 무위험 현금/단기채 가정, 단순 선형 비율 참고치).",
            "",
            "| 전략 / 벤치마크 | 5년 P50 / P95 / P99 MDD | 26bp 5년 P95 MDD | 허용 `-10%` 시 | 허용 `-15%` 시 | 허용 `-20%` 시 | IBKR 최저유지비율 (16.5y) |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for s in report["sleeves"]:
        b5 = s["bootstrap_5y_8bp"]
        b5_26 = s["bootstrap_5y_26bp"]
        sz = s["math_sizing_from_5y_p95_8bp"]
        eq_r = (
            f"{s['meta']['worst_intraday_eq_ratio'] * 100:.1f}%"
            if s["meta"]["worst_intraday_eq_ratio"] is not None
            else "—"
        )
        lines.append(
            f"| {s['label']} | {b5['p50_mdd_pct']:.1f}% / {b5['p95_worst_mdd_pct']:.1f}% / {b5['p99_worst_mdd_pct']:.1f}% | "
            f"{b5_26['p95_worst_mdd_pct']:.1f}% | {sz['dd_limit_10pct_max_alloc_pct']:.0f}% | "
            f"{sz['dd_limit_15pct_max_alloc_pct']:.0f}% | {sz['dd_limit_20pct_max_alloc_pct']:.0f}% | {eq_r} |"
        )
    lines.extend(
        [
            "",
            "## 3. 반드시 함께 봐야 할 구조적 한계 (과신 방지)",
            "",
            "1. **경로 의존 스로틀 근사 한계:** 본 부트스트랩은 이미 실현된 일수익률 21일 블록을 재조합하므로, 새로운 하락 경로에서 엔진 내부의 `dd_scale` 스로틀이 더 일찍(또는 더 늦게) 작동하는 효과는 완전히 재시뮬레이션하지 않습니다.",
            "2. **역사에 없던 단기 갭 꼬리위험:** 2010–2026 캐시에는 전 자산 동시 `-20%` 야간 갭이 없었습니다. Claude 감사 실측대로 IBKR 공격형 `1.95x`는 하루 `-20%` 시가 갭에서 약 `-39%` 손실이 발생하며, 현금 `3.0x` ETF는 지수 `-15%` 갭 시 `-45%` 손실이 장 개시 전 발생합니다.",
            "3. **빅테크 편향 및 26bp 계좌 현실:** `QQQ/XLK`를 빼면(Non-Tech) 8bp에서 Track #2 6슬리브 모두 월간 60/40(`SR 0.98`)보다 샤프가 낮고(`0.64~0.89`), Non-Tech + `26bp`에서는 CAGR `2.95%~6.92%`로 급락합니다(`trials.jsonl` Trial #17 공시).",
            "4. **단일 시세 출처:** 모든 백테스트 캐시는 Yahoo Finance 총수익 단일 출처 기반입니다.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Generate read-only 21d block-bootstrap risk-sizing reference.")
    p.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    p.add_argument("--block-len", type=int, default=DEFAULT_BLOCK_LEN)
    p.add_argument("--draws", type=int, default=DEFAULT_DRAWS)
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--out-md", type=Path, default=None)
    p.add_argument("--out-json", type=Path, default=None)
    return p.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    report = run_locked_suite_analysis(
        cache_dir=args.cache_dir,
        block_len=args.block_len,
        n_draws=args.draws,
        seed=args.seed,
    )
    md = render_markdown(report)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md, encoding="utf-8")
    print(
        f"RISK_SIZING_OK sleeves={len(report['sleeves'])} days={report['window']['trading_days']} "
        f"parity_diff_usd={report['engine_parity_max_diff_usd']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
