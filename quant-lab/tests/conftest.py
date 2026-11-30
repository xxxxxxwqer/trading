import warnings

import pandas as pd
import pytest

from quantlab.data import SyntheticSource

warnings.simplefilter("ignore", FutureWarning)


@pytest.fixture(scope="session")
def bars_60d():
    return SyntheticSource(seed=3).fetch("SPY", "2023-01-02", "2023-03-31")


@pytest.fixture(scope="session")
def bars_momentum():
    """~2 years with a planted end-of-day momentum effect."""
    return SyntheticSource(seed=5, momentum_beta=0.5).fetch("SPY", "2022-01-03", "2023-12-29")


@pytest.fixture(scope="session")
def bars_null():
    return SyntheticSource(seed=9, momentum_beta=0.0).fetch("SPY", "2022-01-03", "2023-12-29")


def truncate(df: pd.DataFrame, frac: float = 0.6) -> pd.DataFrame:
    return df.iloc[: int(len(df) * frac)]
