"""Track #2 leveraged-ETF data-quality guard (pure stdlib, outside the SHA-256 locked files).

The locked per-asset guard in `leveraged_engine.validate_leveraged_daily_moves` only halts on absolute
moves (1x 15%, 2x 30%, 3x 45%). An unadjusted 4:3 or 3:2 split on a 3x ETF (-25% / -33%) slips under the
45% limit and books a phantom loss. This guard compares each 2x/3x ETF's close-to-close return with
L x its own underlying's return. Real daily-reset tracking error stays far below the threshold
(2010-2026 Yahoo cache: 99.9th percentile <= 5.2%, worst 11.9% TECL on 2020-03-17), while a split or a
corrupted bar produces a residual of 25%+.

It only runs before `lev-step`, never alters weights or returns, and an operator can acknowledge a
legitimate extreme day with `--ack-letf-residual YYYY-MM-DD`.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Tuple

from .data import BarsBySymbol
from .engine import common_trading_dates

DEFAULT_MAX_LETF_RESIDUAL = 0.15


def letf_pairs(cfg: Dict[str, Any]) -> List[Tuple[str, str, float]]:
    """(leveraged ETF, underlying, leverage) for every 2x/3x product in the Track #2 config."""
    pairs: List[Tuple[str, str, float]] = []
    map2 = cfg.get("etf_2x_map") or {}
    map3 = cfg.get("etf_3x_map") or {}
    set2 = set(map2.values())
    for und, sym in map2.items():
        pairs.append((str(sym), str(und), 2.0))
    for und, sym in map3.items():
        if sym not in set2:  # e.g. GLD -> UGL is a 2x product reused in the 3x map
            pairs.append((str(sym), str(und), 3.0))
    return pairs


def pending_leveraged_dates(
    bars: BarsBySymbol,
    symbols: List[str],
    state: Optional[Dict[str, Any]],
) -> Tuple[List[str], List[str]]:
    """Return (all aligned dates, dates the next lev-step will process) using the engine's own rules."""
    dates = common_trading_dates(bars, symbols)
    if not dates:
        return dates, []
    last = (state or {}).get("last_processed_date")
    if last is None:
        return dates, dates[-1:]
    return dates, [d for d in dates if d > last]


def validate_letf_tracking(
    bars: BarsBySymbol,
    dates_to_check: Iterable[str],
    all_dates: List[str],
    cfg: Dict[str, Any],
    max_residual: float = DEFAULT_MAX_LETF_RESIDUAL,
    acknowledged: Iterable[str] = (),
) -> int:
    """Raise LETF_TRACKING_HALT if |r_letf - L * r_underlying| > max_residual on any date to be processed.

    Returns the number of (date, ETF) pairs checked.
    """
    ack = set(acknowledged)
    index = {d: i for i, d in enumerate(all_dates)}
    checked = 0
    for d in dates_to_check:
        if d in ack:
            continue
        i = index.get(d)
        if i is None or i == 0:
            continue
        d_prev = all_dates[i - 1]
        for letf, und, lev in letf_pairs(cfg):
            try:
                l0, l1 = float(bars[letf][d_prev]["c"]), float(bars[letf][d]["c"])
                u0, u1 = float(bars[und][d_prev]["c"]), float(bars[und][d]["c"])
            except KeyError as exc:
                raise RuntimeError(f"LETF_TRACKING_HALT: missing bar {exc} for {letf}/{und} on {d_prev}->{d}") from exc
            if min(l0, l1, u0, u1) <= 0:
                raise RuntimeError(f"LETF_TRACKING_HALT: non-positive close for {letf}/{und} on {d}")
            r_l = l1 / l0 - 1.0
            r_u = u1 / u0 - 1.0
            resid = abs(r_l - lev * r_u)
            checked += 1
            if resid > max_residual:
                raise RuntimeError(
                    f"LETF_TRACKING_HALT: {letf} {r_l*100:+.2f}% vs {lev:.0f}x {und} {lev*r_u*100:+.2f}% on {d} "
                    f"(residual {resid*100:.2f}% > {max_residual*100:.1f}%). Likely unadjusted split or bad bar; "
                    f"inspect Yahoo data, or re-run with --ack-letf-residual {d} if the move is genuine."
                )
    return checked
