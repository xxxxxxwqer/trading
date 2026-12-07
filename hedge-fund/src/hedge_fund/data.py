"""Daily bar loader for the virtual fund (pure stdlib, Yahoo Finance v8 chart API).

Returns total-return adjusted OHLC per symbol: open/high/low are scaled by (adjclose / close),
so close-to-close and close-to-open ratios inside ONE fetch include dividends.
The engine only ever uses ratios computed inside the same fetch, so later Yahoo
re-adjustments never corrupt the stored ledger.
"""

from __future__ import annotations

import datetime as dt
import json
import time
import urllib.request
from typing import Dict, List, Optional
try:
    from zoneinfo import ZoneInfo
    _ET_ZONE = ZoneInfo("America/New_York")
except Exception:
    _ET_ZONE = None


def _to_et(utc_dt: dt.datetime) -> dt.datetime:
    """Convert UTC datetime to America/New_York (uses system/tzdata ZoneInfo, with exact US DST fallback on Windows)."""
    if _ET_ZONE is not None:
        return utc_dt.astimezone(_ET_ZONE)
    # Exact US DST rule since 2007: 2nd Sunday of March 07:00 UTC -> 1st Sunday of November 06:00 UTC
    y = utc_dt.year
    mar1 = dt.datetime(y, 3, 1, 7, 0, tzinfo=dt.timezone.utc)
    dst_start = mar1 + dt.timedelta(days=(6 - mar1.weekday()) % 7 + 7)
    nov1 = dt.datetime(y, 11, 1, 6, 0, tzinfo=dt.timezone.utc)
    dst_end = nov1 + dt.timedelta(days=(6 - nov1.weekday()) % 7)
    offset = -4 if (dst_start <= utc_dt < dst_end) else -5
    return utc_dt.astimezone(dt.timezone(dt.timedelta(hours=offset)))

Bar = Dict[str, float]  # {"o","h","l","c","raw_c"}
BarsBySymbol = Dict[str, Dict[str, Bar]]  # sym -> date -> bar

HOSTS = ("query1.finance.yahoo.com", "query2.finance.yahoo.com")


def fetch_symbol(sym: str, range_str: str = "2y", retries: int = 3) -> Dict[str, Bar]:
    last_err: Optional[Exception] = None
    for attempt in range(retries):
        host = HOSTS[attempt % len(HOSTS)]
        url = f"https://{host}/v8/finance/chart/{sym}?range={range_str}&interval=1d&events=div,split"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            res = (payload.get("chart") or {}).get("result") or []
            if not res:
                raise RuntimeError(f"empty chart result for {sym}")
            r0 = res[0]
            ts_list = r0.get("timestamp") or []
            q = ((r0.get("indicators") or {}).get("quote") or [{}])[0]
            adj = (((r0.get("indicators") or {}).get("adjclose") or [{}])[0]).get("adjclose") or []
            out: Dict[str, Bar] = {}
            for i, ts in enumerate(ts_list):
                c = (q.get("close") or [None] * len(ts_list))[i]
                if c is None or c <= 0:
                    continue
                a = adj[i] if i < len(adj) and adj[i] else c
                fac = float(a) / float(c)
                o = (q.get("open") or [None] * len(ts_list))[i] or c
                h = (q.get("high") or [None] * len(ts_list))[i] or max(o, c)
                lo = (q.get("low") or [None] * len(ts_list))[i] or min(o, c)
                d = _to_et(dt.datetime.fromtimestamp(ts, dt.timezone.utc)).strftime("%Y-%m-%d")
                out[d] = {
                    "o": float(o) * fac,
                    "h": float(h) * fac,
                    "l": float(lo) * fac,
                    "c": float(a),
                    "raw_c": float(c),
                }
            if len(out) < 100:
                raise RuntimeError(f"too few bars for {sym}: {len(out)}")
            return out
        except Exception as exc:  # network / rate-limit / parse
            last_err = exc
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {sym}: {last_err}")


def drop_incomplete_today(bars: BarsBySymbol, now_utc: Optional[dt.datetime] = None) -> BarsBySymbol:
    """Remove today's bar if the US session has not closed yet (avoid using an in-progress candle)."""
    now_et = _to_et(now_utc or dt.datetime.now(dt.timezone.utc))
    today = now_et.strftime("%Y-%m-%d")
    session_done = (now_et.hour, now_et.minute) >= (16, 20)
    if session_done:
        return bars
    return {s: {d: b for d, b in m.items() if d != today} for s, m in bars.items()}


def fetch_universe(symbols: List[str]) -> BarsBySymbol:
    return drop_incomplete_today({s: fetch_symbol(s) for s in symbols})
