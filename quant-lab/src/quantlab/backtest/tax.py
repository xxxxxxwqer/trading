"""Korean resident KRW after-tax annual P&L reporting (quant_context AF3, AI4, G2, O33, O40).

Strictly for REPORTING only — never used in pass/fail verdicts (G2).
Models two Korean retail account structures side-by-side:
  1. `us_direct`     : Direct US-listed stock/ETF account — KRW annual net gain minus 2,500,000 KRW
                       deduction, taxed at 22% (incl. local income tax), NO loss carryforward.
  2. `kr_listed_etf` : Korea-listed foreign equity ETF in a general taxable account — 15.4% dividend
                       income tax on positive annual KRW gains, NO deduction, NO loss carryforward;
                       flags years > 20,000,000 KRW for comprehensive income tax / NHIS risk (AI4).

Note: FX conversion uses the session's USD/KRW rate (post-hoc accounting only; never enters weights()).
General tax rules only — consult a tax professional before filing.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

TAX_ACCOUNTS = ("us_direct", "kr_listed_etf")
US_DIRECT_DEDUCTION_KRW = 2_500_000.0
US_DIRECT_TAX_RATE = 0.22
KR_ETF_TAX_RATE = 0.154
KR_COMPREHENSIVE_THRESHOLD_KRW = 20_000_000.0


def align_fx_series(daily_index: pd.DatetimeIndex, fx_close: pd.Series | None,
                    fx_fallback: float = 1350.0) -> tuple[pd.Series, str]:
    """Align a USD/KRW daily close series onto `daily_index` without peeking ahead (ffill; leading bfill)."""
    idx = pd.DatetimeIndex(pd.to_datetime(daily_index)).tz_localize(None)
    if fx_close is None or len(fx_close) == 0:
        return pd.Series(float(fx_fallback), index=idx, dtype=float), f"constant {fx_fallback:g} KRW/USD (fallback)"
    if isinstance(fx_close, pd.DataFrame):
        fx_close = fx_close.iloc[:, 0]
    fx = pd.Series(fx_close).astype(float).dropna()
    fx = fx[fx > 0]
    if len(fx) == 0:
        return pd.Series(float(fx_fallback), index=idx, dtype=float), f"constant {fx_fallback:g} KRW/USD (fallback)"
    fx_idx = pd.DatetimeIndex(pd.to_datetime(fx.index))
    if fx_idx.tz is not None:
        fx_idx = fx_idx.tz_localize(None)
    fx.index = fx_idx.normalize()
    fx = fx[~fx.index.duplicated(keep="last")].sort_index()
    aligned = fx.reindex(idx.normalize(), method="ffill").bfill()
    aligned.index = idx
    return aligned.astype(float), "KRW=X (USD/KRW)"


def _simulate_account_years(
    daily_net: pd.Series,
    fx: pd.Series,
    capital_krw: float,
    tax_account: str,
) -> dict:
    if tax_account not in TAX_ACCOUNTS:
        raise ValueError(f"unknown tax_account {tax_account!r}; choose from {TAX_ACCOUNTS}")

    d = pd.Series(daily_net).dropna().astype(float)
    if len(d) == 0:
        return {
            "tax_account": tax_account,
            "capital_krw": float(capital_krw),
            "annual": [],
            "end_pre_tax_krw": float(capital_krw),
            "end_after_tax_krw": float(capital_krw),
            "total_tax_krw": 0.0,
            "pre_tax_cagr_krw": float("nan"),
            "after_tax_cagr_krw": float("nan"),
            "comprehensive_tax_years": [],
        }

    idx = pd.DatetimeIndex(pd.to_datetime(d.index))
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    d = pd.Series(d.to_numpy(), index=idx)
    fx_aligned = fx.reindex(idx, method="ffill").bfill()

    years = sorted(set(idx.year))
    eq_pre = float(capital_krw)
    eq_after = float(capital_krw)
    total_tax = 0.0
    annual_rows: list[dict] = []
    comp_years: list[int] = []

    prev_fx = float(fx_aligned.iloc[0])
    for y in years:
        mask = idx.year == y
        dy = d.loc[mask]
        fx_y = fx_aligned.loc[mask]
        usd_ret = float((1.0 + dy).prod() - 1.0)
        fx_end = float(fx_y.iloc[-1])
        fx_ratio = fx_end / prev_fx if prev_fx > 0 else 1.0
        krw_gross_factor = (1.0 + usd_ret) * fx_ratio

        # Pre-tax KRW path (for side-by-side comparison)
        eq_pre_end = eq_pre * krw_gross_factor

        # After-tax KRW path: tax realized annually on calendar-year KRW gain, NO loss carryforward
        start_after = eq_after
        end_before_tax = start_after * krw_gross_factor
        gain_krw = end_before_tax - start_after

        if tax_account == "us_direct":
            taxable = max(0.0, gain_krw - US_DIRECT_DEDUCTION_KRW)
            tax_paid = taxable * US_DIRECT_TAX_RATE
            comp_flag = False
        else:  # kr_listed_etf
            taxable = max(0.0, gain_krw)
            tax_paid = taxable * KR_ETF_TAX_RATE
            comp_flag = gain_krw > KR_COMPREHENSIVE_THRESHOLD_KRW
            if comp_flag:
                comp_years.append(int(y))

        end_after = end_before_tax - tax_paid
        after_ret = (end_after / start_after - 1.0) if start_after > 0 else float("nan")
        pre_ret = krw_gross_factor - 1.0

        annual_rows.append({
            "year": int(y),
            "sessions": int(len(dy)),
            "usd_return": usd_ret,
            "fx_start": round(prev_fx, 2),
            "fx_end": round(fx_end, 2),
            "pre_tax_return_krw": pre_ret,
            "pre_tax_pnl_krw": round(gain_krw, 0),
            "tax_krw": round(tax_paid, 0),
            "after_tax_pnl_krw": round(gain_krw - tax_paid, 0),
            "after_tax_return_krw": after_ret,
            "end_equity_krw": round(end_after, 0),
            "comprehensive_tax_flag": comp_flag,
        })

        total_tax += tax_paid
        eq_pre = eq_pre_end
        eq_after = end_after
        prev_fx = fx_end

    n_years = len(d) / 252.0
    pre_cagr = (eq_pre / capital_krw) ** (1.0 / n_years) - 1.0 if (n_years > 0 and eq_pre > 0 and capital_krw > 0) else float("nan")
    after_cagr = (eq_after / capital_krw) ** (1.0 / n_years) - 1.0 if (n_years > 0 and eq_after > 0 and capital_krw > 0) else float("nan")

    return {
        "tax_account": tax_account,
        "capital_krw": float(capital_krw),
        "annual": annual_rows,
        "end_pre_tax_krw": round(eq_pre, 0),
        "end_after_tax_krw": round(eq_after, 0),
        "total_tax_krw": round(total_tax, 0),
        "pre_tax_cagr_krw": pre_cagr,
        "after_tax_cagr_krw": after_cagr,
        "comprehensive_tax_years": comp_years,
    }


def annual_krw_after_tax(
    daily_net: pd.Series,
    fx_close: pd.Series | None = None,
    capital_krw: float = 50_000_000.0,
    tax_account: str = "us_direct",
    fx_fallback: float = 1350.0,
) -> dict:
    """Compute annual KRW pre-tax/after-tax P&L for `tax_account` plus side-by-side account comparison."""
    if tax_account not in TAX_ACCOUNTS:
        raise ValueError(f"unknown tax_account {tax_account!r}; choose from {TAX_ACCOUNTS}")
    d = pd.Series(daily_net).dropna()
    if len(d) == 0:
        empty = _simulate_account_years(d, pd.Series(dtype=float), capital_krw, tax_account)
        empty["fx_source"] = "n/a"
        empty["comparison"] = {}
        return empty

    fx, fx_source = align_fx_series(pd.DatetimeIndex(d.index), fx_close, fx_fallback=fx_fallback)
    primary = _simulate_account_years(d, fx, capital_krw, tax_account)
    comp = {}
    for acct in TAX_ACCOUNTS:
        res = primary if acct == tax_account else _simulate_account_years(d, fx, capital_krw, acct)
        comp[acct] = {
            "end_after_tax_krw": res["end_after_tax_krw"],
            "total_tax_krw": res["total_tax_krw"],
            "after_tax_cagr_krw": res["after_tax_cagr_krw"],
            "comprehensive_tax_years": res["comprehensive_tax_years"],
        }
    primary["fx_source"] = fx_source
    primary["comparison"] = comp
    return primary
