"""Alpaca Market Data v2 (historical bars only; this module never touches trading endpoints).

Free (Basic) plan facts (docs.alpaca.markets, 2026):
- default feed is IEX: a single exchange, only a few % of consolidated volume.
  Prices are fine for liquid ETFs, but VOLUME and VWAP are NOT the consolidated numbers.
- SIP (consolidated) history is queryable without subscription only if `end` is >= 15 min old.
Keys: set ALPACA_API_KEY_ID and ALPACA_API_SECRET_KEY (free account). Never commit them.
"""
from __future__ import annotations

import os
import time

import pandas as pd

from .base import DataSource

_TF = {"1min": "1Min", "5min": "5Min", "15min": "15Min", "30min": "30Min", "60min": "1Hour"}
URL = "https://data.alpaca.markets/v2/stocks/{symbol}/bars"


class AlpacaSource(DataSource):
    name = "alpaca"

    def __init__(self, feed: str = "iex", adjustment: str = "all", **kw):
        super().__init__(**{k: v for k, v in kw.items() if k == "cache_dir"})
        self.feed = feed
        self.adjustment = adjustment
        self.key = os.environ.get("ALPACA_API_KEY_ID")
        self.secret = os.environ.get("ALPACA_API_SECRET_KEY")

    def _fetch(self, symbol, start, end, interval):
        import requests

        if not (self.key and self.secret):
            raise RuntimeError("set ALPACA_API_KEY_ID / ALPACA_API_SECRET_KEY (free Alpaca account) first")
        headers = {"APCA-API-KEY-ID": self.key, "APCA-API-SECRET-KEY": self.secret}
        params = {"timeframe": _TF.get(interval, interval), "start": start.tz_localize("America/New_York").isoformat()
                  if start.tz is None else start.isoformat(),
                  "end": (end + pd.Timedelta(days=1)).tz_localize("America/New_York").isoformat()
                  if end.tz is None else end.isoformat(),
                  "limit": 10_000, "feed": self.feed, "adjustment": self.adjustment}
        rows, token = [], None
        while True:
            if token:
                params["page_token"] = token
            r = requests.get(URL.format(symbol=symbol), headers=headers, params=params, timeout=30)
            if r.status_code == 429:  # rate limited: back off
                time.sleep(3)
                continue
            r.raise_for_status()
            js = r.json()
            rows += js.get("bars") or []
            token = js.get("next_page_token")
            if not token:
                break
        if not rows:
            raise RuntimeError(f"Alpaca returned no bars for {symbol}")
        df = pd.DataFrame(rows).rename(columns={"t": "ts", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})
        df.index = pd.to_datetime(df.pop("ts"), utc=True)
        return df[["open", "high", "low", "close", "volume"]]
