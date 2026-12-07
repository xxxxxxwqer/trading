"""Build real multi-asset historical OHLCV + Automated Pod/CIO Replay Bundle for Replay Studio.

Fetches real Yahoo Finance daily OHLCV for FX Majors & Futures (reusing cached US ETFs when available),
runs strict D-1 zero-look-ahead backtests for:
  1. pod_etf_vol_parity   (US ETF Core: EWMA 1/sigma across SPY/QQQ/TLT/GLD/XLK + AA6 stress throttle)
  2. pod_risk_parity_3    (Defensive Core: SPY/TLT/GLD 8% vol-targeted risk parity)
  3. pod_fx_futures_trend (FX & Futures Satellite: Long/Short 60d TSMOM + 20d Donchian across EURUSD/USDJPY/GBPUSD/ES/NQ/GC)
  4. cio_multi_pod        (Unified Automated Hedge Fund CIO: 70% Core + 30% Satellite + Drawdown Throttle)

Outputs a zero-CORS `data/replay_bundle.js` defining `window.REPLAY_BUNDLE` so `index.html` works both
via direct file:// double-click and local HTTP serving.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import statistics
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "raw_cache"
VENDOR_DIR = BASE_DIR / "vendor"
DATA_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)
VENDOR_DIR.mkdir(parents=True, exist_ok=True)

EXISTING_ETF_CACHE = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)

ASSETS: List[Dict[str, Any]] = [
    # US ETF Core
    {"id": "SPY", "yahoo": "SPY", "name": "S&P 500 ETF", "cls": "ETF", "spread_bps": 2.0, "slip_bps": 2.0, "digits": 2},
    {"id": "QQQ", "yahoo": "QQQ", "name": "Nasdaq 100 ETF", "cls": "ETF", "spread_bps": 2.0, "slip_bps": 2.0, "digits": 2},
    {"id": "TLT", "yahoo": "TLT", "name": "20Y+ US Treasury ETF", "cls": "ETF", "spread_bps": 2.0, "slip_bps": 2.0, "digits": 2},
    {"id": "GLD", "yahoo": "GLD", "name": "SPDR Gold ETF", "cls": "ETF", "spread_bps": 2.0, "slip_bps": 2.0, "digits": 2},
    {"id": "XLK", "yahoo": "XLK", "name": "Tech Sector ETF", "cls": "ETF", "spread_bps": 3.0, "slip_bps": 2.0, "digits": 2},
    {"id": "UUP", "yahoo": "UUP", "name": "US Dollar Index ETF", "cls": "ETF", "spread_bps": 3.0, "slip_bps": 2.0, "digits": 2},
    # FX Majors
    {"id": "EURUSD", "yahoo": "EURUSD=X", "name": "EUR / USD Spot FX", "cls": "FX", "spread_bps": 1.5, "slip_bps": 1.5, "digits": 5},
    {"id": "USDJPY", "yahoo": "USDJPY=X", "name": "USD / JPY Spot FX", "cls": "FX", "spread_bps": 1.5, "slip_bps": 1.5, "digits": 3},
    {"id": "GBPUSD", "yahoo": "GBPUSD=X", "name": "GBP / USD Spot FX", "cls": "FX", "spread_bps": 2.0, "slip_bps": 1.5, "digits": 5},
    # US Futures
    {"id": "ES", "yahoo": "ES=F", "name": "E-mini S&P 500 Futures", "cls": "FUT", "spread_bps": 1.0, "slip_bps": 1.5, "digits": 2},
    {"id": "NQ", "yahoo": "NQ=F", "name": "E-mini Nasdaq 100 Futures", "cls": "FUT", "spread_bps": 1.5, "slip_bps": 2.0, "digits": 2},
    {"id": "GC", "yahoo": "GC=F", "name": "COMEX Gold Futures", "cls": "FUT", "spread_bps": 2.0, "slip_bps": 2.0, "digits": 2},
]

PERIOD1 = 1072915200  # 2004-01-01 UTC
PERIOD2 = 1796601600  # 2026-12-07 UTC
START_REPLAY_DATE = "2005-01-03"


def fetch_lightweight_charts_vendor() -> bool:
    """Download TradingView Lightweight Charts standalone bundle locally for 100% offline rendering."""
    target = VENDOR_DIR / "lightweight-charts.standalone.production.js"
    if target.exists() and target.stat().st_size > 50_000:
        print(f"  [vendor] Lightweight Charts cached ({target.stat().st_size:,} bytes)")
        return True
    urls = [
        "https://unpkg.com/lightweight-charts@4.2.3/dist/lightweight-charts.standalone.production.js",
        "https://cdn.jsdelivr.net/npm/lightweight-charts@4.2.3/dist/lightweight-charts.standalone.production.js",
    ]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read()
            if len(raw) > 50_000:
                target.write_bytes(raw)
                print(f"  [vendor] Downloaded Lightweight Charts ({len(raw):,} bytes) from {url}")
                return True
        except Exception as exc:
            print(f"  [vendor] Warning {url}: {exc}")
    return False


def fetch_yahoo_asset(meta: Dict[str, Any]) -> List[Dict[str, Any]]:
    aid = meta["id"]
    ysym = meta["yahoo"]
    digits = meta["digits"]
    local_cache = CACHE_DIR / f"{aid}.json"

    # Reuse existing verified ETF cache from our 1993-2026 study if available
    if meta["cls"] == "ETF":
        src_etf = EXISTING_ETF_CACHE / f"{aid}.json"
        if src_etf.exists():
            rows = json.loads(src_etf.read_text(encoding="utf-8"))
            filt = [
                {
                    "t": r["d"],
                    "o": round(float(r["o"]), digits),
                    "h": round(float(r["h"]), digits),
                    "l": round(float(r["l"]), digits),
                    "c": round(float(r["c"]), digits),
                }
                for r in rows
                if r["d"] >= "2004-01-01" and float(r["c"]) > 0
            ]
            local_cache.write_text(json.dumps(filt), encoding="utf-8")
            print(f"  {aid:7s} ({meta['cls']:3s}): {len(filt):5d} bars ({filt[0]['t']} .. {filt[-1]['t']}) [reused ETF cache]")
            return filt

    if local_cache.exists():
        rows = json.loads(local_cache.read_text(encoding="utf-8"))
        if rows and rows[-1]["t"] >= "2026-12-01":
            print(f"  {aid:7s} ({meta['cls']:3s}): {len(rows):5d} bars ({rows[0]['t']} .. {rows[-1]['t']}) [cached]")
            return rows

    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ysym}"
        f"?period1={PERIOD1}&period2={PERIOD2}&interval=1d&events=div,split"
    )
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            res = (payload.get("chart") or {}).get("result") or []
            if not res:
                raise RuntimeError("empty chart result")
            r0 = res[0]
            ts_list = r0.get("timestamp") or []
            q = ((r0.get("indicators") or {}).get("quote") or [{}])[0]
            adj_list = (((r0.get("indicators") or {}).get("adjclose") or [{}])[0]).get("adjclose") or []
            opens, highs, lows, closes = q.get("open") or [], q.get("high") or [], q.get("low") or [], q.get("close") or []

            by_date: Dict[str, Dict[str, Any]] = {}
            for i, ts in enumerate(ts_list):
                if i >= len(closes) or closes[i] is None:
                    continue
                c_raw = float(closes[i])
                if c_raw <= 0:
                    continue
                adj = float(adj_list[i]) if (i < len(adj_list) and adj_list[i] is not None and float(adj_list[i]) > 0) else c_raw
                fac = adj / c_raw if meta["cls"] == "ETF" else 1.0
                o_raw = float(opens[i]) if (i < len(opens) and opens[i] is not None and float(opens[i]) > 0) else c_raw
                h_raw = float(highs[i]) if (i < len(highs) and highs[i] is not None and float(highs[i]) > 0) else max(o_raw, c_raw)
                l_raw = float(lows[i]) if (i < len(lows) and lows[i] is not None and float(lows[i]) > 0) else min(o_raw, c_raw)

                # Filter obvious Yahoo FX/Futures corrupted single-bar spikes (> 35% daily bar distortion)
                if h_raw > max(o_raw, c_raw) * 1.35:
                    h_raw = max(o_raw, c_raw)
                if l_raw < min(o_raw, c_raw) * 0.65:
                    l_raw = min(o_raw, c_raw)

                o_v = round(o_raw * fac, digits)
                c_v = round(c_raw * fac, digits)
                h_v = round(max(h_raw * fac, o_v, c_v), digits)
                l_v = round(min(l_raw * fac, o_v, c_v), digits)
                d_str = (dt.datetime.fromtimestamp(ts, dt.timezone.utc) - dt.timedelta(hours=5)).strftime("%Y-%m-%d")
                by_date[d_str] = {"t": d_str, "o": o_v, "h": h_v, "l": l_v, "c": c_v}

            rows = [by_date[k] for k in sorted(by_date.keys())]
            local_cache.write_text(json.dumps(rows), encoding="utf-8")
            print(f"  {aid:7s} ({meta['cls']:3s}): {len(rows):5d} bars ({rows[0]['t']} .. {rows[-1]['t']}) [fetched]")
            return rows
        except Exception as exc:
            print(f"  [retry {attempt+1}] {aid} ({ysym}): {exc}")
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {aid} ({ysym})")


def build_aligned_panel(bars_by_id: Dict[str, List[Dict[str, Any]]]) -> Tuple[List[str], Dict[str, Dict[str, List[Optional[float]]]]]:
    """Align all assets on SPY's US trading calendar (2004-01-02 .. 2026-12-04) with forward-fill for holiday mismatches."""
    dates = [b["t"] for b in bars_by_id["SPY"]]
    T = len(dates)
    panel: Dict[str, Dict[str, List[Optional[float]]]] = {}
    for aid, rows in bars_by_id.items():
        m = {r["t"]: r for r in rows}
        oa, ha, la, ca = [None] * T, [None] * T, [None] * T, [None] * T
        last_c: Optional[float] = None
        for i, d in enumerate(dates):
            r = m.get(d)
            if r is not None and r["c"] > 0:
                oa[i], ha[i], la[i], ca[i] = r["o"], r["h"], r["l"], r["c"]
                last_c = r["c"]
            elif last_c is not None:
                oa[i] = ha[i] = la[i] = ca[i] = last_c
        panel[aid] = {"o": oa, "h": ha, "l": la, "c": ca}
    return dates, panel


def precompute_indicators(dates: List[str], panel: Dict[str, Dict[str, List[Optional[float]]]]) -> Dict[str, Any]:
    """Strictly D-1 causal indicators indexed by day t (computed ONLY from bars <= t-1)."""
    T = len(dates)
    ind: Dict[str, Dict[str, List[Optional[float]]]] = {}
    alpha = 1.0 / 61.0
    decay = 1.0 - alpha

    for aid, p in panel.items():
        ca, ha, la = p["c"], p["h"], p["l"]
        ew60: List[Optional[float]] = [None] * T
        rv20: List[Optional[float]] = [None] * T
        rv60: List[Optional[float]] = [None] * T
        r60: List[Optional[float]] = [None] * T
        s50: List[Optional[float]] = [None] * T
        hi20: List[Optional[float]] = [None] * T
        lo20: List[Optional[float]] = [None] * T
        atr14: List[Optional[float]] = [None] * T
        lr: List[Optional[float]] = [None] * T

        for k in range(1, T):
            if ca[k] and ca[k - 1] and ca[k - 1] > 0:
                lr[k] = math.log(ca[k] / ca[k - 1])

        ew_num = 0.0
        ew_den = 0.0
        ew_cnt = 0
        trs: List[Optional[float]] = [None] * T
        for k in range(1, T):
            if ha[k] and la[k] and ca[k - 1]:
                trs[k] = max(ha[k] - la[k], abs(ha[k] - ca[k - 1]), abs(la[k] - ca[k - 1]))

        for t in range(1, T):
            k = t - 1
            ck = ca[k]
            if ck is None:
                continue
            if k >= 1 and ca[k - 1]:
                ret_k = (ck / ca[k - 1]) - 1.0
                ew_num = decay * ew_num + ret_k * ret_k
                ew_den = decay * ew_den + 1.0
                ew_cnt += 1
                if ew_cnt >= 20 and ew_den > 0 and (ew_num / ew_den) > 1e-12:
                    ew60[t] = math.sqrt(261.0 * (ew_num / ew_den))
            if k >= 60 and ca[k - 60]:
                r60[t] = (ck / ca[k - 60]) - 1.0
            if k >= 49 and ca[k - 49] is not None:
                s50[t] = sum(ca[k - 49 : k + 1]) / 50.0  # type: ignore[arg-type]
            if k >= 19 and ha[k - 19] is not None and la[k - 19] is not None:
                hi20[t] = max(ha[k - 19 : k + 1])  # type: ignore[type-var]
                lo20[t] = min(la[k - 19 : k + 1])  # type: ignore[type-var]
            if k >= 20 and lr[k - 19] is not None:
                wl = lr[k - 19 : k + 1]
                ml = sum(wl) / 20.0  # type: ignore[arg-type]
                rv20[t] = math.sqrt(252.0 * sum((x - ml) ** 2 for x in wl) / 19.0)  # type: ignore[operator]
            if k >= 60 and lr[k - 59] is not None:
                wl60 = lr[k - 59 : k + 1]
                ml60 = sum(wl60) / 60.0  # type: ignore[arg-type]
                rv60[t] = math.sqrt(252.0 * sum((x - ml60) ** 2 for x in wl60) / 59.0)  # type: ignore[operator]
            if k >= 14 and trs[k - 13] is not None:
                atr14[t] = sum(trs[k - 13 : k + 1]) / 14.0  # type: ignore[arg-type]

        ind[aid] = {
            "ew60": ew60,
            "rv20": rv20,
            "rv60": rv60,
            "r60": r60,
            "s50": s50,
            "hi20": hi20,
            "lo20": lo20,
            "atr14": atr14,
        }
    return ind


def spy_regime(panel: Dict, ind: Dict, t: int) -> str:
    rv20 = ind["SPY"]["rv20"][t]
    rv60 = ind["SPY"]["rv60"][t]
    s50 = ind["SPY"]["s50"][t]
    cp = panel["SPY"]["c"][t - 1]
    if rv20 is None:
        return "MID_NEUTRAL"
    ratio = (rv20 / rv60) if (rv60 and rv60 > 1e-6) else None
    below50 = bool(cp and s50 and cp < s50)
    if rv20 >= 0.28 or (ratio is not None and ratio >= 1.50) or (below50 and rv20 >= 0.22):
        return "HIGH_STRESS"
    if not below50 and rv20 < 0.20 and (ratio is None or ratio < 1.30):
        return "CALM_UP"
    return "MID_NEUTRAL"


def simulate_pods(
    dates: List[str],
    panel: Dict[str, Dict[str, List[Optional[float]]]],
    ind: Dict[str, Any],
) -> Dict[str, Any]:
    """Simulate 3 distinct Pods + 1 Combined CIO Multi-Pod Fund with strict D-1 signals & per-asset trade markers."""
    t_start = next(i for i, d in enumerate(dates) if d >= START_REPLAY_DATE)
    T = len(dates)
    cost_map = {a["id"]: (a["spread_bps"] + a["slip_bps"]) * 1e-4 for a in ASSETS}

    def run_pod(pod_id: str, target_fn) -> Dict[str, Any]:
        eq = 10_000.0
        peak = 10_000.0
        mdd = 0.0
        held_w: Dict[str, float] = {}
        mem: Dict[str, Any] = {}
        total_to = 0.0
        eq_series: List[float] = []
        dd_series: List[float] = []
        gross_series: List[float] = []
        regime_series: List[str] = []
        daily_rets: List[float] = []
        # Compact trade log & per-asset markers
        trades: List[Dict[str, Any]] = []
        markers_by_asset: Dict[str, List[Dict[str, Any]]] = {a["id"]: [] for a in ASSETS}
        weights_snapshots: Dict[str, Dict[str, float]] = {}

        for t in range(t_start, T):
            d = dates[t]
            reg = spy_regime(panel, ind, t)

            # 1. Overnight gap return on carried weights (Close[t-1] -> Open[t])
            gap_r = 0.0
            drifted_open: Dict[str, float] = {}
            for s, w in held_w.items():
                c0, o1 = panel[s]["c"][t - 1], panel[s]["o"][t]
                if c0 and o1 and c0 > 0:
                    rg = (o1 / c0) - 1.0
                    gap_r += w * rg
                    drifted_open[s] = w * (1.0 + rg) if w >= 0 else w * (1.0 - rg)
                else:
                    drifted_open[s] = w
            denom_open = max(1e-6, 1.0 + gap_r)
            cur_w = {s: v / denom_open for s, v in drifted_open.items() if abs(v) > 1e-6}

            # 2. D-1 decision at Open[t]
            tgt, note = target_fn(t, t - t_start, reg, cur_w, mem)
            if tgt is None:
                new_w = dict(cur_w)
                day_cost = 0.0
                traded_notional = 0.0
            else:
                all_s = sorted(set(cur_w.keys()) | set(tgt.keys()))
                day_cost = 0.0
                traded_notional = 0.0
                for s in all_s:
                    w0 = cur_w.get(s, 0.0)
                    w1 = tgt.get(s, 0.0)
                    dw = w1 - w0
                    if abs(dw) > 0.015:
                        traded_notional += abs(dw)
                        day_cost += abs(dw) * cost_map.get(s, 5e-4)
                        px = panel[s]["o"][t] or panel[s]["c"][t] or 0.0
                        # Record concise marker on meaningful position transitions OR major stress/rebalance shifts (>= 6%)
                        is_entry = (abs(w0) < 0.01 and abs(w1) >= 0.02) or (w0 * w1 < 0)
                        is_exit = abs(w0) >= 0.02 and abs(w1) < 0.01
                        is_major_shift = (not is_entry) and (not is_exit) and abs(dw) >= 0.06
                        if is_entry or is_exit or is_major_shift:
                            if is_entry:
                                act = "LONG" if w1 > 0 else "SHORT"
                            elif is_exit:
                                act = "EXIT"
                            else:
                                act = "ADD" if dw > 0 else "TRIM"
                            markers_by_asset[s].append(
                                {
                                    "t": d,
                                    "a": act,
                                    "p": round(px, 5),
                                    "w": round(w1 * 100.0, 1),
                                    "r": note,
                                }
                            )
                            trades.append(
                                {
                                    "t": d,
                                    "sym": s,
                                    "act": act,
                                    "px": round(px, 5),
                                    "w": round(w1 * 100.0, 1),
                                    "note": note,
                                }
                            )
                new_w = {s: v for s, v in tgt.items() if abs(v) > 1e-6}

            total_to += traded_notional

            # 3. Intraday Open[t] -> Close[t] return
            intra_r = 0.0
            end_raw: Dict[str, float] = {}
            for s, w in new_w.items():
                o1, c1 = panel[s]["o"][t], panel[s]["c"][t]
                if o1 and c1 and o1 > 0:
                    ri = (c1 / o1) - 1.0
                    intra_r += w * ri
                    end_raw[s] = w * (1.0 + ri) if w >= 0 else w * (1.0 - ri)
                else:
                    end_raw[s] = w

            day_ret = (1.0 + gap_r) * (1.0 + intra_r) - 1.0 - day_cost
            eq *= 1.0 + day_ret
            if eq > peak:
                peak = eq
            dd = (eq / peak) - 1.0
            if dd < mdd:
                mdd = dd

            denom_end = max(1e-6, 1.0 + intra_r)
            held_w = {s: v / denom_end for s, v in end_raw.items() if abs(v) > 1e-6}

            eq_series.append(round(eq, 2))
            dd_series.append(round(dd * 100.0, 2))
            gross_series.append(round(sum(abs(v) for v in held_w.values()) * 100.0, 1))
            regime_series.append(reg)
            daily_rets.append(day_ret)

            if (t - t_start) % 5 == 0 or t == T - 1:
                weights_snapshots[d] = {s: round(v * 100.0, 1) for s, v in sorted(held_w.items(), key=lambda x: -abs(x[1]))}

        n = len(daily_rets)
        yrs = n / 252.0
        cagr = ((eq / 10_000.0) ** (1.0 / yrs) - 1.0) * 100.0
        sd = statistics.stdev(daily_rets) if n > 1 else 0.0
        sharpe = (statistics.mean(daily_rets) / sd * math.sqrt(252.0)) if sd > 1e-12 else 0.0
        return {
            "id": pod_id,
            "stats": {
                "cagr_pct": round(cagr, 2),
                "total_ret_pct": round(((eq / 10_000.0) - 1.0) * 100.0, 1),
                "end_eq": round(eq, 0),
                "sharpe": round(sharpe, 2),
                "mdd_pct": round(mdd * 100.0, 2),
                "ann_vol_pct": round(sd * math.sqrt(252.0) * 100.0, 2),
                "turnover_x": round(total_to / max(1.0, yrs), 2),
                "trades_count": len(trades),
            },
            "eq": eq_series,
            "dd": dd_series,
            "gross": gross_series,
            "regime": regime_series,
            "weights_snap": weights_snapshots,
            "markers": markers_by_asset,
            "trades": trades,
            "daily_rets": daily_rets,
        }

    # --- Pod 1: ETF Core Vol-Parity (unconstrained multi-asset 1/sigma across SPY/QQQ/TLT/GLD/XLK + AA6 stress throttle)
    def dec_etf_core(t: int, day_i: int, reg: str, cur_w: Dict[str, float], mem: Dict) -> Tuple[Optional[Dict[str, float]], str]:
        prev_r = mem.get("reg")
        flip = prev_r is not None and ((prev_r == "HIGH_STRESS") != (reg == "HIGH_STRESS"))
        if day_i % 5 != 0 and not flip:
            return None, ""
        mem["reg"] = reg
        syms = ["SPY", "TLT", "GLD", "XLK", "QQQ"]
        inv: Dict[str, float] = {}
        for s in syms:
            sig = ind[s]["ew60"][t]
            if sig and sig > 0.02:
                # In HIGH_STRESS cut equity sleeves in half, tilt into TLT/GLD
                mult = 0.45 if (reg == "HIGH_STRESS" and s in ("SPY", "QQQ", "XLK")) else 1.0
                inv[s] = mult / sig
        if not inv:
            return None, ""
        tot = sum(inv.values())
        tgt = {s: min(0.35, (v / tot) * 0.98) for s, v in inv.items()}
        # 5% no-trade band
        out = dict(cur_w)
        for s in list(out.keys()):
            if s not in tgt:
                del out[s]
            elif abs(tgt[s] - out[s]) > 0.05:
                out[s] = tgt[s]
        for s, w in tgt.items():
            if s not in out or abs(w - out[s]) > 0.05:
                out[s] = w
        note = f"REGIME_FLIP->{reg}" if flip else f"VOL_PARITY[{reg}]"
        return out, note

    # --- Pod 2: Defensive Risk Parity 3-Asset (SPY/TLT/GLD 10% target vol)
    def dec_risk_parity(t: int, day_i: int, reg: str, cur_w: Dict[str, float], mem: Dict) -> Tuple[Optional[Dict[str, float]], str]:
        if day_i % 5 != 0:
            return None, ""
        vols, inv = {}, {}
        for s in ("SPY", "TLT", "GLD"):
            rv = ind[s]["rv20"][t]
            if rv and rv > 0.02:
                vols[s] = rv
                inv[s] = 1.0 / rv
        if len(inv) < 3:
            return None, ""
        tot = sum(inv.values())
        base = {s: v / tot for s, v in inv.items()}
        est_v = sum(base[s] * vols[s] for s in base)
        scale = min(1.0, 0.10 / max(est_v, 0.02))
        tgt = {s: round(base[s] * scale, 4) for s in base}
        return tgt, f"RP3_VOL[{round(est_v*100,1)}%]"

    # --- Pod 3: FX & Futures Satellite Trend Follower (Long & Short! Bi-weekly 60d TSMOM + 50d SMA across EURUSD/USDJPY/GBPUSD/ES/NQ/GC)
    def dec_fx_fut_trend(t: int, day_i: int, reg: str, cur_w: Dict[str, float], mem: Dict) -> Tuple[Optional[Dict[str, float]], str]:
        if day_i % 10 != 0:
            return None, ""
        sat_syms = ["EURUSD", "USDJPY", "GBPUSD", "ES", "NQ", "GC"]
        tgt: Dict[str, float] = {}
        n_active = 0
        for s in sat_syms:
            r60 = ind[s]["r60"][t]
            sig = ind[s]["ew60"][t]
            cp = panel[s]["c"][t - 1]
            s50 = ind[s]["s50"][t]
            if r60 is None or sig is None or cp is None or s50 is None or sig < 0.02:
                continue
            # Require trend alignment between 60d return and 50d SMA (both Long and Short allowed in FX/Futures!)
            direction = 0.0
            if r60 > 0.02 and cp > s50:
                direction = 1.0
            elif r60 < -0.02 and cp < s50:
                direction = -1.0
            if direction != 0.0:
                w = direction * min(0.28, (0.12 / sig) / len(sat_syms) * 2.5)
                tgt[s] = w
                n_active += 1
        g = sum(abs(v) for v in tgt.values())
        if g > 1.0:
            tgt = {s: v / g for s, v in tgt.items()}
        out = dict(cur_w)
        for s in list(out.keys()):
            if s not in tgt:
                del out[s]
            elif (out[s] * tgt[s] < 0) or abs(tgt[s] - out[s]) > 0.05:
                out[s] = tgt[s]
        for s, w in tgt.items():
            if s not in out or (out[s] * w < 0) or abs(w - out[s]) > 0.05:
                out[s] = w
        return out, f"FX_FUT_TREND({n_active}/6)"

    p_core = run_pod("pod_etf_vol_parity", dec_etf_core)
    p_rp3 = run_pod("pod_risk_parity_3", dec_risk_parity)
    p_sat = run_pod("pod_fx_futures_trend", dec_fx_fut_trend)

    # --- Master CIO Multi-Pod Portfolio: 45% ETF Vol-Parity + 25% Risk Parity + 30% FX/Futures Trend + DD Throttle!
    cio_eq = 10_000.0
    cio_peak = 10_000.0
    cio_mdd = 0.0
    cio_eq_series: List[float] = []
    cio_dd_series: List[float] = []
    cio_gross_series: List[float] = []
    cio_rets: List[float] = []
    cio_throttle_events = 0

    n_days = len(p_core["daily_rets"])
    for i in range(n_days):
        cur_dd = (cio_eq / cio_peak) - 1.0
        # CIO Drawdown Throttle: cut risk budget to 50% if portfolio DD <= -5%, 25% if <= -10%
        if cur_dd <= -0.10:
            scale = 0.25
            cio_throttle_events += 1
        elif cur_dd <= -0.05:
            scale = 0.50
            cio_throttle_events += 1
        else:
            scale = 1.0
        r_comb = scale * (
            0.45 * p_core["daily_rets"][i]
            + 0.25 * p_rp3["daily_rets"][i]
            + 0.30 * p_sat["daily_rets"][i]
        )
        cio_eq *= 1.0 + r_comb
        if cio_eq > cio_peak:
            cio_peak = cio_eq
        dd = (cio_eq / cio_peak) - 1.0
        if dd < cio_mdd:
            cio_mdd = dd
        cio_eq_series.append(round(cio_eq, 2))
        cio_dd_series.append(round(dd * 100.0, 2))
        cio_gross_series.append(
            round(scale * (0.45 * p_core["gross"][i] + 0.25 * p_rp3["gross"][i] + 0.30 * p_sat["gross"][i]), 1)
        )
        cio_rets.append(r_comb)

    # Compute SPY benchmark curve over exact same dates
    spy_eq_series: List[float] = []
    spy0 = panel["SPY"]["c"][t_start - 1]
    for t in range(t_start, T):
        spy_eq_series.append(round(10_000.0 * (panel["SPY"]["c"][t] / spy0), 2))  # type: ignore[operator]

    yrs = n_days / 252.0
    cio_cagr = ((cio_eq / 10_000.0) ** (1.0 / yrs) - 1.0) * 100.0
    cio_sd = statistics.stdev(cio_rets)
    cio_sr = (statistics.mean(cio_rets) / cio_sd * math.sqrt(252.0)) if cio_sd > 1e-12 else 0.0

    # Combine core + satellite markers for CIO view
    cio_markers: Dict[str, List[Dict[str, Any]]] = {}
    for a in ASSETS:
        aid = a["id"]
        comb = list(p_core["markers"][aid]) + list(p_sat["markers"][aid])
        comb.sort(key=lambda x: x["t"])
        cio_markers[aid] = comb
    cio_trades = sorted(p_core["trades"] + p_sat["trades"], key=lambda x: x["t"])

    # Drop raw daily_rets before JSON export to keep bundle compact
    for obj in (p_core, p_rp3, p_sat):
        del obj["daily_rets"]

    # Build true netted CIO weight snapshots across all 3 pods
    cio_weights_snap: Dict[str, Dict[str, float]] = {}
    replay_dates = dates[t_start:]
    for i, d in enumerate(replay_dates):
        if d in p_core["weights_snap"]:
            cur_dd = cio_dd_series[i] / 100.0
            sc = 0.25 if cur_dd <= -0.10 else (0.50 if cur_dd <= -0.05 else 1.0)
            comb_w: Dict[str, float] = {}
            for bud, snap_map in ((0.45, p_core["weights_snap"]), (0.25, p_rp3["weights_snap"]), (0.30, p_sat["weights_snap"])):
                for sym, w_pct in snap_map.get(d, {}).items():
                    comb_w[sym] = comb_w.get(sym, 0.0) + bud * w_pct * sc
            cio_weights_snap[d] = {
                s: round(v, 1)
                for s, v in sorted(comb_w.items(), key=lambda x: -abs(x[1]))
                if abs(v) >= 0.5
            }

    cio_obj = {
        "id": "cio_multi_pod",
        "stats": {
            "cagr_pct": round(cio_cagr, 2),
            "total_ret_pct": round(((cio_eq / 10_000.0) - 1.0) * 100.0, 1),
            "end_eq": round(cio_eq, 0),
            "sharpe": round(cio_sr, 2),
            "mdd_pct": round(cio_mdd * 100.0, 2),
            "ann_vol_pct": round(cio_sd * math.sqrt(252.0) * 100.0, 2),
            "turnover_x": round(0.45 * p_core["stats"]["turnover_x"] + 0.25 * p_rp3["stats"]["turnover_x"] + 0.30 * p_sat["stats"]["turnover_x"], 2),
            "trades_count": len(cio_trades),
            "throttle_days": cio_throttle_events,
        },
        "eq": cio_eq_series,
        "dd": cio_dd_series,
        "gross": cio_gross_series,
        "regime": p_core["regime"],
        "weights_snap": cio_weights_snap,
        "markers": cio_markers,
        "trades": cio_trades,
    }

    return {
        "dates": dates[t_start:],
        "spy_eq": spy_eq_series,
        "strategies": {
            "cio_multi_pod": {
                "label": "CIO Multi-Pod Fund (70% ETF Core + 30% FX/Fut + DD Throttle)",
                **cio_obj,
            },
            "pod_etf_vol_parity": {
                "label": "Pod 1: US ETF Vol-Parity Core (SPY/QQQ/TLT/GLD/XLK)",
                **p_core,
            },
            "pod_risk_parity_3": {
                "label": "Pod 2: Defensive Risk Parity 3 (SPY/TLT/GLD 10% Vol)",
                **p_rp3,
            },
            "pod_fx_futures_trend": {
                "label": "Pod 3: FX & Futures Trend Satellite (Long/Short 6 Contracts)",
                **p_sat,
            },
        },
    }


def main() -> None:
    t0 = time.time()
    print("1. Fetching TradingView Lightweight Charts vendor library...")
    fetch_lightweight_charts_vendor()

    print("2. Loading / fetching real multi-asset Yahoo daily OHLCV (ETF + FX + Futures)...")
    bars_by_id: Dict[str, List[Dict[str, Any]]] = {}
    for a in ASSETS:
        bars_by_id[a["id"]] = fetch_yahoo_asset(a)

    print("3. Aligning panel & running strict D-1 Multi-Pod + CIO simulations...")
    dates, panel = build_aligned_panel(bars_by_id)
    ind = precompute_indicators(dates, panel)
    sim = simulate_pods(dates, panel, ind)

    # Compact OHLCV arrays per asset aligned to replay dates [t_idx_start..]
    t_start = next(i for i, d in enumerate(dates) if d >= START_REPLAY_DATE)
    compact_bars: Dict[str, List[List[Any]]] = {}
    for a in ASSETS:
        aid = a["id"]
        dig = a["digits"]
        p = panel[aid]
        arr: List[List[Any]] = []
        for t in range(t_start, len(dates)):
            o, h, l, c = p["o"][t], p["h"][t], p["l"][t], p["c"][t]
            if c is None:
                arr.append(None)  # type: ignore[arg-type]
            else:
                arr.append([round(o, dig), round(h, dig), round(l, dig), round(c, dig)])  # type: ignore[arg-type]
        compact_bars[aid] = arr

    bundle = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "assets": ASSETS,
        "dates": sim["dates"],
        "spy_eq": sim["spy_eq"],
        "bars": compact_bars,
        "strategies": sim["strategies"],
    }

    out_js = DATA_DIR / "replay_bundle.js"
    js_text = "window.REPLAY_BUNDLE = " + json.dumps(bundle, separators=(",", ":")) + ";\n"
    out_js.write_text(js_text, encoding="utf-8")

    print(f"\n[DONE] Built {out_js} ({out_js.stat().st_size / 1_048_576:.2f} MB) in {time.time() - t0:.1f}s")
    for sid, s in sim["strategies"].items():
        st = s["stats"]
        print(
            f"  {sid:22s} | $10k->${st['end_eq']:>8,.0f} | CAGR {st['cagr_pct']:+5.2f}% | "
            f"Sharpe {st['sharpe']:+4.2f} | MDD {st['mdd_pct']:6.1f}% | Vol {st['ann_vol_pct']:4.1f}% | "
            f"TO {st['turnover_x']:4.1f}x | Trades {st['trades_count']}"
        )


if __name__ == "__main__":
    main()
