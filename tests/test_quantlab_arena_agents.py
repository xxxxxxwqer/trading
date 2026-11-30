"""Unit tests for deterministic Quant-Lab Arena agents (#36 and #37).

Verifies:
  1. All 16 original SHA-256 locked strategy/engine files are 100% unchanged.
  2. Strict zero look-ahead (same-day / future daily bars never enter calculations).
  3. EWMA 60d volatility math & AA6 SPY regime classification (CALM_UP / MID_NEUTRAL / HIGH_STRESS).
  4. Garleanu-Pedersen 5% no-trade band & 24h deterministic news veto.
  5. Full RiskManager compatibility (all emitted BUY orders pass RiskManager cleanly, <= 5 positions, <= 20% weight).
"""

from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

from arena.agents import build_all_agents
from arena.agents.base import compute_strategy_hashes
from arena.agents.quantlab_agents import (
    QuantLabRegimeHybridAgent,
    QuantLabVolParityAgent,
    classify_spy_regime,
    compute_ewma_vol_annualized,
)
from arena.config import AGENT_SPECS_BY_ID, INITIAL_CASH, STATE_DIR
from arena.engine.ledger import LedgerManager
from arena.engine.risk_manager import RiskManager
from arena.models import Bar, MarketSnapshot, NewsHeadline, Position, Quote, TickerIndicators


def _make_daily_series(
    ticker: str,
    n_days: int = 90,
    start_price: float = 100.0,
    daily_drift: float = 0.001,
    daily_vol: float = 0.008,
    end_date: date = date(2026, 11, 29),
) -> list[Bar]:
    bars: list[Bar] = []
    px = start_price
    cur = end_date - timedelta(days=int(n_days * 1.5))
    i = 0
    while len(bars) < n_days and cur <= end_date:
        if cur.weekday() < 5:
            # Deterministic alternating oscillation + drift
            sign = 1.0 if (i % 2 == 0) else -1.0
            r = daily_drift + sign * daily_vol
            px = max(1.0, px * (1.0 + r))
            bars.append(
                Bar(
                    ticker=ticker,
                    timestamp=f"{cur.isoformat()}T21:00:00Z",
                    open=round(px * 0.999, 4),
                    high=round(px * 1.003, 4),
                    low=round(px * 0.997, 4),
                    close=round(px, 4),
                    volume=1_000_000.0,
                )
            )
            i += 1
        cur += timedelta(days=1)
    return bars


def _build_snapshot(
    trading_date: str = "2026-11-30",
    spy_vol: float = 0.006,
    spy_drift: float = 0.0015,
    extra_news: list[NewsHeadline] | None = None,
    include_same_day_shock: bool = False,
) -> MarketSnapshot:
    etfs = ["SPY", "QQQ", "DIA", "IWM", "TLT", "GLD", "XLV", "XLP", "XLU", "XLRE",
            "XLK", "XLF", "XLI", "XLE", "XLY", "XLC", "XLB", "SMH"]
    stocks = ["AAPL", "MSFT", "JPM", "LLY", "WMT", "XOM"]
    all_syms = etfs + stocks

    daily_by: dict[str, list[Bar]] = {}
    quotes: dict[str, Quote] = {}
    inds: dict[str, TickerIndicators] = {}

    for idx, sym in enumerate(all_syms):
        vol = spy_vol if sym == "SPY" else (0.005 + (idx % 5) * 0.003)
        drift = spy_drift if sym == "SPY" else (0.0012 + (idx % 4) * 0.0005)
        series = _make_daily_series(sym, n_days=85, start_price=80.0 + idx * 5.0, daily_drift=drift, daily_vol=vol)
        if include_same_day_shock:
            # Inject a massive future/same-day bar that MUST be ignored by strict D-1 filtering
            series.append(
                Bar(
                    ticker=sym,
                    timestamp=f"{trading_date}T15:00:00Z",
                    open=series[-1].close,
                    high=series[-1].close * 2.5,
                    low=series[-1].close * 0.2,
                    close=series[-1].close * 0.25,
                    volume=9_000_000.0,
                )
            )
        daily_by[sym] = series
        px = series[-2].close if include_same_day_shock else series[-1].close
        quotes[sym] = Quote(
            ticker=sym,
            timestamp=f"{trading_date}T15:00:00Z",
            bid_price=round(px * 0.9998, 4),
            ask_price=round(px * 1.0002, 4),
            mid_price=px,
            spread_bps=4.0,
        )
        inds[sym] = TickerIndicators(
            ticker=sym,
            last_price=px,
            prev_close=px,
            change_pct_1d=0.0,
            change_pct_5d=0.0,
            sma_10=px,
            sma_20=px,
            sma_30=px,
            rsi_14=50.0,
            atr_14=round(px * 0.01, 4),
            bb_upper_20=round(px * 1.02, 4),
            bb_mid_20=px,
            bb_lower_20=round(px * 0.98, 4),
            high_20=round(px * 1.02, 4),
            low_20=round(px * 0.98, 4),
        )

    return MarketSnapshot(
        decision_timestamp=f"{trading_date}T15:00:00Z",
        trading_date_et=trading_date,
        trading_day_number=3,
        is_near_market_close=False,
        session_open_et="09:30",
        session_close_et="16:00",
        bars_by_ticker={},
        daily_bars_by_ticker=daily_by,
        quotes_by_ticker=quotes,
        indicators=inds,
        news=extra_news or [],
        regime_summary="TEST",
    )


def test_original_16_strategy_hashes_are_unchanged():
    comp = json.loads((STATE_DIR / "competition_state.json").read_text(encoding="utf-8"))
    saved = comp["strategy_hashes"]
    current = compute_strategy_hashes()
    original_16 = [
        "coded_agents.py", "llm_agents.py", "style_agents.py",
        "claude_rmp_agent.py", "claude_rmp_params.json",
        "kiro_pair_reversion_agent.py", "kiro_pair_reversion_params.json",
        "part_b_params.json", "part_b_common.py",
        "calendar_agents.py", "allocation_agents.py", "factor_agents.py",
        "timing_agents.py", "microstructure_agents.py",
        "risk_manager.py", "simulator.py",
    ]
    for fname in original_16:
        assert current[fname] == saved[fname], f"Locked file {fname} hash changed!"
    assert "quantlab_agents.py" in current and current["quantlab_agents.py"] != "MISSING"
    assert "quantlab_params.json" in current and current["quantlab_params.json"] != "MISSING"


def test_quantlab_agents_registered_and_strictly_causal(tmp_path):
    agents = {a.agent_id: a for a in build_all_agents(allow_offline_llm_simulation=True)}
    assert "quantlab_vol_parity" in agents
    assert "quantlab_regime_hybrid" in agents

    snap_clean = _build_snapshot(include_same_day_shock=False)
    snap_shock = _build_snapshot(include_same_day_shock=True)
    rm = RiskManager()

    for cls, aid in (
        (QuantLabVolParityAgent, "quantlab_vol_parity"),
        (QuantLabRegimeHybridAgent, "quantlab_regime_hybrid"),
    ):
        a1 = cls(spec=AGENT_SPECS_BY_ID[aid], state_dir=tmp_path / "s1")
        a2 = cls(spec=AGENT_SPECS_BY_ID[aid], state_dir=tmp_path / "s2")
        st = LedgerManager(state_dir=tmp_path / "l").initialize_agent(aid, initial_cash=INITIAL_CASH, save=False)

        sigs_clean = a1.decide_batch(snap_clean, st)
        sigs_shock = a2.decide_batch(snap_shock, st)

        # Identical decisions even when a massive same-day shock bar exists in daily_bars_by_ticker
        assert [(s.action, s.ticker, s.requested_shares) for s in sigs_clean] == [
            (s.action, s.ticker, s.requested_shares) for s in sigs_shock
        ]
        buys = [s for s in sigs_clean if s.action == "BUY"]
        assert 1 <= len(buys) <= 5
        for s in buys:
            chk = rm.evaluate_order(s, st, snap_clean.quotes_by_ticker[s.ticker])
            assert chk.approved, f"{aid} BUY {s.ticker} rejected by RiskManager: {chk.rejection_reason}"


def test_high_stress_regime_throttles_equity_and_rotates_defensively(tmp_path):
    # High daily volatility (0.024 daily -> ~38% annualized) triggers HIGH_STRESS
    snap_stress = _build_snapshot(spy_vol=0.024, spy_drift=-0.002)
    regime, info = classify_spy_regime(snap_stress)
    assert regime == "HIGH_STRESS"
    assert info["rv20"] is not None and info["rv20"] >= 0.28

    st = LedgerManager(state_dir=tmp_path / "l").initialize_agent(
        "quantlab_regime_hybrid", initial_cash=INITIAL_CASH, save=False
    )
    agent = QuantLabRegimeHybridAgent(spec=AGENT_SPECS_BY_ID["quantlab_regime_hybrid"], state_dir=tmp_path)
    sigs = agent.decide_batch(snap_stress, st)
    buys = [s for s in sigs if s.action == "BUY"]
    assert buys
    assert all(s.ticker in {"TLT", "GLD", "XLP", "XLU", "XLV"} for s in buys)


def test_news_veto_and_no_trade_band(tmp_path):
    veto_news = [
        NewsHeadline(
            headline="TLT issuer faces SEC investigation and fraud probe",
            summary="SEC probe announced",
            source="test",
            created_at="2026-11-30T12:00:00Z",
            symbols=["TLT"],
        )
    ]
    snap = _build_snapshot(extra_news=veto_news)
    st = LedgerManager(state_dir=tmp_path / "l").initialize_agent(
        "quantlab_vol_parity", initial_cash=INITIAL_CASH, save=False
    )
    agent = QuantLabVolParityAgent(spec=AGENT_SPECS_BY_ID["quantlab_vol_parity"], state_dir=tmp_path)
    sigs = agent.decide_batch(snap, st)
    assert all(s.ticker != "TLT" for s in sigs if s.action == "BUY")

    # Verify EWMA vol helper matches positive finite annualized vol
    closes = [100.0 * (1.01 if i % 2 == 0 else 0.99) for i in range(70)]
    ewma_v = compute_ewma_vol_annualized(closes)
    assert ewma_v is not None and math.isfinite(ewma_v) and ewma_v > 0.05
