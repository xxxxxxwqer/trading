"""Tests for Tasks 1-4: 15-ETF TSMOM config/ledger, KRW after-tax (O33/O40),
Turn-of-Month & FOMC event strategies (O38), and intraday Korean-account feasibility check."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quantlab.agent.pipeline import ResearchAgent, ResearchConfig
from quantlab.backtest.costs import CostModel
from quantlab.backtest.engine import run_backtest
from quantlab.backtest.tax import annual_krw_after_tax
from quantlab.data import SyntheticSource
from quantlab.data.events import (
    FOMC_DATE_SET,
    FOMC_SCHEDULED_DATES,
    is_us_trading_day,
    next_us_trading_day,
    trading_day_of_month,
    trading_days_left_in_month,
)
from quantlab.strategies import FOMCDrift, REGISTRY, TurnOfMonth

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- Task 1: 15-ETF TSMOM config & ledger
def test_15_etf_tsmom_config_and_seeded_trial_ledger():
    cfg_path = REPO_ROOT / "configs" / "yahoo_daily_tsmom_15.json"
    cfg = ResearchConfig.from_json(cfg_path)
    assert len(cfg.symbols) == 15
    assert cfg.symbols == [
        "SPY", "EFA", "EEM", "VNQ",
        "IEF", "TLT", "TIP", "LQD",
        "GLD", "SLV", "DBC", "USO",
        "UUP", "FXE", "FXY",
    ]
    assert cfg.start == "2007-03-01"
    assert cfg.strategies == ["tsmom"]
    assert cfg.primary_account == "kr_event"

    ledger_path = REPO_ROOT / "reports" / "yahoo_daily_tsmom" / "trials.jsonl"
    assert ledger_path.exists()
    lines = [json.loads(x) for x in ledger_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert len(lines) >= 1
    assert lines[0]["n_params"] == 1


# ---------------------------------------------------------------- Task 2: KRW after-tax (O33 & O40)
def test_krw_after_tax_no_loss_carryforward_matches_af3_example():
    """quant_context AF3: -10M KRW in year 1, +10M KRW in year 2 => tax in year 2 is (10M - 2.5M)*22% = 1.65M."""
    # Start 50M KRW: year 1 loses 20% (-10M -> 40M), year 2 gains 25% (+10M -> 50M) at constant FX
    idx = pd.DatetimeIndex(["2022-06-01", "2023-06-01"])
    daily = pd.Series([-0.20, 0.25], index=idx)
    res = annual_krw_after_tax(daily, fx_close=None, capital_krw=50_000_000.0, tax_account="us_direct")
    y1, y2 = res["annual"]
    assert y1["pre_tax_pnl_krw"] == pytest.approx(-10_000_000.0, abs=1.0)
    assert y1["tax_krw"] == 0.0
    assert y2["pre_tax_pnl_krw"] == pytest.approx(10_000_000.0, abs=1.0)
    assert y2["tax_krw"] == pytest.approx(1_650_000.0, abs=1.0)
    assert res["end_after_tax_krw"] == pytest.approx(48_350_000.0, abs=1.0)


def test_krw_after_tax_fx_gain_taxed_even_on_usd_loss_af3():
    """quant_context AF3: buy $100 @ 1200 KRW (120k), sell $95 @ 1400 KRW (133k) => +13k KRW taxable gain."""
    # Scale by 1000x (120M KRW capital -> 133M KRW pre-tax -> +13M gain -> tax = (13M - 2.5M)*22% = 2.31M)
    idx = pd.DatetimeIndex(["2024-01-02", "2024-12-30"])
    daily = pd.Series([0.0, -0.05], index=idx)
    fx = pd.Series([1200.0, 1400.0], index=idx)
    res = annual_krw_after_tax(daily, fx_close=fx, capital_krw=120_000_000.0, tax_account="us_direct")
    y = res["annual"][0]
    assert y["usd_return"] == pytest.approx(-0.05)
    assert y["pre_tax_pnl_krw"] == pytest.approx(13_000_000.0, abs=1.0)
    assert y["tax_krw"] == pytest.approx(2_310_000.0, abs=1.0)


def test_kr_listed_etf_15_4_pct_and_comprehensive_tax_flag():
    idx = pd.DatetimeIndex(["2024-01-02", "2024-12-30"])
    daily = pd.Series([0.0, 0.50], index=idx)  # +25M KRW on 50M capital -> exceeds 20M threshold
    res = annual_krw_after_tax(daily, fx_close=None, capital_krw=50_000_000.0, tax_account="kr_listed_etf")
    y = res["annual"][0]
    assert y["tax_krw"] == pytest.approx(25_000_000.0 * 0.154, abs=1.0)
    assert y["comprehensive_tax_flag"] is True
    assert res["comprehensive_tax_years"] == [2024]
    assert set(res["comparison"]) == {"us_direct", "kr_listed_etf"}


# ---------------------------------------------------------------- Task 3: Turn-of-Month & FOMC (O38)
def test_event_calendar_and_fomc_dates_integrity():
    # 2000-2026 = 27 years x 8 scheduled meetings = 216 dates
    assert len(FOMC_SCHEDULED_DATES) == 216
    assert len(FOMC_DATE_SET) == 216
    # Unscheduled emergency COVID cuts strictly excluded (zero look-ahead)
    assert date(2020, 3, 3) not in FOMC_DATE_SET
    assert date(2020, 3, 15) not in FOMC_DATE_SET
    assert date(2020, 3, 18) in FOMC_DATE_SET
    # All scheduled FOMC dates are valid US trading days
    assert all(is_us_trading_day(d) for d in FOMC_DATE_SET)
    # Month-end / month-start pure calendar checks (Jan 2024 ends Wed Jan 31)
    assert trading_days_left_in_month(date(2024, 1, 31)) == 0
    assert trading_days_left_in_month(date(2024, 1, 30)) == 1
    assert trading_day_of_month(date(2024, 2, 1)) == 1
    assert trading_day_of_month(date(2024, 2, 5)) == 3


def test_turn_of_month_and_fomc_are_strictly_causal_and_hold_exact_windows():
    src = SyntheticSource(seed=3, trend_strength=0.0, drift_annual=0.06)
    bars = {"SPY": src.fetch("SPY", "2023-01-02", "2024-12-31", "1day")}

    for name, cls in (("turn_of_month", TurnOfMonth), ("fomc_drift", FOMCDrift)):
        assert name in REGISTRY
        st = cls()
        assert st.flat_eod is False
        p = st.param_grid[0]
        full = st.weights(bars, p)
        # Truncate right near a month-end to guarantee zero peeking at index[t+1]
        for frac in (0.4, 0.55, 0.72):
            cut = full.index[int(len(full) * frac)]
            part = st.weights({"SPY": bars["SPY"].loc[:cut]}, p)
            pd.testing.assert_frame_equal(full.loc[:cut], part)
        # Passive twin must be always long (1.0 for single asset)
        bw = st.benchmark_weights(bars, p)
        assert (bw["SPY"] == 1.0).all()
        assert (full["SPY"] >= 0.0).all() and (full["SPY"] <= 1.0).all()

    # Verify Turn-of-Month holds ~4 sessions per month after engine's w.shift(1)
    tom = TurnOfMonth()
    w_tom = tom.weights(bars, tom.param_grid[0])
    held_tom = w_tom["SPY"].shift(1).fillna(0.0)
    # Check Feb 2024: should hold Feb 1, 2, 5 (+1, +2, +3) and Feb 29 (-1) = 4 sessions in Feb
    feb = held_tom.loc["2024-02-01":"2024-02-29"]
    assert int((feb > 0).sum()) == 4

    # Verify FOMCDrift holds on scheduled FOMC announcement days (after w.shift(1))
    fomc = FOMCDrift()
    w_fomc = fomc.weights(bars, fomc.param_grid[0])
    held_fomc = w_fomc["SPY"].shift(1).fillna(0.0)
    active_dates = {ts.date() for ts, v in held_fomc.items() if v > 0}
    expected_2024 = {d for d in FOMC_DATE_SET if d.year == 2024 and d in {ts.date() for ts in held_fomc.index}}
    assert expected_2024.issubset(active_dates)


def test_event_strategies_end_to_end_report_has_subperiods_and_krw_tax(tmp_path):
    cfg = ResearchConfig(
        source="synthetic",
        source_kwargs={"trend_strength": 0.0, "drift_annual": 0.06, "seed": 11},
        symbols=["EQ_US"],
        start="2005-01-03",
        end="2018-12-31",
        interval="1day",
        strategies=["turn_of_month", "fomc_drift"],
        train_days=504,
        test_days=126,
        primary_account="kr_event",
        tax_account="us_direct",
        capital_krw=50_000_000.0,
        out_dir=str(tmp_path),
    )
    res = ResearchAgent(cfg).run()
    assert len(res["rows"]) == 2
    for r in res["rows"]:
        assert np.isfinite(r["benchmark"]["alpha_t"])
        assert "rows" in r["subperiods"] and len(r["subperiods"]["rows"]) == 2
        assert "annual" in r["tax_krw"] and len(r["tax_krw"]["annual"]) >= 8
    md = Path(res["paths"]["markdown"]).read_text(encoding="utf-8")
    assert "Pre vs Post-publication split" in md
    assert "KRW after-tax annual P&L" in md


# ---------------------------------------------------------------- Task 4: Intraday kr_event G2 failure example
def test_intraday_strategies_fail_korean_account_feasibility_g2(tmp_path):
    """High-turnover intraday strategies cannot clear 7bp+1bp Korean broker costs (G2 -> NOT_FEASIBLE)."""
    cfg = ResearchConfig(
        source="synthetic",
        source_kwargs={"momentum_beta": 0.20, "seed": 7},
        symbols=["SPY"],
        start="2023-01-02",
        end="2023-12-29",
        interval="1min",
        strategies=["intraday_momentum", "noise_area"],
        train_days=80,
        test_days=30,
        primary_account="kr_event",
        out_dir=str(tmp_path),
    )
    res = ResearchAgent(cfg).run()
    by_label = {r["label"]: r for r in res["rows"]}
    for r in res["rows"]:
        assert r["account"]["primary_account"] == "kr_event"
        assert r["account"]["verdict"] == "NOT_FEASIBLE"
    im = by_label["intraday_momentum[SPY]"]
    assert im["account"]["sharpe_by_account"]["kr_event"] < im["account"]["sharpe_by_account"]["us"]


# ---------------------------------------------------------------- Monthly Korean Reporter (deterministic)
def test_monthly_reporter_generates_deterministic_korean_report(tmp_path):
    from quantlab.agent.monthly_reporter import generate_monthly_report

    cfg = ResearchConfig(
        source="synthetic",
        source_kwargs={"trend_strength": 0.08, "seed": 5},
        symbols=["EQ_US", "BOND_7Y", "GOLD", "COMMOD"],
        start="2015-01-02",
        end="2020-12-31",
        interval="1day",
        capital_krw=50_000_000.0,
        tax_account="us_direct",
    )
    paths = generate_monthly_report(cfg, out_dir=tmp_path)
    assert paths["latest"].exists() and paths["dated"].exists()
    md = paths["latest"].read_text(encoding="utf-8")
    assert "Quant-Lab 월간 자동 리서치" in md
    assert "5% 무거래 구간" in md
    assert "미국 직접투자 (250만 공제·22%)" in md
    assert "국내 상장 해외ETF (15.4%·공제없음)" in md
