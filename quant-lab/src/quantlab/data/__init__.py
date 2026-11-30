"""Data layer: every source returns the same canonical bar format.

Canonical format (see `validate_bars`):
- index: tz-aware DatetimeIndex in America/New_York, labelled by bar START time
- columns: open, high, low, close, volume (floats)
- regular trading hours only (09:30 <= t < 16:00), sorted, no duplicates
"""
from .base import DataSource, validate_bars, load_many
from .calendar import filter_rth, session_dates, session_bar_number, is_last_bar_of_session, resample_bars
from .synthetic import SyntheticSource
from .local import LocalFileSource

__all__ = [
    "DataSource", "validate_bars", "load_many", "filter_rth", "session_dates",
    "session_bar_number", "is_last_bar_of_session", "resample_bars",
    "SyntheticSource", "LocalFileSource", "get_source",
]


def get_source(name: str, **kwargs) -> DataSource:
    """Factory used by the CLI/agent: 'synthetic', 'yahoo', 'alpaca', 'local'."""
    name = name.lower()
    if name == "synthetic":
        return SyntheticSource(**kwargs)
    if name == "local":
        return LocalFileSource(**kwargs)
    if name == "yahoo":
        from .yahoo import YahooSource
        return YahooSource(**kwargs)
    if name == "alpaca":
        from .alpaca import AlpacaSource
        return AlpacaSource(**kwargs)
    raise ValueError(f"unknown data source: {name}")
