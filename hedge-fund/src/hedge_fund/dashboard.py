"""Static HTML + JSON dashboard generator for the Virtual Automated Hedge Fund (`docs/fund/`)."""

from __future__ import annotations

import html
import json
import math
import statistics
from pathlib import Path
from typing import Any, Dict, List


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def _fmt_usd(v: float) -> str:
    return f"${v:,.2f}"


def _fmt_pct(v: float, signed: bool = True) -> str:
    return f"{v:+.2f}%" if signed else f"{v:.2f}%"


def _build_svg_chart(history: List[Dict[str, Any]], cap: float) -> str:
    """Pure-SVG dual-line equity curve (Fund NAV vs SPY) — works cleanly from Day 1 through 1,000+ days."""
    w, h = 880, 260
    pad_l, pad_r, pad_t, pad_b = 68, 22, 18, 30
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

    pts = [{"date": "Start", "equity_usd": cap, "spy_equity_usd": cap}] + list(history)
    n = len(pts)
    vals = [p["equity_usd"] for p in pts] + [p["spy_equity_usd"] for p in pts]
    vmin, vmax = min(vals), max(vals)
    span = max(vmax - vmin, cap * 0.01)
    y_lo, y_hi = vmin - span * 0.12, vmax + span * 0.12

    def sx(i: int) -> float:
        return pad_l + (pw * i / max(1, n - 1))

    def sy(v: float) -> float:
        return pad_t + ph * (1.0 - (v - y_lo) / max(1e-6, y_hi - y_lo))

    fund_poly = " ".join(f"{sx(i):.1f},{sy(p['equity_usd']):.1f}" for i, p in enumerate(pts))
    spy_poly = " ".join(f"{sx(i):.1f},{sy(p['spy_equity_usd']):.1f}" for i, p in enumerate(pts))
    area_poly = f"{sx(0):.1f},{pad_t + ph:.1f} {fund_poly} {sx(n - 1):.1f},{pad_t + ph:.1f}"

    grid_lines = []
    for k in range(5):
        gv = y_lo + (y_hi - y_lo) * (k / 4.0)
        gy = sy(gv)
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" stroke="#1e293b" stroke-width="1"/>'
            f'<text x="{pad_l - 8}" y="{gy + 4:.1f}" fill="#8a9bb5" font-size="10" text-anchor="end">${gv:,.0f}</text>'
        )

    base_y = sy(cap)
    x_labels = [
        f'<text x="{sx(0):.1f}" y="{h - 8}" fill="#8a9bb5" font-size="10" text-anchor="start">{_esc(pts[0]["date"])}</text>',
        f'<text x="{sx(n - 1):.1f}" y="{h - 8}" fill="#38bdf8" font-size="10" text-anchor="end">{_esc(pts[-1]["date"])}</text>',
    ]
    if n >= 5:
        mid = n // 2
        x_labels.append(
            f'<text x="{sx(mid):.1f}" y="{h - 8}" fill="#8a9bb5" font-size="10" text-anchor="middle">{_esc(pts[mid]["date"])}</text>'
        )

    last_f_x, last_f_y = sx(n - 1), sy(pts[-1]["equity_usd"])
    last_s_x, last_s_y = sx(n - 1), sy(pts[-1]["spy_equity_usd"])

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" height="260" role="img" aria-label="Fund NAV vs SPY Equity Curve">
      <defs>
        <linearGradient id="fundGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.28"/>
          <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.01"/>
        </linearGradient>
      </defs>
      {''.join(grid_lines)}
      <line x1="{pad_l}" y1="{base_y:.1f}" x2="{w - pad_r}" y2="{base_y:.1f}" stroke="#334155" stroke-dasharray="4 4" stroke-width="1"/>
      <polygon points="{area_poly}" fill="url(#fundGrad)"/>
      <polyline points="{spy_poly}" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5 4"/>
      <polyline points="{fund_poly}" fill="none" stroke="#38bdf8" stroke-width="2.4"/>
      <circle cx="{last_s_x:.1f}" cy="{last_s_y:.1f}" r="3.5" fill="#94a3b8"/>
      <circle cx="{last_f_x:.1f}" cy="{last_f_y:.1f}" r="4.5" fill="#38bdf8" stroke="#0a0e17" stroke-width="1.5"/>
      {''.join(x_labels)}
    </svg>"""


def build_fund_dashboard(
    state: Dict[str, Any],
    cfg: Dict[str, Any],
    out_dir: Path,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = float(state.get("inception_capital_usd", 100_000.0))
    eq = float(state.get("equity_usd", cap))
    spy_eq = float(state.get("spy_equity_usd", cap))
    fund_ret = ((eq / cap) - 1.0) * 100.0
    spy_ret = ((spy_eq / cap) - 1.0) * 100.0
    excess_ret = fund_ret - spy_ret

    hist: List[Dict[str, Any]] = list(state.get("equity_history") or [])
    rets = [h["daily_ret_pct"] / 100.0 for h in hist]
    if len(rets) >= 5:
        sd = statistics.stdev(rets)
        live_sr = f"{(statistics.mean(rets) / sd * math.sqrt(252.0)):+.2f}" if sd > 1e-12 else "N/A"
        live_vol = f"{sd * math.sqrt(252.0) * 100.0:.1f}%"
    else:
        live_sr = "Collecting (>=5d)"
        live_vol = "Collecting"

    cur_w: Dict[str, float] = dict(state.get("current_weights") or {})
    cash_sym = cfg.get("cash_sweep_symbol") or None
    risky_pct = sum(abs(v) for s, v in cur_w.items() if s != cash_sym) * 100.0
    sweep_pct = (abs(cur_w.get(cash_sym, 0.0)) * 100.0) if cash_sym else 0.0
    gross_pct = sum(abs(v) for v in cur_w.values()) * 100.0
    cash_pct = max(0.0, 100.0 - gross_pct)

    regime = str(state.get("last_regime") or "MID_NEUTRAL")
    risk_state = str(state.get("risk_state") or "NORMAL")
    dd_scale = float(state.get("dd_scale", 1.0))
    integrity_ok = bool(state.get("strategy_integrity_verified", True))

    # Build Allocation Bars (Risky ETFs first, then T-Bill Cash Sweep, then residual 0% Cash)
    alloc_items = sorted([(s, w) for s, w in cur_w.items() if s != cash_sym], key=lambda kv: -abs(kv[1]))
    if cash_sym and sweep_pct > 0.05:
        alloc_items.append((f"{cash_sym} (T-Bill Sweep)", cur_w[cash_sym]))
    alloc_items.append(("CASH (Buffer)", cash_pct / 100.0))
    alloc_rows = []
    for sym, w in alloc_items:
        pct = w * 100.0
        bar_w = min(100.0, abs(pct) * 2.2)
        bar_cls = "fill-cash" if "CASH" in sym else ("fill-sweep" if "T-Bill" in sym else ("fill-long" if pct >= 0 else "fill-short"))
        alloc_rows.append(
            f'<div class="alloc-row">'
            f'<span class="mono sym">{_esc(sym)}</span>'
            f'<div class="track"><div class="{bar_cls}" style="width:{bar_w:.1f}%"></div></div>'
            f'<span class="mono val">{pct:.1f}%</span>'
            f"</div>"
        )

    # Pod Roster Cards
    pod_targets = state.get("latest_pod_targets") or {}
    pod_cards = []
    for pid, meta in (cfg.get("pods") or {}).items():
        status = str(meta.get("status", "RESEARCH")).upper()
        bud = float(meta.get("budget", 0.0)) * 100.0
        desc = str(meta.get("description", ""))
        gate = str(meta.get("deployment_gate", ""))
        pt = pod_targets.get(pid) or {}
        pt_str = ", ".join(f"{k} {v*100:.0f}%" for k, v in sorted(pt.items(), key=lambda x: -abs(x[1]))) if pt else "—"
        badge_cls = "badge-active" if status == "ACTIVE" else "badge-research"
        gate_html = f'<div class="pod-gate">Deployment Gate: {_esc(gate)}</div>' if gate else ""
        pod_cards.append(
            f'<div class="pod-card">'
            f'<div class="pod-head"><strong class="mono">{_esc(pid)}</strong>'
            f'<span class="badge {badge_cls}">{_esc(status)} · {bud:.0f}%</span></div>'
            f'<p class="pod-desc">{_esc(desc)}</p>'
            f'<div class="pod-targets mono">Latest Pod Signal: {_esc(pt_str)}</div>'
            f"{gate_html}</div>"
        )

    # 22-Year Backtest Reference Strip
    bt = state.get("backtest_reference_22y")
    if isinstance(bt, dict):
        bt_html = (
            f'<div class="bt-strip mono">'
            f'<span><strong>Same-Code Reference ({_esc(bt["start_date"])} → {_esc(bt["end_date"])}, {bt["years"]}y):</strong></span>'
            f'<span>Fund CAGR <strong>{_fmt_pct(bt["cagr_pct"])}</strong> (SPY {_fmt_pct(bt["spy_cagr_pct"])})</span>'
            f'<span>Sharpe <strong class="cyan">{bt["sharpe"]:+.2f}</strong> (SPY {bt["spy_sharpe"]:+.2f})</span>'
            f'<span>MDD <strong class="neg">{bt["mdd_pct"]:.1f}%</strong> (SPY {bt["spy_mdd_pct"]:.1f}%)</span>'
            f'<span>Turnover <strong>{bt["avg_annual_turnover_x"]:.1f}x/yr</strong></span>'
            f'<span>Vol <strong>{bt["ann_vol_pct"]:.1f}%</strong></span>'
            f"</div>"
        )
    else:
        bt_html = ""

    # Trade Log Rows (latest 50)
    trades = list(reversed(state.get("trade_log") or []))[:50]
    if trades:
        trade_rows = "".join(
            f"<tr>"
            f"<td>{_esc(t['date'])}</td>"
            f"<td><strong>{_esc(t['symbol'])}</strong></td>"
            f"<td><span class='act act-{_esc(t['action'])}'>{_esc(t['action'])}</span></td>"
            f"<td>{t['prev_w_pct']:.1f}% → {t['new_w_pct']:.1f}% ({t['delta_w_pct']:+.1f}%)</td>"
            f"<td>${t['notional_usd']:,.0f}</td>"
            f"<td>${t['cost_usd']:.2f}</td>"
            f"<td>${t['price']:,.2f}</td>"
            f"<td class='muted'>{_esc(t['reason'])} · {_esc(t['regime'])}</td>"
            f"</tr>"
            for t in trades
        )
    else:
        trade_rows = '<tr><td colspan="8" class="muted" style="text-align:center;padding:16px">No trades executed yet.</td></tr>'

    # Daily History Rows (latest 30)
    hist_rows = "".join(
        f"<tr>"
        f"<td>{_esc(h['date'])}</td>"
        f"<td>${h['equity_usd']:,.2f}</td>"
        f"<td class=\"{'pos' if h['daily_ret_pct'] >= 0 else 'neg'}\">{h['daily_ret_pct']:+.2f}%</td>"
        f"<td class=\"{'pos' if h['spy_daily_ret_pct'] >= 0 else 'neg'}\">{h['spy_daily_ret_pct']:+.2f}%</td>"
        f"<td class='neg'>{h['dd_pct']:.2f}%</td>"
        f"<td>{h['gross_exp_pct']:.1f}%</td>"
        f"<td><span class='pill pill-{_esc(h['regime'])}'>{_esc(h['regime'])}</span></td>"
        f"<td>{_esc(h['risk_state'])}</td>"
        f"</tr>"
        for h in reversed(hist[-30:])
    )

    svg_chart = _build_svg_chart(hist, cap)
    hashes_str = " · ".join(f"{Path(k).name}:{v[:8]}" for k, v in (state.get("strategy_hashes") or {}).items())

    page_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{_esc(state.get("fund_name", "Virtual Hedge Fund"))} — Live Paper Tracker</title>
  <style>
    :root {{
      --bg:#0a0e17; --panel:#111827; --panel2:#161f32; --border:#1f2b42;
      --text:#e5ecf6; --muted:#8a9bb5; --green:#10b981; --red:#ef4444; --cyan:#38bdf8; --amber:#f59e0b;
    }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--bg); color:var(--text); font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; font-size:14px; line-height:1.5; }}
    .wrap {{ max-width:1220px; margin:0 auto; padding:20px 18px 48px; }}
    .mono {{ font-family:'JetBrains Mono','Fira Code',Consolas,monospace; font-variant-numeric:tabular-nums; }}
    .pos {{ color:var(--green); }} .neg {{ color:var(--red); }} .cyan {{ color:var(--cyan); }} .muted {{ color:var(--muted); }}
    header {{ display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:14px; padding-bottom:16px; border-bottom:1px solid var(--border); margin-bottom:18px; }}
    .title h1 {{ font-size:21px; font-weight:800; letter-spacing:-0.02em; display:flex; align-items:center; gap:9px; flex-wrap:wrap; }}
    .tag-paper {{ background:rgba(56,189,248,0.16); color:var(--cyan); border:1px solid rgba(56,189,248,0.4); font-size:11px; padding:2px 8px; border-radius:99px; font-weight:700; }}
    .sub {{ color:var(--muted); font-size:12px; margin-top:4px; }}
    nav {{ display:flex; gap:8px; flex-wrap:wrap; }}
    nav a {{ color:var(--text); text-decoration:none; background:var(--panel); border:1px solid var(--border); padding:7px 12px; border-radius:7px; font-size:12px; font-weight:600; }}
    nav a:hover {{ border-color:var(--cyan); color:var(--cyan); }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(175px,1fr)); gap:11px; margin-bottom:16px; }}
    .kpi {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:13px 15px; }}
    .kpi .lbl {{ font-size:11px; text-transform:uppercase; letter-spacing:0.05em; color:var(--muted); }}
    .kpi .num {{ font-size:20px; font-weight:800; margin-top:4px; }}
    .kpi .sub2 {{ font-size:11px; color:var(--muted); margin-top:3px; }}
    .bt-strip {{ display:flex; flex-wrap:wrap; gap:14px; align-items:center; background:rgba(56,189,248,0.07); border:1px solid rgba(56,189,248,0.22); border-radius:9px; padding:10px 14px; font-size:12px; margin-bottom:16px; }}
    .grid-2 {{ display:grid; grid-template-columns:1.65fr 1fr; gap:14px; margin-bottom:16px; }}
    @media (max-width:900px) {{ .grid-2 {{ grid-template-columns:1fr; }} }}
    .card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:15px 16px; margin-bottom:14px; }}
    .card h2 {{ font-size:13px; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); margin-bottom:12px; display:flex; justify-content:space-between; align-items:center; }}
    .alloc-row {{ display:grid; grid-template-columns:135px 1fr 56px; gap:10px; align-items:center; margin-bottom:8px; font-size:12px; }}
    .track {{ height:9px; background:var(--bg); border:1px solid var(--border); border-radius:5px; overflow:hidden; }}
    .fill-long {{ height:100%; background:linear-gradient(90deg,#059669,#34d399); }}
    .fill-short {{ height:100%; background:linear-gradient(90deg,#dc2626,#f87171); }}
    .fill-sweep {{ height:100%; background:linear-gradient(90deg,#0284c7,#38bdf8); }}
    .fill-cash {{ height:100%; background:#475569; }}
    .val {{ text-align:right; font-weight:700; }}
    .pods-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:11px; margin-bottom:16px; }}
    .pod-card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:13px 15px; }}
    .pod-head {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px; }}
    .pod-desc {{ font-size:12px; color:var(--muted); margin-bottom:8px; }}
    .pod-targets {{ font-size:11px; color:var(--cyan); }}
    .pod-gate {{ margin-top:7px; font-size:11px; color:var(--amber); background:rgba(245,158,11,0.1); border:1px solid rgba(245,158,11,0.28); padding:5px 8px; border-radius:6px; }}
    .badge {{ font-size:10px; font-weight:700; padding:2px 7px; border-radius:99px; }}
    .badge-active {{ background:rgba(16,185,129,0.15); color:#34d399; border:1px solid rgba(16,185,129,0.38); }}
    .badge-research {{ background:rgba(245,158,11,0.14); color:#fbbf24; border:1px solid rgba(245,158,11,0.38); }}
    .pill {{ font-size:10px; font-weight:700; padding:2px 7px; border-radius:99px; }}
    .pill-CALM_UP {{ background:rgba(16,185,129,0.16); color:#34d399; }}
    .pill-MID_NEUTRAL {{ background:rgba(245,158,11,0.16); color:#fbbf24; }}
    .pill-HIGH_STRESS {{ background:rgba(239,68,68,0.16); color:#f87171; }}
    .tbl-wrap {{ overflow-x:auto; }}
    table {{ width:100%; border-collapse:collapse; font-size:12px; }}
    th {{ text-align:left; color:var(--muted); font-size:11px; text-transform:uppercase; padding:7px 8px; border-bottom:1px solid var(--border); }}
    td {{ padding:7px 8px; border-bottom:1px solid rgba(31,43,66,0.55); white-space:nowrap; }}
    .act {{ font-size:10px; font-weight:700; padding:2px 6px; border-radius:4px; }}
    .act-BUY,.act-ADD {{ background:rgba(16,185,129,0.16); color:#34d399; }}
    .act-TRIM,.act-EXIT {{ background:rgba(148,163,184,0.16); color:#cbd5e1; }}
    footer {{ margin-top:20px; padding-top:14px; border-top:1px solid var(--border); font-size:11px; color:var(--muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="title">
        <h1>{_esc(state.get("fund_name"))} <span class="tag-paper">VIRTUAL $100K PAPER · $0 REAL MONEY</span></h1>
        <div class="sub mono">
          Inception: {_esc(state.get("inception_date") or "Pending")} ·
          Last US Close: <strong>{_esc(state.get("last_processed_date") or "Pending")}</strong> ·
          Trading Days: <strong>{int(state.get("trading_days_completed", 0))}</strong> ·
          Updated UTC: {_esc(state.get("last_updated_utc") or "-")}
        </div>
      </div>
      <nav>
        <a href="leveraged/index.html" style="border-color:rgba(245,158,11,0.5);color:#fbbf24;">⚡ Track #2 레버리지 6종</a>
        <a href="../index.html">← AI Trading Arena</a>
        <a href="../reports.html">Daily Reports</a>
        <a href="fund_data.json" target="_blank" rel="noopener">JSON Ledger</a>
      </nav>
    </header>

    <section class="kpis mono">
      <div class="kpi">
        <div class="lbl">Virtual NAV</div>
        <div class="num">{_fmt_usd(eq)}</div>
        <div class="sub2">Start {_fmt_usd(cap)} · SPY {_fmt_usd(spy_eq)}</div>
      </div>
      <div class="kpi">
        <div class="lbl">Cumulative Return</div>
        <div class="num {'pos' if fund_ret >= 0 else 'neg'}">{_fmt_pct(fund_ret)}</div>
        <div class="sub2">SPY {_fmt_pct(spy_ret)} · Alpha {_fmt_pct(excess_ret)}</div>
      </div>
      <div class="kpi">
        <div class="lbl">Drawdown &amp; CIO Risk</div>
        <div class="num neg">{state.get("current_drawdown_pct", 0.0):.2f}%</div>
        <div class="sub2">Max DD {state.get("max_drawdown_pct", 0.0):.2f}% · <strong>{_esc(risk_state)} ({dd_scale:.2f}x)</strong></div>
      </div>
      <div class="kpi">
        <div class="lbl">Market Regime (AA6)</div>
        <div class="num"><span class="pill pill-{_esc(regime)}" style="font-size:13px;padding:4px 10px">{_esc(regime)}</span></div>
        <div class="sub2">Risky {risky_pct:.1f}% · T-Bill {sweep_pct:.1f}% · Cash {cash_pct:.1f}%</div>
      </div>
      <div class="kpi">
        <div class="lbl">Forward Sharpe / Vol</div>
        <div class="num cyan">{_esc(live_sr)}</div>
        <div class="sub2">Ann Vol {_esc(live_vol)} · Cost ${state.get("cumulative_cost_usd", 0.0):,.2f}</div>
      </div>
      <div class="kpi">
        <div class="lbl">Code Integrity Lock</div>
        <div class="num {'pos' if integrity_ok else 'neg'}">{'VERIFIED' if integrity_ok else 'MODIFIED'}</div>
        <div class="sub2">Turnover {state.get("cumulative_turnover", 0.0):.2f}x · Netting Saved {state.get("cumulative_netting_saved_weight", 0.0)*100:.1f}%</div>
      </div>
    </section>

    {bt_html}

    <div class="grid-2">
      <section class="card">
        <h2>Equity Curve — Virtual Fund (Cyan) vs SPY Benchmark (Dashed)</h2>
        {svg_chart}
      </section>
      <section class="card">
        <h2>Current Netted Portfolio Allocation <span class="mono" style="color:var(--cyan)">Risky {risky_pct:.1f}% · T-Bill {sweep_pct:.1f}%</span></h2>
        {''.join(alloc_rows)}
      </section>
    </div>

    <section class="pods-grid">
      {''.join(pod_cards)}
    </section>

    <section class="card">
      <h2>Daily Forward Ledger (Recent 30 US Sessions)</h2>
      <div class="tbl-wrap">
        <table class="mono">
          <thead>
            <tr><th>Date</th><th>NAV</th><th>Fund Day%</th><th>SPY Day%</th><th>Drawdown</th><th>Gross Exp</th><th>Regime</th><th>CIO Risk</th></tr>
          </thead>
          <tbody>{hist_rows}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>Immutable Rebalance &amp; Trade Audit Log ({float(cfg.get("cost_bps_per_side", 8.0)):.1f}bp/side simulated cost)</h2>
      <div class="tbl-wrap">
        <table class="mono">
          <thead>
            <tr><th>Date</th><th>Symbol</th><th>Action</th><th>Weight Change</th><th>Notional</th><th>Est. Cost</th><th>Close Px</th><th>Trigger</th></tr>
          </thead>
          <tbody>{trade_rows}</tbody>
        </table>
      </div>
    </section>

    <footer class="mono">
      <span>SHA-256 Lock ({_esc(cfg.get("version", "v1.2"))}): {_esc(hashes_str)}</span>
      <span>8bp/side (kr_event/IBKR) · BIL 15% US Div Tax · QQQ/XLK ~1.0–1.5%p/yr Selection Bias Note · Research Only</span>
    </footer>
  </div>
</body>
</html>
"""
    (out_dir / "index.html").write_text(page_html, encoding="utf-8")
    (out_dir / "fund_data.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    return out_dir / "index.html"
