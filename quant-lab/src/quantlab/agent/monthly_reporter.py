"""Deterministic monthly research, weight, Korean brokerage cost, and KRW after-tax reporter.

Zero LLM dependency (zero HTTP 503 failures, zero hallucinations, 100% reproducible arithmetic).
Strictly for research and monitoring only — NEVER places orders and NEVER gives investment advice.
"""
from __future__ import annotations

import datetime as dt
import math
from pathlib import Path

import numpy as np
import pandas as pd

from ..backtest import metrics as M
from ..backtest import regimes as R
from ..backtest.costs import CostModel
from ..backtest.engine import run_backtest
from ..backtest.tax import annual_krw_after_tax
from ..data import get_source
from ..data.base import panel
from ..data.calendar import session_dates
from ..strategies.tsmom import TimeSeriesMomentum, month_start_mask
from .pipeline import ResearchConfig


def _fmt_pct(x: float | None, nd: int = 1) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x * 100:.{nd}f}%"


def _fmt_num(x: float | None, nd: int = 2) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:.{nd}f}"


def _fetch_krw_fx(source_name: str, start: str, end: str, source_kwargs: dict) -> pd.Series | None:
    if source_name != "yahoo":
        return None
    try:
        src = get_source("yahoo", **source_kwargs)
        return src.fetch("KRW=X", start, end, "1day")["close"]
    except Exception:
        try:
            import yfinance as yf
            raw = yf.download("KRW=X", start=start, end=end, interval="1d",
                              auto_adjust=False, progress=False, threads=False)
            if isinstance(raw.columns, pd.MultiIndex):
                raw.columns = raw.columns.get_level_values(0)
            col = "Close" if "Close" in raw.columns else ("close" if "close" in raw.columns else None)
            if col is not None:
                s = raw[col].astype(float).dropna()
                s = s[s > 0]
                if len(s):
                    return s
        except Exception:
            return None
    return None


def generate_monthly_report(
    cfg: ResearchConfig,
    out_dir: str | Path = "reports/monthly",
    as_of_end: str | None = None,
) -> dict[str, Path]:
    """Run the 15-ETF passive vol-parity reference model & TSMOM comparison and write Korean Markdown."""
    end_date = as_of_end or (dt.date.today().isoformat() if cfg.source == "yahoo" else cfg.end)
    src = get_source(cfg.source, **cfg.source_kwargs)
    bars: dict[str, pd.DataFrame] = {}
    for sym in cfg.symbols:
        bars[sym] = src.fetch(sym, cfg.start, end_date, "1day")

    close = panel(bars, "close")
    strat = TimeSeriesMomentum()
    params = strat.param_grid[0]
    band = float(params.get("min_change", 0.05))

    # Primary reference: Passive Vol-Parity Twin (40%/sigma, 1x cap, 5% no-trade band; 19y OOS Sharpe 0.83)
    w_passive = strat.benchmark_weights(bars, params)
    # Comparison only: 12-month TSMOM (previously REJECTed twice vs passive twin)
    w_tsmom = strat.weights(bars, params)

    # Latest EWMA 60-day annualized volatility & 12-month return per asset
    r = close.pct_change()
    sigma = np.sqrt(strat.ann_factor * (r**2).ewm(com=strat.vol_com, min_periods=60).mean())
    mom12 = close / close.shift(int(params.get("lookback", 252))) - 1.0

    # Identify the two most recent month-start rebalance dates for diffing
    ms_mask = month_start_mask(close.index)
    ms_idx = close.index[ms_mask]
    latest_ts = close.index[-1]
    latest_date_str = latest_ts.date().isoformat()
    cur_reb_ts = ms_idx[-1] if len(ms_idx) >= 1 else latest_ts
    prev_reb_ts = ms_idx[-2] if len(ms_idx) >= 2 else close.index[0]

    cur_w = w_passive.loc[cur_reb_ts]
    prev_w = w_passive.loc[prev_reb_ts]
    cur_tsmom_w = w_tsmom.loc[cur_reb_ts]
    latest_sig = sigma.iloc[-1]
    latest_mom = mom12.iloc[-1]

    # One-way rebalance turnover at the latest month-start decision
    dw = (cur_w - prev_w).abs()
    one_way_turnover = float(dw.sum() / 2.0)  # buys == sells approx; gross traded = dw.sum()
    gross_traded = float(dw.sum())

    # Korean brokerage estimated cost (7bp promo + 1bp slip = 8bp; 25bp base + 1bp slip = 26bp)
    cap = float(cfg.capital_krw)
    kr_ev_bps = CostModel.for_account("kr_event", slippage_bps=cfg.slippage_bps).one_way_bps()
    kr_ba_bps = CostModel.for_account("kr_base", slippage_bps=cfg.slippage_bps).one_way_bps()
    est_fee_ev_krw = cap * gross_traded * (kr_ev_bps / 1e4)
    est_fee_ba_krw = cap * gross_traded * (kr_ba_bps / 1e4)

    # SPY 20-session volatility regime (AA6 expanding terciles)
    first_sym = cfg.symbols[0]
    first_df = bars[first_sym]
    d_close = first_df["close"].groupby(session_dates(first_df.index)).last()
    d_close.index = pd.to_datetime(d_close.index)
    tv = R.trailing_vol(d_close, cfg.regime_window)
    reg_labels = R.regime_labels(tv)
    latest_reg = str(reg_labels.dropna().iloc[-1]) if reg_labels.dropna().size else "n/a"
    latest_rv20 = float(tv.dropna().iloc[-1] * math.sqrt(252)) if tv.dropna().size else float("nan")

    # Full-period net backtest under kr_event costs + KRW after-tax simulation
    cm_ev = CostModel.for_account("kr_event", slippage_bps=cfg.slippage_bps)
    bt_passive = run_backtest(close, w_passive, cm_ev, flat_eod=False)
    bt_tsmom = run_backtest(close, w_tsmom, cm_ev, flat_eod=False)
    # Trim initial 252-day warm-up for honest active statistics
    warm = min(252, max(0, len(bt_passive.daily_net) - 30))
    net_passive = bt_passive.daily_net.iloc[warm:]
    net_tsmom = bt_tsmom.daily_net.iloc[warm:]
    summ_passive = M.summary(net_passive, bt_passive.daily["turnover"].iloc[warm:])
    summ_tsmom = M.summary(net_tsmom, bt_tsmom.daily["turnover"].iloc[warm:])

    fx_close = _fetch_krw_fx(cfg.source, cfg.start, end_date, cfg.source_kwargs)
    tax_res = annual_krw_after_tax(
        net_passive,
        fx_close=fx_close,
        capital_krw=cap,
        tax_account=cfg.tax_account,
        fx_fallback=cfg.fx_fallback,
    )
    latest_fx = tax_res["annual"][-1]["fx_end"] if tax_res.get("annual") else cfg.fx_fallback

    ym = latest_date_str[:7]
    lines: list[str] = [
        f"# Quant-Lab 월간 자동 리서치·비중·원화 세후 리포트 ({ym})",
        "",
        "> **연구·모니터링 전용 리포트 (실주문 0% · 개인 투자 권유 아님)**  ",
        "> 100% 결정론적 Python 수학 계산으로 생성되었으며 LLM(Gemini 등) 판단에 의존하지 않습니다.",
        "",
        "## 1. 기준일 및 시장 국면 요약",
        f"- **데이터 출처:** `{cfg.source}` 일봉(`auto_adjust=True`), 기간 `{cfg.start}` ~ `{latest_date_str}` ({len(close):,} 거래일)",
        f"- **최근 리밸런싱 기준일:** `{cur_reb_ts.date().isoformat()}` (직전 월초: `{prev_reb_ts.date().isoformat()}`)",
        f"- **시장 변동성 국면 (AA6, `{first_sym}` 20일 변동성 확장 3분위):** **`{latest_reg}`** (최근 연환산 20일 변동성 {_fmt_pct(latest_rv20)})",
        f"- **USD/KRW 환율 ({tax_res.get('fx_source', 'fallback')}):** `{latest_fx:,.1f}원`",
        f"- **기준 자금 (시뮬레이션용):** `{cap:,.0f}원`",
        "",
        "## 2. 15-ETF 변동성 역가중 패시브 기준 모델 (`40%/σ`, 5% 무거래 구간) 이론상 목표 비중",
        "",
        "| 자산 | 60일 EWMA 변동성(연) | 12개월 수익률 | 직전 월 비중 | 이번 달 목표 비중 | 변화폭 | 5% 띠 통과 | (참고) TSMOM 비중 |",
        "|:---|---:|---:|---:|---:|---:|:---:|---:|",
    ]

    for sym in cfg.symbols:
        s_val = float(latest_sig.get(sym, float("nan")))
        m_val = float(latest_mom.get(sym, float("nan")))
        pw = float(prev_w.get(sym, 0.0))
        cw = float(cur_w.get(sym, 0.0))
        tw = float(cur_tsmom_w.get(sym, 0.0))
        delta = cw - pw
        moved = "변경" if abs(delta) > 1e-6 else "유지(띠 내)"
        lines.append(
            f"| `{sym}` | {_fmt_pct(s_val)} | {_fmt_pct(m_val)} | {_fmt_pct(pw)} | "
            f"**{_fmt_pct(cw)}** | {delta * 100:+.1f}%p | {moved} | {_fmt_pct(tw)} |"
        )

    lines += [
        "",
        f"- **총 이론 노출:** 패시브 변동성 역가중 `{cur_w.sum() * 100:.1f}%` (현금 `{(1.0 - cur_w.sum()) * 100:.1f}%`) / 참고 TSMOM `{cur_tsmom_w.sum() * 100:.1f}%`",
        f"- **이번 달 이론 거래량(매수+매도 합계):** 자본 대비 `{gross_traded * 100:.1f}%` (편도 기준 `{one_way_turnover * 100:.1f}%`)",
        f"- **예상 국내 거래비용 (기준 자금 {cap:,.0f}원):**",
        f"  - 국내 이벤트 수수료 (`kr_event`, 편도 {kr_ev_bps:.1f}bp = 수수료 7bp + 슬리피지 {cfg.slippage_bps:g}bp): **약 {est_fee_ev_krw:,.0f}원**",
        f"  - 국내 일반 수수료 (`kr_base`, 편도 {kr_ba_bps:.1f}bp = 수수료 25bp + 슬리피지 {cfg.slippage_bps:g}bp): **약 {est_fee_ba_krw:,.0f}원**",
        "",
        "## 3. 누적 시뮬레이션 요약 (`kr_event` 7bp+1bp 차감 후, 워밍업 252일 제외)",
        "",
        "| 모델 | 기간 (거래일) | Sharpe (`kr_event`) | CAGR (USD) | 연 변동성 | MDD | 일평균 회전율 |",
        "|:---|---:|---:|---:|---:|---:|---:|",
        f"| **15-ETF 변동성 역가중 패시브 (기준)** | {summ_passive['days']:,} | {_fmt_num(summ_passive['sharpe'])} | {_fmt_pct(summ_passive['cagr'])} | {_fmt_pct(summ_passive['ann_vol'])} | {_fmt_pct(summ_passive['max_drawdown'])} | {_fmt_num(summ_passive.get('avg_daily_turnover'), 4)}x |",
        f"| 15-ETF 12개월 TSMOM (참고·REJECT) | {summ_tsmom['days']:,} | {_fmt_num(summ_tsmom['sharpe'])} | {_fmt_pct(summ_tsmom['cagr'])} | {_fmt_pct(summ_tsmom['ann_vol'])} | {_fmt_pct(summ_tsmom['max_drawdown'])} | {_fmt_num(summ_tsmom.get('avg_daily_turnover'), 4)}x |",
        "",
        "## 4. 원화(KRW) 세후 연도별 시뮬레이션 (최근 6개년 · 기준 모델 · 보고 전용)",
        "",
        f"- 적용 기준: `kr_event` 비용 차감 후, 기본 계좌 `{tax_res['tax_account']}`, 초기 자금 `{cap:,.0f}원`, 환율 `{tax_res.get('fx_source')}` (손실 이월 없음)",
        "",
        "| 연도 | USD 수익률 | 환율 (연초→연말) | 원화 세전 손익 | 세금 (원) | 원화 세후 손익 | 세후 수익률 | 종합과세 (>2,000만) |",
        "|:---:|---:|:---:|---:|---:|---:|---:|:---:|",
    ]

    for row in (tax_res.get("annual") or [])[-6:]:
        cflag = "주의" if row["comprehensive_tax_flag"] else "-"
        lines.append(
            f"| {row['year']} | {_fmt_pct(row['usd_return'])} | {row['fx_start']:.0f}→{row['fx_end']:.0f} | "
            f"{row['pre_tax_pnl_krw']:+,.0f} | {row['tax_krw']:,.0f} | {row['after_tax_pnl_krw']:+,.0f} | "
            f"{_fmt_pct(row['after_tax_return_krw'])} | {cflag} |"
        )

    lines += [
        "",
        "### 계좌 유형별 누적 세후 비교 (`us_direct` vs `kr_listed_etf`)",
        "",
        "| 계좌 유형 | 기말 자산 (원) | 누적 세금 (원) | 원화 세후 CAGR | 연 2,000만 초과 연도 |",
        "|:---|---:|---:|---:|:---|",
    ]
    for acct, comp in (tax_res.get("comparison") or {}).items():
        cy = ", ".join(str(y) for y in comp["comprehensive_tax_years"]) if comp["comprehensive_tax_years"] else "없음"
        label = "미국 직접투자 (250만 공제·22%)" if acct == "us_direct" else "국내 상장 해외ETF (15.4%·공제없음)"
        lines.append(
            f"| {label} | {comp['end_after_tax_krw']:,.0f} | {comp['total_tax_krw']:,.0f} | "
            f"{_fmt_pct(comp['after_tax_cagr_krw'])} | {cy} |"
        )

    lines += [
        "",
        "---",
        "*면책: 본 리포트는 과거 공개 시세(`yfinance`) 기반의 자동 연구·시뮬레이션 산출물이며, 실제 세금 신고나 투자 의사결정의 근거로 사용할 수 없습니다. 세법 세부 적용은 세무 전문가 확인이 필요합니다.*",
        "",
    ]

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    dated_file = out_path / f"{ym}.md"
    latest_file = out_path / "LATEST_MONTHLY_REPORT.md"
    content = "\n".join(lines)
    dated_file.write_text(content, encoding="utf-8")
    latest_file.write_text(content, encoding="utf-8")
    return {"dated": dated_file, "latest": latest_file}
