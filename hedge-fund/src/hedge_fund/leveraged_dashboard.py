"""Static HTML + JSON comparison dashboard for Track #2 Leveraged 6-Sleeve Suite (`docs/fund/leveraged/`)."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

SLEEVE_COLORS: Dict[str, str] = {
    "cash_etf_conservative_1_5x": "#34d399",     # emerald
    "ibkr_margin_conservative_1_5x": "#2dd4bf",  # teal
    "cash_etf_balanced_2_0x": "#38bdf8",         # sky cyan
    "ibkr_margin_balanced_2_0x": "#818cf8",      # indigo
    "cash_etf_aggressive_3_0x": "#f59e0b",       # amber
    "ibkr_margin_aggressive_3_0x": "#fb7185",    # rose
}


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def _fmt_usd(v: float) -> str:
    return f"${v:,.2f}"


def _fmt_pct(v: float, signed: bool = True) -> str:
    return f"{v:+.2f}%" if signed else f"{v:.2f}%"


def _fmt_lev_badge(v: float) -> str:
    return f"{v:.2f}x" if abs(v * 10 - round(v * 10)) > 1e-4 else f"{v:.1f}x"


def _build_multi_svg(
    state: Dict[str, Any],
    cfg_by_id: Optional[Dict[str, Dict[str, Any]]] = None,
    core_state: Optional[Dict[str, Any]] = None,
) -> str:
    w, h = 920, 290
    pad_l, pad_r, pad_t, pad_b = 72, 24, 18, 32
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    cap = float(state.get("inception_capital_usd", 100_000.0))

    spy_hist = state.get("spy_history") or []
    dates = ["Start"] + [r["date"] for r in spy_hist]
    n = len(dates)

    series: List[tuple[str, str, List[float], bool]] = []
    # SPY dashed benchmark
    spy_vals = [cap] + [float(r["equity_usd"]) for r in spy_hist]
    series.append(("SPY (1x Bench)", "#94a3b8", spy_vals, True))

    # Optional Core v1.2 1x curve aligned by date
    if core_state and core_state.get("equity_history"):
        cmap = {r["date"]: float(r["equity_usd"]) for r in core_state["equity_history"]}
        c_vals = [cap]
        last_v = cap
        for d in dates[1:]:
            last_v = cmap.get(d, last_v)
            c_vals.append(last_v)
        series.append(("Core v1.2 (1.0x)", "#e2e8f0", c_vals, True))

    for sid, sl in (state.get("sleeves") or {}).items():
        vals = [cap] + [float(r["equity_usd"]) for r in (sl.get("equity_history") or [])]
        while len(vals) < n:
            vals.append(vals[-1])
        lbl = (cfg_by_id or {}).get(sid, {}).get("label") or sl.get("label", sid)
        series.append((lbl, SLEEVE_COLORS.get(sid, "#38bdf8"), vals[:n], False))

    all_v = [v for _, _, vs, _ in series for v in vs]
    vmin, vmax = min(all_v), max(all_v)
    span = max(vmax - vmin, cap * 0.01)
    y_lo, y_hi = vmin - span * 0.14, vmax + span * 0.14

    def sx(i: int) -> float:
        return pad_l + (pw * i / max(1, n - 1))

    def sy(v: float) -> float:
        return pad_t + ph * (1.0 - (v - y_lo) / max(1e-6, y_hi - y_lo))

    grid = []
    for k in range(5):
        gv = y_lo + (y_hi - y_lo) * (k / 4.0)
        gy = sy(gv)
        grid.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" stroke="#1e293b" stroke-width="1"/>'
            f'<text x="{pad_l - 8}" y="{gy + 4:.1f}" fill="#8a9bb5" font-size="10" text-anchor="end">${gv:,.0f}</text>'
        )

    polylines = []
    for _, color, vals, dashed in series:
        pts = " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(vals))
        dash_attr = ' stroke-dasharray="5 4" stroke-width="1.6"' if dashed else ' stroke-width="2.2"'
        polylines.append(f'<polyline points="{pts}" fill="none" stroke="{color}"{dash_attr}/>')
        polylines.append(f'<circle cx="{sx(n - 1):.1f}" cy="{sy(vals[-1]):.1f}" r="3.6" fill="{color}"/>')

    base_y = sy(cap)
    x_labels = [
        f'<text x="{sx(0):.1f}" y="{h - 8}" fill="#8a9bb5" font-size="10" text-anchor="start">{_esc(dates[0])}</text>',
        f'<text x="{sx(n - 1):.1f}" y="{h - 8}" fill="#38bdf8" font-size="10" text-anchor="end">{_esc(dates[-1])}</text>',
    ]
    if n >= 5:
        mid = n // 2
        x_labels.append(
            f'<text x="{sx(mid):.1f}" y="{h - 8}" fill="#8a9bb5" font-size="10" text-anchor="middle">{_esc(dates[mid])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" height="290" role="img" aria-label="Track 2 Leveraged 6-Sleeve Equity Curves">
      {''.join(grid)}
      <line x1="{pad_l}" y1="{base_y:.1f}" x2="{w - pad_r}" y2="{base_y:.1f}" stroke="#334155" stroke-dasharray="3 3" stroke-width="1"/>
      {''.join(polylines)}
      {''.join(x_labels)}
    </svg>"""


def build_leveraged_dashboard(
    state: Dict[str, Any],
    cfg: Dict[str, Any],
    out_dir: Path,
    core_state: Optional[Dict[str, Any]] = None,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = float(state.get("inception_capital_usd", 100_000.0))
    regime = str(state.get("last_regime", "MID_NEUTRAL"))
    spy_eq = float(state.get("spy_equity_usd", cap))
    spy_ret = ((spy_eq / cap) - 1.0) * 100.0
    lock_ok = bool(state.get("strategy_integrity_verified", True))
    cost_bps = float(cfg.get("cost_bps_per_side", 8.0))
    spread_pct = float(cfg.get("margin_spread_ann", 0.015)) * 100.0

    # Save machine-readable JSON
    (out_dir / "leveraged_data.json").write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")

    cfg_by_id: Dict[str, Dict[str, Any]] = {s["id"]: s for s in (cfg.get("sleeves") or [])}

    def _meta(sl: Dict[str, Any], key: str, default: Any) -> Any:
        sc = cfg_by_id.get(sl["id"], {})
        return sc.get(key, sl.get(key, default))

    # Sort sleeves by live equity descending for leaderboard
    sleeves_list = list((state.get("sleeves") or {}).values())
    ranked = sorted(sleeves_list, key=lambda s: float(s.get("equity_usd", cap)), reverse=True)

    # Leaderboard rows
    rows_html: List[str] = []
    if core_state:
        c_eq = float(core_state.get("equity_usd", cap))
        c_ret = ((c_eq / cap) - 1.0) * 100.0
        c_bt = core_state.get("backtest_reference_22y") or {}
        c_bt_txt = f"{c_bt.get('cagr_pct', 6.67):+.2f}% / SR {c_bt.get('sharpe', 0.97):.2f} / {c_bt.get('mdd_pct', -12.56):.1f}%"
        rows_html.append(
            f"""<tr style="background:rgba(226,232,240,0.04);">
              <td><span class="dot" style="background:#e2e8f0"></span><strong>Core v1.2 (1.0x 기준선)</strong></td>
              <td><span class="badge badge-base">CORE 1.0x</span></td>
              <td class="muted">현금 1x+BIL</td>
              <td class="mono"><strong>{_fmt_usd(c_eq)}</strong></td>
              <td class="mono {'pos' if c_ret >= 0 else 'neg'}"><strong>{_fmt_pct(c_ret)}</strong></td>
              <td class="mono neg">{float(core_state.get('max_drawdown_pct', 0.0)):.2f}%</td>
              <td class="mono">1.00x max</td>
              <td class="mono">{_fmt_usd(float(core_state.get('cumulative_cost_usd', 0.0)))}</td>
              <td class="mono">$0.00</td>
              <td class="mono muted">{_esc(c_bt_txt)}</td>
            </tr>"""
        )

    for idx, sl in enumerate(ranked, 1):
        sid = sl["id"]
        eq = float(sl.get("equity_usd", cap))
        ret = ((eq / cap) - 1.0) * 100.0
        col = SLEEVE_COLORS.get(sid, "#38bdf8")
        lbl = str(_meta(sl, "label", sid))
        tier = str(_meta(sl, "tier", ""))
        max_lev = float(_meta(sl, "max_leverage", 1.0))
        track = str(_meta(sl, "track", ""))
        track_lbl = "현금ETF (마진콜 0%)" if track == "cash_etf" else "IBKR마진 (Reg T · 360일)"
        bt = sl.get("backtest_reference_16_5y") or {}
        stale_ref = str(state.get("version") or "") != str(cfg.get("version") or "")
        bt_txt = (
            "STALE REF (run lev-migrate)"
            if stale_ref
            else (
                f"{bt['cagr_pct']:+.2f}% / SR {bt['sharpe']:.2f} / {bt['mdd_pct']:.1f}%"
                if bt and "cagr_pct" in bt
                else "Pending"
            )
        )
        rows_html.append(
            f"""<tr>
              <td><span class="dot" style="background:{col}"></span><strong>#{idx} {_esc(lbl)}</strong></td>
              <td><span class="badge badge-{tier.lower()}">{_esc(tier)} {_fmt_lev_badge(max_lev)}</span></td>
              <td class="muted">{_esc(track_lbl)}</td>
              <td class="mono"><strong>{_fmt_usd(eq)}</strong></td>
              <td class="mono {'pos' if ret >= 0 else 'neg'}"><strong>{_fmt_pct(ret)}</strong></td>
              <td class="mono neg">{float(sl.get('max_drawdown_pct', 0.0)):.2f}%</td>
              <td class="mono cyan">{float(sl.get('effective_leverage', 0.0)):.2f}x</td>
              <td class="mono">{_fmt_usd(float(sl.get('cumulative_cost_usd', 0.0)))}</td>
              <td class="mono">{_fmt_usd(float(sl.get('cumulative_margin_interest_usd', 0.0)))}</td>
              <td class="mono muted">{_esc(bt_txt)}</td>
            </tr>"""
        )

    # Holdings cards for all 6 sleeves
    cards_html: List[str] = []
    for sl in sleeves_list:
        sid = sl["id"]
        col = SLEEVE_COLORS.get(sid, "#38bdf8")
        lbl = str(_meta(sl, "label", sid))
        w_map = sl.get("current_weights") or {}
        w_str = ", ".join(f"{s} {v*100:.1f}%" for s, v in sorted(w_map.items(), key=lambda kv: -abs(kv[1]))) or "100% Cash"
        gross_sum = sum(abs(v) for v in w_map.values()) * 100.0
        cards_html.append(
            f"""<div class="pod-card" style="border-top:2px solid {col};">
              <div class="pod-head">
                <strong>{_esc(lbl)}</strong>
                <span class="mono cyan">{float(sl.get('effective_leverage', 0.0)):.2f}x eff</span>
              </div>
              <div class="pod-desc mono">
                NAV {_fmt_usd(float(sl.get('equity_usd', cap)))} · Risk: {_esc(sl.get('risk_state', 'NORMAL'))} ({float(sl.get('dd_scale', 1.0)):.2f}x) · Gross {gross_sum:.1f}%
              </div>
              <div class="pod-targets mono">{_esc(w_str)}</div>
            </div>"""
        )

    # Legend items
    legend_items = [
        '<span class="leg"><span class="dot" style="background:#94a3b8"></span>SPY (점선)</span>',
        '<span class="leg"><span class="dot" style="background:#e2e8f0"></span>Core v1.2 1.0x (점선)</span>',
    ] + [
        f'<span class="leg"><span class="dot" style="background:{SLEEVE_COLORS.get(sl["id"], "#38bdf8")}"></span>{_esc(_meta(sl, "label", sl["id"]))}</span>'
        for sl in sleeves_list
    ]

    # Collect latest trades across all 6 sleeves
    all_trades: List[Dict[str, Any]] = []
    for sl in sleeves_list:
        sl_lbl = str(_meta(sl, "label", sl["id"]))
        for tr in (sl.get("trade_log") or [])[-8:]:
            item = dict(tr)
            item["sleeve_label"] = sl_lbl
            all_trades.append(item)
    all_trades.sort(key=lambda r: (r.get("date", ""), r.get("sleeve_label", "")), reverse=True)
    trade_rows = "".join(
        f"""<tr>
          <td class="mono">{_esc(t['date'])}</td>
          <td>{_esc(t['sleeve_label'])}</td>
          <td class="mono"><strong>{_esc(t['symbol'])}</strong></td>
          <td><span class="act act-{_esc(t['action'])}">{_esc(t['action'])}</span></td>
          <td class="mono">{t['prev_w_pct']:.1f}% → {t['new_w_pct']:.1f}%</td>
          <td class="mono">{_fmt_usd(float(t['notional_usd']))}</td>
          <td class="mono muted">{_fmt_usd(float(t['cost_usd']))}</td>
          <td class="muted">{_esc(t['reason'])}</td>
        </tr>"""
        for t in all_trades[:30]
    ) or '<tr><td colspan="8" class="muted" style="text-align:center;padding:16px;">No trades logged yet.</td></tr>'

    svg_html = _build_multi_svg(state, cfg_by_id=cfg_by_id, core_state=core_state)
    lock_txt = "LOCKED & VERIFIED" if lock_ok else "HASH MISMATCH"
    lock_cls = "pos" if lock_ok else "neg"
    op_acks = list(state.get("operator_acks") or [])
    acks_card_html = ""
    if op_acks:
        ack_rows = "".join(
            f"<tr><td class='mono'>{_esc(a.get('date',''))}</td><td class='mono'><strong>{_esc(a.get('symbol','*'))}</strong></td>"
            f"<td class='mono'>{_esc(a.get('guard',''))}</td><td class='muted'>{_esc(a.get('detail',''))}</td>"
            f"<td class='muted'>{_esc(a.get('reason',''))}</td><td class='mono muted'>{_esc(a.get('run_id',''))}</td></tr>"
            for a in op_acks[-20:]
        )
        acks_card_html = (
            f'<section class="card"><h2>Operator Guard Acknowledgements ({len(op_acks)})</h2>'
            '<div class="tbl-wrap"><table><thead><tr><th>Date</th><th>Symbol</th><th>Guard</th><th>Detail</th><th>Reason</th><th>Run ID</th></tr></thead>'
            f'<tbody>{ack_rows}</tbody></table></div></section>'
        )
    top_sl = ranked[0] if ranked else None
    top_lbl = str(_meta(top_sl, "label", top_sl["id"])) if top_sl else "-"
    top_ret = (((float(top_sl["equity_usd"]) / cap) - 1.0) * 100.0) if top_sl else 0.0

    html_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>Track #2 Leveraged 6-Sleeve Suite — Live Paper Tracker</title>
  <style>
    :root {{
      --bg:#0a0e17; --panel:#111827; --border:#1f2b42;
      --text:#e5ecf6; --muted:#8a9bb5; --green:#10b981; --red:#ef4444; --cyan:#38bdf8; --amber:#f59e0b;
    }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--bg); color:var(--text); font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; font-size:14px; line-height:1.5; }}
    .wrap {{ max-width:1260px; margin:0 auto; padding:20px 18px 48px; }}
    .mono {{ font-family:'JetBrains Mono','Fira Code',Consolas,monospace; font-variant-numeric:tabular-nums; }}
    .pos {{ color:var(--green); }} .neg {{ color:var(--red); }} .cyan {{ color:var(--cyan); }} .muted {{ color:var(--muted); }}
    header {{ display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:14px; padding-bottom:16px; border-bottom:1px solid var(--border); margin-bottom:18px; }}
    .title h1 {{ font-size:21px; font-weight:800; letter-spacing:-0.02em; display:flex; align-items:center; gap:9px; flex-wrap:wrap; }}
    .tag-lev {{ background:rgba(245,158,11,0.16); color:#fbbf24; border:1px solid rgba(245,158,11,0.45); font-size:11px; padding:2px 8px; border-radius:99px; font-weight:700; }}
    .sub {{ color:var(--muted); font-size:12px; margin-top:4px; }}
    nav {{ display:flex; gap:8px; flex-wrap:wrap; }}
    nav a {{ color:var(--text); text-decoration:none; background:var(--panel); border:1px solid var(--border); padding:7px 12px; border-radius:7px; font-size:12px; font-weight:600; }}
    nav a:hover {{ border-color:var(--cyan); color:var(--cyan); }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:11px; margin-bottom:16px; }}
    .kpi {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:13px 15px; }}
    .kpi .lbl {{ font-size:11px; text-transform:uppercase; letter-spacing:0.05em; color:var(--muted); }}
    .kpi .num {{ font-size:19px; font-weight:800; margin-top:4px; }}
    .kpi .sub2 {{ font-size:11px; color:var(--muted); margin-top:3px; }}
    .card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:15px 16px; margin-bottom:16px; }}
    .card h2 {{ font-size:13px; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); margin-bottom:12px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
    .legend {{ display:flex; flex-wrap:wrap; gap:12px; font-size:11px; color:var(--muted); margin-bottom:8px; }}
    .leg {{ display:inline-flex; align-items:center; gap:5px; }}
    .dot {{ display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:5px; }}
    .tbl-wrap {{ overflow-x:auto; }}
    table {{ width:100%; border-collapse:collapse; font-size:12px; }}
    th {{ text-align:left; color:var(--muted); font-size:11px; text-transform:uppercase; padding:8px; border-bottom:1px solid var(--border); white-space:nowrap; }}
    td {{ padding:8px; border-bottom:1px solid rgba(31,43,66,0.55); white-space:nowrap; }}
    .badge {{ font-size:10px; font-weight:700; padding:2px 7px; border-radius:99px; }}
    .badge-base {{ background:rgba(226,232,240,0.14); color:#e2e8f0; border:1px solid rgba(226,232,240,0.3); }}
    .badge-conservative {{ background:rgba(16,185,129,0.15); color:#34d399; border:1px solid rgba(16,185,129,0.38); }}
    .badge-balanced {{ background:rgba(56,189,248,0.15); color:#38bdf8; border:1px solid rgba(56,189,248,0.38); }}
    .badge-aggressive {{ background:rgba(245,158,11,0.16); color:#fbbf24; border:1px solid rgba(245,158,11,0.42); }}
    .pods-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:11px; margin-bottom:16px; }}
    .pod-card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:13px 15px; }}
    .pod-head {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px; }}
    .pod-desc {{ font-size:11px; color:var(--muted); margin-bottom:6px; }}
    .pod-targets {{ font-size:11px; color:var(--cyan); line-height:1.5; }}
    .pill {{ font-size:10px; font-weight:700; padding:2px 7px; border-radius:99px; }}
    .pill-CALM_UP {{ background:rgba(16,185,129,0.16); color:#34d399; }}
    .pill-MID_NEUTRAL {{ background:rgba(245,158,11,0.16); color:#fbbf24; }}
    .pill-HIGH_STRESS {{ background:rgba(239,68,68,0.16); color:#f87171; }}
    .act {{ font-size:10px; font-weight:700; padding:2px 6px; border-radius:4px; }}
    .act-BUY,.act-ADD {{ background:rgba(16,185,129,0.16); color:#34d399; }}
    .act-TRIM,.act-EXIT {{ background:rgba(148,163,184,0.16); color:#cbd5e1; }}
    footer {{ text-align:center; color:var(--muted); font-size:11px; margin-top:24px; padding-top:14px; border-top:1px solid var(--border); }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="title">
        <h1>⚡ Track #2 Leveraged 6-Sleeve Suite <span class="tag-lev">VIRTUAL $100K × 6 · ISOLATED</span></h1>
        <div class="sub">
          Inception: {_esc(state.get("inception_date") or "Pending")} ·
          Last US Close: <strong>{_esc(state.get("last_processed_date") or "Pending")}</strong> ·
          Trading Days: <strong>{int(state.get("trading_days_completed", 0))}</strong> ·
          Core v1.2 &amp; Arena Untouched
        </div>
      </div>
      <nav>
        <a href="../index.html">← Core v1.2 (1.0x)</a>
        <a href="../../index.html">AI Trading Arena</a>
        <a href="leveraged_data.json" target="_blank" rel="noopener">JSON Ledger</a>
      </nav>
    </header>

    <section class="kpis mono">
      <div class="kpi">
        <div class="lbl">Live Leader (6 Sleeves)</div>
        <div class="num {'pos' if top_ret >= 0 else 'neg'}">{_fmt_pct(top_ret)}</div>
        <div class="sub2">{_esc(top_lbl)} ({_fmt_usd(float(top_sl['equity_usd'])) if top_sl else '-'})</div>
      </div>
      <div class="kpi">
        <div class="lbl">SPY Benchmark</div>
        <div class="num {'pos' if spy_ret >= 0 else 'neg'}">{_fmt_pct(spy_ret)}</div>
        <div class="sub2">{_fmt_usd(spy_eq)} · Max DD {float(state.get('spy_max_drawdown_pct', 0.0)):.2f}%</div>
      </div>
      <div class="kpi">
        <div class="lbl">Market Regime (AA6)</div>
        <div class="num"><span class="pill pill-{_esc(regime)}">{_esc(regime)}</span></div>
        <div class="sub2">HIGH_STRESS 시 자동 ≤1.0x 축소</div>
      </div>
      <div class="kpi">
        <div class="lbl">Cost &amp; Margin Model</div>
        <div class="num cyan">{cost_bps:.0f}bp / Reg T &le;2x Init</div>
        <div class="sub2">IBKR Pro: +{spread_pct:.1f}%(&le;$100k)/+1.0% · 360d · FINRA 25%</div>
      </div>
      <div class="kpi">
        <div class="lbl">Strategy Integrity</div>
        <div class="num {lock_cls}" style="font-size:15px;">{lock_txt}</div>
        <div class="sub2">SHA-256 · fund-lev-lock-* · Acks: {len(op_acks)}</div>
      </div>
    </section>

    <section class="card">
      <h2>Live Multi-Sleeve Equity Curve ($100k Start vs Core v1.2 &amp; SPY)</h2>
      <div class="legend">{''.join(legend_items)}</div>
      {svg_html}
    </section>

    <section class="card">
      <h2>6-Sleeve Live Leaderboard &amp; 16.5y Real-ETF Backtest Reference (2010–2026, {cost_bps:.0f}bp)</h2>
      <div class="tbl-wrap">
        <table>
          <thead>
            <tr>
              <th>Sleeve</th><th>Tier</th><th>Track</th><th>Virtual NAV</th><th>Live Ret</th>
              <th>Live MDD</th><th>Eff Lev</th><th>Brokerage</th><th>Margin Int.</th><th>16.5y Ref (CAGR / SR / MDD)</th>
            </tr>
          </thead>
          <tbody>{''.join(rows_html)}</tbody>
        </table>
      </div>
    </section>

    <section class="pods-grid">
      {''.join(cards_html)}
    </section>

    {acks_card_html}

    <section class="card">
      <h2>Recent Virtual Execution Log (Latest 30 across 6 Sleeves)</h2>
      <div class="tbl-wrap">
        <table>
          <thead>
            <tr><th>Date</th><th>Sleeve</th><th>Symbol</th><th>Action</th><th>Weight</th><th>Notional</th><th>Cost ({cost_bps:.0f}bp)</th><th>Reason</th></tr>
          </thead>
          <tbody>{trade_rows}</tbody>
        </table>
      </div>
    </section>

    <footer>
      100% Virtual Paper Simulation · Zero Live Orders · Pre-Tax ({cost_bps:.0f}bp/side; 26bp Bal Cash 6.99% SR 0.68; Non-Tech+26bp SR 0.38–0.61; KR Income Tax Act Art. 97: Margin Interest Non-Deductible) ·
      IBKR Pro Actual/360 Blended Tiers + Reg T &le;2.0x Init + FINRA 25% &rarr; 30% Dynamic Liquidation ·
      3x ETFs Carry Severe Overnight Gap Risk · QQQ/XLK Tilt: Cons -1.9~2.6%p / Bal -2.7~2.8%p / Agg -2.8~7.5%p/yr · Single Vendor: Yahoo Finance · Not Investment Advice
    </footer>
  </div>
</body>
</html>"""

    out_html = out_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
