#!/usr/bin/env python3
"""A/B Counterfactual Backtest for #11 Berkshire Style (`style_berkshire`) Bug Fix.

Compares 4 deterministic configurations strictly on normal market data (zero look-ahead):
  - V0 (OLD Buggy):      30-min ATR proxy (daily_atr / 8.5 -> clamps to -2.5% floor) + 0d stop cooldown
  - V1 (Daily ATR only): Completed prior-day Wilder ATR(14) + 0d stop cooldown
  - V2 (Cooldown only):  30-min ATR proxy (-2.5% floor) + 5d post-STOP_LOSS cooldown
  - V3 (FIXED Prod):     Exact production `BerkshireStyleAgent` (Daily ATR14 + 5d post-STOP_LOSS cooldown)

Windows evaluated:
  - Window A (Competition Day 1-21): 2026-11-24 .. 2026-12-24 (uses pre-launch 2026-11-22 fundamentals -> 0 fundamental look-ahead)
  - Window B (Pre-Launch 1Y OOS):    2025-11-24 .. 2026-11-23 (note: uses static 2026-11-22 fundamentals; disclosed explicitly)

Pure Python stdlib + project `arena` modules only. Read-only against live `state/`.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
import time
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from arena.agents.style_agents import (  # noqa: E402
    BerkshireStyleAgent,
    _compute_daily_atr_14,
    _days_held,
    _stopped_out_within_days,
)
from arena.config import DEFAULT_SPREAD_BPS, INITIAL_CASH, LIQUID_LARGE_CAP_STOCKS, MAX_OPEN_POSITIONS  # noqa: E402
from arena.engine.ledger import LedgerManager  # noqa: E402
from arena.engine.risk_manager import RiskManager  # noqa: E402
from arena.engine.simulator import FillSimulator  # noqa: E402
from arena.models import (  # noqa: E402
    AgentLedgerState,
    Bar,
    MarketSnapshot,
    OrderSignal,
    Quote,
    TickerIndicators,
)
from arena.research.berkshire_learner import evaluate_berkshire_rules  # noqa: E402

DEFAULT_LONG_CACHE = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache"
)
DEFAULT_FRESH_CACHE = Path(
    r"C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_arena_2026_12_cache"
)


# ---------------------------------------------------------------------------
# Yahoo Public Chart API Fetcher (Split/Unadjusted Daily OHLCV matching live prices)
# ---------------------------------------------------------------------------

def fetch_yahoo_daily_bars(ticker: str, start_date: str, end_date: str) -> List[Dict[str, Any]]:
    """Fetch daily OHLCV bars (split-adjusted raw OHLC, NOT dividend-deflated) from Yahoo chart API."""
    yahoo_sym = ticker.replace(".", "-")
    p1 = int(datetime.fromisoformat(f"{start_date}T00:00:00+00:00").timestamp())
    p2 = int(datetime.fromisoformat(f"{end_date}T23:59:59+00:00").timestamp())
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_sym}"
        f"?period1={p1}&period2={p2}&interval=1d&includeAdjustedClose=true"
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    res = (payload.get("chart") or {}).get("result") or []
    if not res:
        return []
    r0 = res[0]
    ts_list = r0.get("timestamp") or []
    quote = ((r0.get("indicators") or {}).get("quote") or [{}])[0]
    opens = quote.get("open") or []
    highs = quote.get("high") or []
    lows = quote.get("low") or []
    closes = quote.get("close") or []
    vols = quote.get("volume") or []

    rows: List[Dict[str, Any]] = []
    seen = set()
    for i, ts in enumerate(ts_list):
        if i >= len(closes) or closes[i] is None or opens[i] is None or highs[i] is None or lows[i] is None:
            continue
        d_str = datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d")
        if d_str in seen:
            continue
        seen.add(d_str)
        o, h, l, c = float(opens[i]), float(highs[i]), float(lows[i]), float(closes[i])
        if o <= 0 or h <= 0 or l <= 0 or c <= 0 or h < l:
            continue
        rows.append({
            "d": d_str,
            "o": round(o, 6),
            "h": round(h, 6),
            "l": round(l, 6),
            "c": round(c, 6),
            "v": float(vols[i] or 0.0) if i < len(vols) else 0.0,
        })
    rows.sort(key=lambda x: x["d"])
    return rows


def ensure_fresh_cache(fresh_dir: Path, tickers: List[str], start_date: str = "2026-07-01", end_date: str = "2026-12-27") -> int:
    fresh_dir.mkdir(parents=True, exist_ok=True)
    fetched = 0
    for idx, sym in enumerate(tickers):
        out_path = fresh_dir / f"{sym}.json"
        if out_path.exists():
            try:
                existing = json.loads(out_path.read_text(encoding="utf-8"))
                if existing and existing[-1]["d"] >= "2026-12-24":
                    continue
            except Exception:
                pass
        rows = fetch_yahoo_daily_bars(sym, start_date, end_date)
        if rows:
            out_path.write_text(json.dumps(rows), encoding="utf-8")
            fetched += 1
        if (idx + 1) % 10 == 0:
            time.sleep(0.2)
    return fetched


def load_bars_map(
    tickers: List[str],
    cache_dir: Path,
    overlay_dir: Optional[Path] = None,
) -> Dict[str, List[Bar]]:
    """Load daily bars from primary cache_dir and optionally overlay fresher bars by date."""
    out: Dict[str, List[Bar]] = {}
    for sym in tickers:
        by_date: Dict[str, Dict[str, Any]] = {}
        p1 = cache_dir / f"{sym}.json"
        if p1.exists():
            for row in json.loads(p1.read_text(encoding="utf-8")):
                by_date[str(row["d"])[:10]] = row
        if overlay_dir is not None:
            p2 = overlay_dir / f"{sym}.json"
            if p2.exists():
                for row in json.loads(p2.read_text(encoding="utf-8")):
                    by_date[str(row["d"])[:10]] = row
        bars: List[Bar] = []
        for d in sorted(by_date.keys()):
            r = by_date[d]
            bars.append(
                Bar(
                    ticker=sym,
                    timestamp=f"{d}T21:00:00Z",
                    open=float(r["o"]),
                    high=float(r["h"]),
                    low=float(r["l"]),
                    close=float(r["c"]),
                    volume=float(r.get("v", 0.0) or 0.0),
                )
            )
        out[sym] = bars
    return out


# ---------------------------------------------------------------------------
# Ablation Agent Wrapper (V0 / V1 / V2); V3 uses exact production BerkshireStyleAgent
# ---------------------------------------------------------------------------

class AblationBerkshireAgent(BerkshireStyleAgent):
    """Counterfactual ablation wrapper toggling Bug 1 (daily ATR) and Bug 2 (5d cooldown)."""

    def __init__(self, use_daily_atr: bool, use_stop_cooldown: bool, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.use_daily_atr = use_daily_atr
        self.use_stop_cooldown = use_stop_cooldown

    def decide(self, snapshot: MarketSnapshot, state: AgentLedgerState) -> OrderSignal:
        if self.use_daily_atr and self.use_stop_cooldown:
            return super().decide(snapshot, state)

        pattern = self.load_pattern()
        rules = pattern.get("learned_rules") or self.DEFAULT_RULES
        fundamentals = self.load_universe_fundamentals()

        min_hold_days = int(rules.get("low_turnover_min_hold_days", 5))
        max_pos = min(MAX_OPEN_POSITIONS, int(rules.get("target_max_positions", 5)))

        # 1. Same exit check
        for ticker in sorted(state.positions.keys()):
            ind = snapshot.indicators.get(ticker)
            if not ind or ind.last_price <= 0:
                continue
            pos = state.positions[ticker]
            held = _days_held(pos.opened_at, snapshot.decision_timestamp)
            if held < min_hold_days:
                continue
            fund = fundamentals.get(ticker, {})
            feat = self._build_live_stock_features(ticker, ind, fund)
            ok, score, _, failed = evaluate_berkshire_rules(feat, rules)
            if not ok and score < 45.0:
                return OrderSignal(
                    agent_id=self.agent_id,
                    action="SELL",
                    ticker=ticker,
                    stop_loss=None,
                    take_profit=None,
                    confidence=0.72,
                    reasoning=f"Ablation exit {ticker} after {held}d",
                    decision_timestamp=snapshot.decision_timestamp,
                )

        if len(state.positions) >= max_pos:
            return self.hold_signal(snapshot, reasoning="Max positions reached", confidence=0.78)

        stop_cooldown_days = max(1, min_hold_days) if self.use_stop_cooldown else 0
        candidates: List[Tuple[float, str, TickerIndicators, List[str]]] = []
        for ticker in LIQUID_LARGE_CAP_STOCKS:
            if ticker in state.positions:
                continue
            if stop_cooldown_days > 0 and _stopped_out_within_days(state, ticker, snapshot.decision_timestamp, stop_cooldown_days):
                continue
            ind = snapshot.indicators.get(ticker)
            if not ind or ind.last_price <= 0:
                continue
            fund = fundamentals.get(ticker)
            if not fund:
                continue
            feat = self._build_live_stock_features(ticker, ind, fund)
            ok, score, passed, _ = evaluate_berkshire_rules(feat, rules)
            if ok:
                candidates.append((score, ticker, ind, passed))

        if not candidates:
            return self.hold_signal(snapshot, reasoning="No candidates", confidence=0.70)

        candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
        best_score, best_ticker, ind, passed = candidates[0]
        last_price = ind.last_price
        atr_mult = float(rules.get("stop_loss_atr_mult", 2.5))
        tp_pct = float(rules.get("take_profit_pct", 8.0)) / 100.0

        eff_atr = _compute_daily_atr_14(snapshot, best_ticker, ind.atr_14) if self.use_daily_atr else ind.atr_14
        stop_dist = max(atr_mult * eff_atr, last_price * 0.025)
        stop_loss = round(max(0.01, last_price - stop_dist), 2)
        take_profit = round(last_price * (1.0 + tp_pct), 2)
        confidence = round(min(0.92, max(0.62, best_score / 100.0)), 2)

        return OrderSignal(
            agent_id=self.agent_id,
            action="BUY",
            ticker=best_ticker,
            stop_loss=stop_loss,
            take_profit=take_profit,
            confidence=confidence,
            reasoning=f"Ablation buy {best_ticker} (stop={stop_loss:.2f})",
            decision_timestamp=snapshot.decision_timestamp,
        )


# ---------------------------------------------------------------------------
# Daily-Bar Counterfactual Simulator (Strict No-Lookahead)
# ---------------------------------------------------------------------------

def _make_quote(ticker: str, ts: str, mid: float) -> Quote:
    half = mid * (DEFAULT_SPREAD_BPS / 20_000.0)
    return Quote(
        ticker=ticker,
        timestamp=ts,
        bid_price=round(mid - half, 4),
        ask_price=round(mid + half, 4),
        mid_price=round(mid, 4),
        spread_bps=DEFAULT_SPREAD_BPS,
    )


def _build_snapshot_for_day(
    d_str: str,
    day_num: int,
    decision_ts: str,
    ref_price_by_ticker: Dict[str, float],
    prior_daily_bars: Dict[str, List[Bar]],
    spy_prior_bars: List[Bar],
) -> MarketSnapshot:
    indicators: Dict[str, TickerIndicators] = {}
    quotes: Dict[str, Quote] = {}

    spy_ret5 = 0.0
    if len(spy_prior_bars) >= 6 and spy_prior_bars[-6].close > 0:
        spy_ret5 = ((spy_prior_bars[-1].close / spy_prior_bars[-6].close) - 1.0) * 100.0

    for sym, px in ref_price_by_ticker.items():
        if px <= 0:
            continue
        pb = prior_daily_bars.get(sym) or []
        prev_c = pb[-1].close if pb else px
        c1d = ((px / prev_c) - 1.0) * 100.0 if prev_c > 0 else 0.0
        c5d = ((px / pb[-6].close) - 1.0) * 100.0 if len(pb) >= 6 and pb[-6].close > 0 else 0.0
        closes = [b.close for b in pb[-30:]] if pb else [px]
        sma10 = sum(closes[-10:]) / len(closes[-10:])
        sma20 = sum(closes[-20:]) / len(closes[-20:])
        sma30 = sum(closes[-30:]) / len(closes[-30:])
        h20 = max([b.high for b in pb[-20:]] + [px]) if pb else px
        l20 = min([b.low for b in pb[-20:]] + [px]) if pb else px

        # Realistic 30-min ATR proxy = daily ATR(14) / 8.5 (matching forensic 7.7x-9.3x ratio in live)
        dummy_snap = MarketSnapshot(
            decision_timestamp=decision_ts,
            trading_date_et=d_str,
            trading_day_number=day_num,
            is_near_market_close=False,
            session_open_et="09:30",
            session_close_et="16:00",
            bars_by_ticker={},
            quotes_by_ticker={},
            indicators={},
            daily_bars_by_ticker={sym: pb},
        )
        d_atr = _compute_daily_atr_14(dummy_snap, sym, px * 0.015)
        atr_30m_proxy = d_atr / 8.5

        indicators[sym] = TickerIndicators(
            ticker=sym,
            last_price=px,
            prev_close=prev_c,
            change_pct_1d=round(c1d, 4),
            change_pct_5d=round(c5d, 4),
            sma_10=round(sma10, 4),
            sma_20=round(sma20, 4),
            sma_30=round(sma30, 4),
            rsi_14=50.0,
            atr_14=round(atr_30m_proxy, 4),
            bb_upper_20=round(sma20 * 1.03, 4),
            bb_mid_20=round(sma20, 4),
            bb_lower_20=round(sma20 * 0.97, 4),
            high_20=round(h20, 4),
            low_20=round(l20, 4),
            volume_ratio=1.0,
            relative_strength_vs_spy=round(c5d - spy_ret5, 4),
        )
        quotes[sym] = _make_quote(sym, decision_ts, px)

    return MarketSnapshot(
        decision_timestamp=decision_ts,
        trading_date_et=d_str,
        trading_day_number=day_num,
        is_near_market_close=False,
        session_open_et="09:30",
        session_close_et="16:00",
        bars_by_ticker={},
        quotes_by_ticker=quotes,
        indicators=indicators,
        daily_bars_by_ticker=prior_daily_bars,
    )


def run_variant_backtest(
    agent: BerkshireStyleAgent,
    bars_map: Dict[str, List[Bar]],
    start_date: str,
    end_date: str,
) -> Dict[str, Any]:
    # Build date index for fast slicing
    by_sym_date: Dict[str, Dict[str, Bar]] = {
        sym: {b.timestamp[:10]: b for b in blist} for sym, blist in bars_map.items()
    }
    spy_dates = [b.timestamp[:10] for b in bars_map.get("SPY", []) if start_date <= b.timestamp[:10] <= end_date]
    if not spy_dates:
        raise RuntimeError(f"No SPY trading dates found in [{start_date}, {end_date}]")

    # Pre-index all bars sorted by date for each symbol
    sorted_bars: Dict[str, List[Tuple[str, Bar]]] = {
        sym: [(b.timestamp[:10], b) for b in blist] for sym, blist in bars_map.items()
    }
    ptr: Dict[str, int] = {sym: 0 for sym in bars_map}

    rm = RiskManager()
    sim = FillSimulator()
    with tempfile.TemporaryDirectory() as tmp:
        ledger = LedgerManager(state_dir=Path(tmp))
        state = AgentLedgerState(
            agent_id="style_berkshire",
            name=agent.name,
            category=agent.category,
            initial_cash=INITIAL_CASH,
            cash=INITIAL_CASH,
            equity=INITIAL_CASH,
            peak_equity=INITIAL_CASH,
            day_start_equity=INITIAL_CASH,
        )

        same_day_stop_rebuys = 0
        within_5d_stop_rebuys = 0
        stop_dists_pct: List[float] = []
        daily_equities: List[float] = [INITIAL_CASH]

        for day_idx, d_str in enumerate(spy_dates, start=1):
            ledger.start_of_day_check(state, d_str)
            if state.status == "BLOWN_UP":
                daily_equities.append(state.equity)
                continue

            # Advance pointers strictly BEFORE d_str (zero look-ahead)
            prior_bars: Dict[str, List[Bar]] = {}
            for sym, sblist in sorted_bars.items():
                i = ptr[sym]
                while i < len(sblist) and sblist[i][0] < d_str:
                    i += 1
                ptr[sym] = i
                # Keep last 90 completed daily bars matching Alpaca fetch_completed_daily_bars_before
                start_i = max(0, i - 90)
                prior_bars[sym] = [b for _, b in sblist[start_i:i]]

            today_bars: Dict[str, Bar] = {}
            open_prices: Dict[str, float] = {}
            close_prices: Dict[str, float] = {}
            prev_closes: Dict[str, float] = {}
            for sym in LIQUID_LARGE_CAP_STOCKS:
                tb = by_sym_date.get(sym, {}).get(d_str)
                if tb is not None:
                    today_bars[sym] = tb
                    open_prices[sym] = tb.open
                    close_prices[sym] = tb.close
                if prior_bars.get(sym):
                    prev_closes[sym] = prior_bars[sym][-1].close

            # 1) Start-of-day decisions (using strictly prior close & prior completed bars, filling at today's open)
            open_dec_ts = f"{d_str}T14:30:00Z"
            open_fill_ts = f"{d_str}T14:30:05Z"
            snap_open = _build_snapshot_for_day(
                d_str=d_str,
                day_num=day_idx,
                decision_ts=open_dec_ts,
                ref_price_by_ticker=prev_closes,
                prior_daily_bars=prior_bars,
                spy_prior_bars=prior_bars.get("SPY", []),
            )

            # Allow up to MAX_OPEN_POSITIONS fills (simulating multi-cycle deployment into open slots)
            for slot_try in range(MAX_OPEN_POSITIONS + 2):
                if state.status != "ACTIVE":
                    break
                sig = agent.decide(snap_open, state)
                if sig.action == "HOLD":
                    break
                if sig.ticker not in open_prices:
                    break
                fill_q = _make_quote(sig.ticker, open_fill_ts, open_prices[sig.ticker])
                dec_q = snap_open.quotes_by_ticker.get(sig.ticker, fill_q)
                res = rm.evaluate_order(sig, state, dec_q, record_rejection=True)
                if not res.approved:
                    break
                if sig.action == "BUY":
                    # Check if rebuying a recently stopped-out stock
                    for tr in reversed(state.trades):
                        if tr.ticker == sig.ticker and tr.side == "SELL" and tr.exit_reason == "STOP_LOSS":
                            gap_d = _days_held(tr.fill_timestamp or tr.decision_timestamp, open_dec_ts)
                            if gap_d == 0:
                                same_day_stop_rebuys += 1
                            if gap_d < 5:
                                within_5d_stop_rebuys += 1
                            break
                    if sig.stop_loss and dec_q.mid_price > 0:
                        stop_dists_pct.append(((dec_q.mid_price - sig.stop_loss) / dec_q.mid_price) * 100.0)
                trade = sim.simulate_fill(
                    res,
                    fill_q,
                    fill_timestamp=open_fill_ts,
                    state=state,
                    decision_timestamp=open_dec_ts,
                )
                ledger.apply_trade(state, trade)

            # 2) Intrabar stop-loss & take-profit execution on Day t OHLC
            rth_dec_ts = f"{d_str}T18:00:00Z"
            rth_fill_ts = f"{d_str}T18:00:05Z"
            rth_bars = {
                sym: Bar(
                    ticker=sym,
                    timestamp=rth_fill_ts,
                    open=b.open,
                    high=b.high,
                    low=b.low,
                    close=b.close,
                    volume=b.volume,
                )
                for sym, b in today_bars.items()
            }
            triggered = sim.check_and_execute_stops_and_targets(
                state=state,
                next_bars_by_ticker=rth_bars,
                decision_timestamp=rth_dec_ts,
                fill_timestamp=rth_fill_ts,
                apply_to_state=False,
            )
            for tr in triggered:
                ledger.apply_trade(state, tr)

            # 3) Post-stop same-day cycle (mirrors live 12-cycle/day pipeline where Step 2 stop -> Step 4 decide)
            if triggered and state.status == "ACTIVE":
                pm_dec_ts = f"{d_str}T20:30:00Z"
                pm_fill_ts = f"{d_str}T20:30:05Z"
                snap_pm = _build_snapshot_for_day(
                    d_str=d_str,
                    day_num=day_idx,
                    decision_ts=pm_dec_ts,
                    ref_price_by_ticker=close_prices,
                    prior_daily_bars=prior_bars,
                    spy_prior_bars=prior_bars.get("SPY", []),
                )
                for _ in range(len(triggered)):
                    if state.status != "ACTIVE" or len(state.positions) >= MAX_OPEN_POSITIONS:
                        break
                    sig = agent.decide(snap_pm, state)
                    if sig.action != "BUY" or sig.ticker not in close_prices:
                        break
                    fill_q = _make_quote(sig.ticker, pm_fill_ts, close_prices[sig.ticker])
                    res = rm.evaluate_order(sig, state, fill_q, record_rejection=True)
                    if not res.approved:
                        break
                    for tr in reversed(state.trades):
                        if tr.ticker == sig.ticker and tr.side == "SELL" and tr.exit_reason == "STOP_LOSS":
                            gap_d = _days_held(tr.fill_timestamp or tr.decision_timestamp, pm_dec_ts)
                            if gap_d == 0:
                                same_day_stop_rebuys += 1
                            if gap_d < 5:
                                within_5d_stop_rebuys += 1
                            break
                    if sig.stop_loss and fill_q.mid_price > 0:
                        stop_dists_pct.append(((fill_q.mid_price - sig.stop_loss) / fill_q.mid_price) * 100.0)
                    trade = sim.simulate_fill(
                        res,
                        fill_q,
                        fill_timestamp=pm_fill_ts,
                        state=state,
                        decision_timestamp=pm_dec_ts,
                    )
                    ledger.apply_trade(state, trade)

            # 4) End-of-day mark-to-market (and liquidate immediately if BLOWN_UP, matching live cli.py)
            eod_ts = f"{d_str}T21:00:00Z"
            ledger.update_mark_to_market(state, close_prices, eod_ts, trading_date_et=d_str)
            if state.status == "BLOWN_UP" and state.positions:
                liq_ts = f"{d_str}T21:00:05Z"
                close_quotes = {sym: _make_quote(sym, liq_ts, px) for sym, px in close_prices.items()}
                ledger.flatten_all_positions(
                    state=state,
                    quotes_by_ticker=close_quotes,
                    decision_timestamp=eod_ts,
                    fill_timestamp=liq_ts,
                    exit_reason="BLOWN_UP",
                    simulator=sim,
                )
                ledger.update_mark_to_market(state, close_prices, liq_ts, trading_date_et=d_str)
            daily_equities.append(state.equity)

    # Metrics summary
    sells = [t for t in state.trades if t.side == "SELL"]
    buys = [t for t in state.trades if t.side == "BUY"]
    stops = [t for t in sells if t.exit_reason == "STOP_LOSS"]
    tps = [t for t in sells if t.exit_reason == "TAKE_PROFIT"]
    wins = [t for t in sells if (t.realized_pnl or 0.0) > 0]
    losses = [t for t in sells if (t.realized_pnl or 0.0) <= 0]
    total_friction = sum((t.spread_cost_dollars or 0.0) + (t.slippage_cost_dollars or 0.0) for t in state.trades)
    realized_pnl = sum((t.realized_pnl or 0.0) for t in sells)
    unrealized_pnl = sum(p.unrealized_pnl for p in state.positions.values())

    # Daily Sharpe (rf = 0 for clean A/B relative comparison)
    rets = [
        (daily_equities[i] / daily_equities[i - 1]) - 1.0
        for i in range(1, len(daily_equities))
        if daily_equities[i - 1] > 0
    ]
    sharpe = 0.0
    if len(rets) >= 5:
        mean_r = sum(rets) / len(rets)
        var_r = sum((r - mean_r) ** 2 for r in rets) / max(1, len(rets) - 1)
        std_r = math.sqrt(max(0.0, var_r))
        sharpe = (mean_r / std_r) * math.sqrt(252.0) if std_r > 1e-12 else 0.0

    # SPY buy-and-hold reference
    spy_window = [by_sym_date["SPY"][d] for d in spy_dates]
    spy_ret_pct = ((spy_window[-1].close / spy_window[0].open) - 1.0) * 100.0 if spy_window[0].open > 0 else 0.0

    return {
        "trading_days": len(spy_dates),
        "start_date": spy_dates[0],
        "end_date": spy_dates[-1],
        "end_equity": round(state.equity, 2),
        "total_return_pct": round(((state.equity / INITIAL_CASH) - 1.0) * 100.0, 2),
        "spy_return_pct": round(spy_ret_pct, 2),
        "max_drawdown_pct": round(state.max_drawdown_pct, 2),
        "sharpe_ann": round(sharpe, 2),
        "buys": len(buys),
        "closed_trades": len(sells),
        "wins": len(wins),
        "losses": len(losses),
        "stop_losses": len(stops),
        "take_profits": len(tps),
        "same_day_stop_rebuys": same_day_stop_rebuys,
        "within_5d_stop_rebuys": within_5d_stop_rebuys,
        "avg_stop_dist_pct": round(sum(stop_dists_pct) / len(stop_dists_pct), 2) if stop_dists_pct else 0.0,
        "realized_pnl": round(realized_pnl, 2),
        "unrealized_pnl": round(unrealized_pnl, 2),
        "total_friction": round(total_friction, 2),
        "open_positions": sorted(state.positions.keys()),
        "status": state.status,
    }


def _print_table(title: str, results: List[Tuple[str, Dict[str, Any]]]) -> None:
    print(f"\n=== {title} ===")
    hdr = (
        f"{'Variant':<28} | {'Return':>7} | {'MDD':>7} | {'SR':>5} | {'Eq($)':>9} | "
        f"{'Buys':>4} | {'Closed(W/L)':>11} | {'SL/TP':>6} | {'Rebuy<5d':>8} | {'AvgSL%':>6} | {'Cost$':>6}"
    )
    print(hdr)
    print("-" * len(hdr))
    for label, r in results:
        wl = f"{r['closed_trades']}({r['wins']}W/{r['losses']}L)"
        sltp = f"{r['stop_losses']}/{r['take_profits']}"
        print(
            f"{label:<28} | {r['total_return_pct']:+6.2f}% | {r['max_drawdown_pct']:+6.2f}% | "
            f"{r['sharpe_ann']:5.2f} | {r['end_equity']:9.2f} | {r['buys']:4d} | {wl:>11} | "
            f"{sltp:>6} | {r['within_5d_stop_rebuys']:8d} | {r['avg_stop_dist_pct']:5.2f}% | {r['total_friction']:6.2f}"
        )
    if results:
        r0 = results[0][1]
        print(
            f"Window: {r0['start_date']} .. {r0['end_date']} ({r0['trading_days']} trading days) | "
            f"SPY Open->Close: {r0['spy_return_pct']:+.2f}%"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Berkshire Style bug-fix A/B backtest")
    parser.add_argument("--long-cache", type=Path, default=DEFAULT_LONG_CACHE)
    parser.add_argument("--fresh-cache", type=Path, default=DEFAULT_FRESH_CACHE)
    parser.add_argument("--fetch-fresh", action="store_true", help="Fetch fresh 2026-07..12 daily bars from Yahoo")
    parser.add_argument("--fetch-only", action="store_true", help="Exit after fetching fresh daily bars")
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()

    tickers = sorted(set(LIQUID_LARGE_CAP_STOCKS) | {"SPY"})
    if args.fetch_fresh or args.fetch_only:
        n = ensure_fresh_cache(args.fresh_cache, tickers)
        print(f"Fetched fresh Yahoo daily bars for {n} tickers into {args.fresh_cache}")
        if args.fetch_only:
            return 0

    variants = [
        ("V0: OLD Buggy (30m + 0d)", lambda: AblationBerkshireAgent(use_daily_atr=False, use_stop_cooldown=False)),
        ("V1: Daily ATR14 only (0d)", lambda: AblationBerkshireAgent(use_daily_atr=True, use_stop_cooldown=False)),
        ("V2: 5d Cooldown only (30m)", lambda: AblationBerkshireAgent(use_daily_atr=False, use_stop_cooldown=True)),
        ("V3: FIXED Prod (ATR14+5d)", lambda: BerkshireStyleAgent()),
    ]

    summary: Dict[str, Any] = {}

    # Window A: Competition Day 1-21 (2026-11-24 .. 2026-12-24) using pure fresh split-adjusted OHLC (zero seam)
    if args.fresh_cache.exists():
        bars_fresh = load_bars_map(tickers, args.fresh_cache, overlay_dir=None)
        spy_last = bars_fresh["SPY"][-1].timestamp[:10] if bars_fresh.get("SPY") else ""
        if spy_last >= "2026-12-24":
            res_a = [(name, run_variant_backtest(factory(), bars_fresh, "2026-11-24", "2026-12-24")) for name, factory in variants]
            _print_table("Window A: Competition Day 1-21 (2026-11-24 .. 2026-12-24) [0 fundamental look-ahead]", res_a)
            summary["window_a_day1_21"] = {name: r for name, r in res_a}
        else:
            print(f"[SKIP Window A] Latest SPY bar in fresh cache is {spy_last} (< 2026-12-24).")
    else:
        print(f"[SKIP Window A] Fresh cache {args.fresh_cache} not found. Pass --fetch-fresh to fetch Dec 2026 bars.")

    # Window B: Pre-Launch 1-Year (2025-11-24 .. 2026-11-23) using pure long_cache (zero seam)
    bars_long = load_bars_map(tickers, args.long_cache, overlay_dir=None)
    res_b = [(name, run_variant_backtest(factory(), bars_long, "2025-11-24", "2026-11-23")) for name, factory in variants]
    _print_table("Window B: Pre-Launch 1-Year (2025-11-24 .. 2026-11-23) [NOTE: static 2026-11-22 fundamentals]", res_b)
    summary["window_b_1y"] = {name: r for name, r in res_b}

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"\nSaved JSON summary to {args.json_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
