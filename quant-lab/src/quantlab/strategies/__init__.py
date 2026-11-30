from .base import Strategy
from .events import FOMCDrift, TurnOfMonth
from .intraday_momentum import IntradayMomentum, RegimeFilteredMomentum
from .noise_area import NoiseAreaMomentum
from .orb import OpeningRangeBreakout
from .pairs_kalman import KalmanPairs
from .tsmom import TimeSeriesMomentum

REGISTRY = {
    "intraday_momentum": IntradayMomentum,
    "intraday_momentum_hmm": RegimeFilteredMomentum,
    "noise_area": NoiseAreaMomentum,
    "orb": OpeningRangeBreakout,
    "pairs_kalman": KalmanPairs,
    "tsmom": TimeSeriesMomentum,
    "turn_of_month": TurnOfMonth,
    "fomc_drift": FOMCDrift,
}

__all__ = ["Strategy", "REGISTRY", "IntradayMomentum", "RegimeFilteredMomentum", "NoiseAreaMomentum",
           "OpeningRangeBreakout", "KalmanPairs", "TimeSeriesMomentum", "TurnOfMonth", "FOMCDrift"]
