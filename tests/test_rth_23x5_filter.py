"""Unit tests verifying Nasdaq/NYSE 23/5 overnight & extended-hours RTH protection in AlpacaDataClient."""

from __future__ import annotations

import json

from arena.agents.base import compute_strategy_hashes
from arena.config import STATE_DIR
from arena.data.alpaca_client import (
    AlpacaDataClient,
    compute_indicators_from_bars,
    et_wall_to_utc,
    format_iso_utc,
    is_rth_bar_timestamp,
)


def test_is_rth_bar_timestamp_blocks_23x5_night_pre_after_and_early_close():
    # Exact Nasdaq 23/5 launch moment: Sunday 2026-12-06 21:00 ET -> MUST be False
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 6, 21, 0)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 6, 23, 30)))

    # Monday 2026-12-07: overnight, pre-market, RTH, after-hours, maintenance, night
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 2, 30)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 4, 0)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 9, 0)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 9, 29)))

    assert is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 9, 30)))
    assert is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 12, 0)))
    assert is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 15, 30)))
    assert is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 15, 59)))

    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 16, 0)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 19, 30)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 20, 30)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 12, 7, 21, 0)))

    # Early close (Black Friday 2026-11-27 closes at 13:00 ET)
    assert is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 11, 27, 12, 30)))
    assert not is_rth_bar_timestamp(format_iso_utc(et_wall_to_utc(2026, 11, 27, 13, 0)))


def test_fetch_bars_up_to_filters_non_rth_bars_and_preserves_orb_and_prev_close():
    client = AlpacaDataClient(api_key="test_key", secret_key="test_secret")

    # Feed a mix of prior-day RTH + prior-day after-hours + Sunday night 23/5 + pre-market + today RTH
    raw_items = [
        {"t": format_iso_utc(et_wall_to_utc(2026, 12, 4, 15, 30)), "o": 725.0, "h": 727.0, "l": 724.5, "c": 726.33, "v": 1000},
        {"t": format_iso_utc(et_wall_to_utc(2026, 12, 4, 16, 30)), "o": 726.0, "h": 740.0, "l": 710.0, "c": 715.00, "v": 50},
        {"t": format_iso_utc(et_wall_to_utc(2026, 12, 6, 21, 0)),  "o": 715.0, "h": 750.0, "l": 700.0, "c": 705.00, "v": 20},
        {"t": format_iso_utc(et_wall_to_utc(2026, 12, 7, 8, 30)),  "o": 705.0, "h": 745.0, "l": 702.0, "c": 720.00, "v": 80},
        {"t": format_iso_utc(et_wall_to_utc(2026, 12, 7, 9, 30)),  "o": 727.0, "h": 730.0, "l": 726.0, "c": 729.00, "v": 5000},
        {"t": format_iso_utc(et_wall_to_utc(2026, 12, 7, 10, 0)),  "o": 729.0, "h": 732.0, "l": 728.5, "c": 731.50, "v": 4200},
    ]
    client._get_json = lambda base_url, path, params=None: {"bars": {"SPY": raw_items}}  # type: ignore[method-assign]

    cutoff = format_iso_utc(et_wall_to_utc(2026, 12, 7, 10, 30))
    bars_map = client.fetch_bars_up_to(["SPY"], cutoff, lookback_days=5, timeframe="30Min")
    spy_bars = bars_map["SPY"]
    # Strictly only the 3 RTH bars survive (Fri 15:30, Mon 09:30, Mon 10:00)
    assert len(spy_bars) == 3

    ind = compute_indicators_from_bars("SPY", spy_bars, spy_bars, "2026-12-07")
    assert ind.prev_close == 726.33        # NOT polluted by Fri 16:30 after-hours 715.00
    assert ind.opening_range_high == 730.0 # NOT polluted by Sun 21:00 night 750.0 or Mon 08:30 pre-market 745.0
    assert ind.opening_range_low == 726.0


def test_get_clock_guards_against_overnight_is_open_true():
    client = AlpacaDataClient(api_key="test_key", secret_key="test_secret")

    # Simulate Alpaca ever returning is_open=True during Sunday 21:15 ET 23/5 night session
    sun_night = format_iso_utc(et_wall_to_utc(2026, 12, 6, 21, 15))
    client._get_json = lambda base_url, path, params=None: {  # type: ignore[method-assign]
        "timestamp": sun_night,
        "is_open": True,
        "next_open": format_iso_utc(et_wall_to_utc(2026, 12, 7, 9, 30)),
        "next_close": format_iso_utc(et_wall_to_utc(2026, 12, 7, 16, 0)),
    }
    clk = client.get_clock()
    assert clk["is_open"] is False

    # Normal RTH Monday 10:15 ET remains True
    mon_rth = format_iso_utc(et_wall_to_utc(2026, 12, 7, 10, 15))
    client._get_json = lambda base_url, path, params=None: {  # type: ignore[method-assign]
        "timestamp": mon_rth,
        "is_open": True,
        "next_open": format_iso_utc(et_wall_to_utc(2026, 12, 8, 9, 30)),
        "next_close": format_iso_utc(et_wall_to_utc(2026, 12, 7, 16, 0)),
    }
    clk2 = client.get_clock()
    assert clk2["is_open"] is True


def test_all_18_locked_strategy_hashes_remain_identical():
    comp = json.loads((STATE_DIR / "competition_state.json").read_text(encoding="utf-8"))
    saved = comp["strategy_hashes"]
    current = compute_strategy_hashes()
    assert len(saved) == 18
    for fname, h in saved.items():
        assert current.get(fname) == h, f"Locked hash changed for {fname}!"
