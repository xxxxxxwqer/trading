"""Deterministic Quant-Lab Arena Agents (#36 & #37) — Zero LLM at runtime, 100% D-1 causal.

Born directly from quant-lab's 19-year (2007-2026) real-data empirical findings:
  - #36 quantlab_vol_parity   : Multi-asset 60-day EWMA inverse-volatility (1/sigma) allocation across
                                5 distinct asset-class buckets (broad equity, TLT bonds, GLD gold,
                                defensive sector, cyclical/growth sector) with Garleanu-Pedersen 5%
                                no-trade band and AA6 SPY volatility-regime stress throttle.
  - #37 quantlab_regime_hybrid: Low-turnover SPY volatility-regime gate (CALM_UP / MID_NEUTRAL /
                                HIGH_STRESS) + 60-day risk-adjusted momentum (ret/EWMA_sigma) with
                                max 1 ticker per sector, 1/sigma weighting, 5% no-trade band, 24h
                                deterministic news veto, and automatic defensive flight-to-safety.

Strict invariants:
  - Pure Python stdlib (no numpy/pandas required) for zero-friction GitHub Actions execution.
  - Strict zero look-ahead: daily indicators use ONLY completed bars strictly prior to `trading_date_et`.
  - No live order placement; emits virtual OrderSignal objects routed through Arena's shared RiskManager.
  - Stores internal rebalance memory in `state/quantlab_agents_state.json` without touching existing agents.
"""

from __future__ import annotations

import json
import math
from datetime import timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..config import (
    INDEX_AND_MACRO_ETFS,
    LIQUID_LARGE_CAP_STOCKS,
    PROJECT_ROOT,
    SECTOR_ETFS,
    STATE_DIR,
    UNIVERSE,
    AgentSpec,
)
from ..data.alpaca_client import parse_iso_utc, to_et_datetime
from ..models import AgentLedgerState, Bar, MarketSnapshot, OrderSignal
from .base import BaseAgent

QUANTLAB_PARAMS_PATH = Path(__file__).resolve().parent / "quantlab_params.json"
QUANTLAB_STATE_FILENAME = "quantlab_agents_state.json"
UNIVERSE_FUNDAMENTALS_PATH = PROJECT_ROOT / "data_cache" / "universe_fundamentals.json"

_QL_PARAMS_CACHE: Optional[Dict[str, Any]] = None
_QL_FUNDAMENTALS_CACHE: Optional[Dict[str, Dict[str, Any]]] = None


def load_quantlab_params(path: Path = QUANTLAB_PARAMS_PATH) -> Dict[str, Any]:
    global _QL_PARAMS_CACHE
    if path == QUANTLAB_PARAMS_PATH and _QL_PARAMS_CACHE is not None:
        return _QL_PARAMS_CACHE
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if path == QUANTLAB_PARAMS_PATH:
        _QL_PARAMS_CACHE = data
    return data


def _load_sector_map() -> Dict[str, str]:
    global _QL_FUNDAMENTALS_CACHE
    if _QL_FUNDAMENTALS_CACHE is None:
        out: Dict[str, Dict[str, Any]] = {}
        if UNIVERSE_FUNDAMENTALS_PATH.exists():
            try:
                raw = json.loads(UNIVERSE_FUNDAMENTALS_PATH.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    out = {k.upper(): v for k, v in raw.items() if isinstance(v, dict)}
            except Exception:
                out = {}
        _QL_FUNDAMENTALS_CACHE = out
    sectors: Dict[str, str] = {}
    for sym, info in _QL_FUNDAMENTALS_CACHE.items():
        sec = str(info.get("sector") or info.get("gics_sector") or "").strip()
        if sec:
            sectors[sym] = sec
    # Explicit ETF bucket labels so ETFs don't collapse into one unnamed sector
    for etf in SECTOR_ETFS:
        sectors.setdefault(etf, f"ETF_{etf}")
    for etf in INDEX_AND_MACRO_ETFS:
        sectors.setdefault(etf, f"MACRO_{etf}")
    return sectors


def reset_quantlab_agents_state(state_dir: Path = STATE_DIR) -> None:
    p = Path(state_dir) / QUANTLAB_STATE_FILENAME
    if p.exists():
        p.unlink()


def _bar_et_date(bar: Bar) -> str:
    ts = (bar.timestamp or "").strip()
    if not ts:
        return ""
    if len(ts) == 10 and ts[4] == "-" and ts[7] == "-":
        return ts
    try:
        return to_et_datetime(ts).strftime("%Y-%m-%d")
    except Exception:
        return ts[:10]


def _strict_prior_closes(snapshot: MarketSnapshot, ticker: str) -> List[float]:
    """Completed daily closes strictly BEFORE snapshot.trading_date_et (zero look-ahead)."""
    raw = (snapshot.daily_bars_by_ticker or {}).get(ticker) or []
    tdate = snapshot.trading_date_et
    by_date: Dict[str, float] = {}
    for b in raw:
        if b.close <= 0:
            continue
        d = _bar_et_date(b)
        if not tdate or (d and d < tdate):
            by_date[d] = float(b.close)
    return [by_date[d] for d in sorted(by_date.keys())]


def _get_last_price(snapshot: MarketSnapshot, ticker: str) -> float:
    ind = (snapshot.indicators or {}).get(ticker)
    if ind is not None and ind.last_price > 0:
        return float(ind.last_price)
    q = (snapshot.quotes_by_ticker or {}).get(ticker)
    if q is not None and q.mid_price > 0:
        return float(q.mid_price)
    return 0.0


def compute_ewma_vol_annualized(
    closes: List[float],
    com: float = 60.0,
    min_periods: int = 20,
    ann_factor: float = 261.0,
) -> Optional[float]:
    """MOP (2012) / quant-lab EWMA annualized volatility: sqrt(ann_factor * EWMA(r^2, com=60))."""
    if len(closes) < min_periods + 1:
        return None
    rets = [
        (closes[i] / closes[i - 1]) - 1.0
        for i in range(1, len(closes))
        if closes[i - 1] > 0 and closes[i] > 0
    ]
    if len(rets) < min_periods:
        return None
    alpha = 1.0 / (1.0 + max(1.0, com))
    # Bias-corrected pandas-style EWMA (adjust=True)
    num = 0.0
    den = 0.0
    decay = 1.0 - alpha
    for r in rets:
        num = decay * num + (r * r)
        den = decay * den + 1.0
    var = num / den if den > 0 else 0.0
    if var <= 1e-12:
        return None
    return math.sqrt(ann_factor * var)


def compute_realized_vol(closes: List[float], window: int) -> Optional[float]:
    if len(closes) < window + 1:
        return None
    sl = closes[-(window + 1) :]
    rets = [math.log(sl[i] / sl[i - 1]) for i in range(1, len(sl)) if sl[i] > 0 and sl[i - 1] > 0]
    if len(rets) < max(5, window - 2):
        return None
    mean_r = sum(rets) / len(rets)
    var = sum((r - mean_r) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, var))


def compute_return_n(closes: List[float], n: int) -> Optional[float]:
    if len(closes) <= n or closes[-(n + 1)] <= 0:
        return None
    return (closes[-1] / closes[-(n + 1)]) - 1.0


def compute_sma(closes: List[float], n: int) -> Optional[float]:
    if len(closes) < n:
        return None
    return sum(closes[-n:]) / n


def _has_veto_news(
    snapshot: MarketSnapshot,
    ticker: str,
    keywords: List[str],
    lookback_hours: float = 24.0,
) -> bool:
    kws = [k.lower() for k in keywords]
    sym_u = ticker.upper()
    dec_dt = parse_iso_utc(snapshot.decision_timestamp)
    cutoff = dec_dt - timedelta(hours=lookback_hours)
    for item in snapshot.news or []:
        if sym_u not in {s.upper() for s in (item.symbols or [])}:
            continue
        try:
            cdt = parse_iso_utc(item.created_at)
            if cdt < cutoff or cdt > dec_dt:
                continue
        except Exception:
            pass
        hl = (item.headline or "").lower()
        if any(kw in hl for kw in kws):
            return True
    return False


def classify_spy_regime(
    snapshot: MarketSnapshot,
    stress_rv20: float = 0.28,
    stress_ratio: float = 1.50,
    sma_days: int = 50,
) -> Tuple[str, Dict[str, Optional[float]]]:
    """Classify D-1 SPY market regime (quant-lab AA6): CALM_UP / MID_NEUTRAL / HIGH_STRESS."""
    closes = _strict_prior_closes(snapshot, "SPY")
    rv20 = compute_realized_vol(closes, 20)
    rv60 = compute_realized_vol(closes, 60)
    sma50 = compute_sma(closes, sma_days)
    last_c = closes[-1] if closes else None
    ratio = (rv20 / rv60) if (rv20 is not None and rv60 is not None and rv60 > 1e-6) else None

    info: Dict[str, Optional[float]] = {
        "rv20": round(rv20, 4) if rv20 is not None else None,
        "rv60": round(rv60, 4) if rv60 is not None else None,
        "rv_ratio": round(ratio, 3) if ratio is not None else None,
        "above_sma50": 1.0 if (last_c is not None and sma50 is not None and last_c >= sma50) else 0.0,
    }
    if rv20 is None:
        return "MID_NEUTRAL", info
    below_sma50 = last_c is not None and sma50 is not None and last_c < sma50
    if rv20 >= stress_rv20 or (ratio is not None and ratio >= stress_ratio) or (below_sma50 and rv20 >= 0.22):
        return "HIGH_STRESS", info
    if not below_sma50 and rv20 < 0.20 and (ratio is None or ratio < 1.30):
        return "CALM_UP", info
    return "MID_NEUTRAL", info


class BaseQuantLabArenaAgent(BaseAgent):
    """Shared deterministic state, cadence, and Garleanu-Pedersen no-trade-band rebalancer."""

    def __init__(
        self,
        spec: Optional[AgentSpec] = None,
        state_dir: Path = STATE_DIR,
        params_path: Path = QUANTLAB_PARAMS_PATH,
    ) -> None:
        super().__init__(spec)
        self.state_dir = Path(state_dir)
        self.params_path = Path(params_path)
        all_params = load_quantlab_params(self.params_path)
        self.cfg: Dict[str, Any] = dict(all_params.get(self.agent_id, {}))
        self.veto_keywords: List[str] = list(all_params.get("common_news_veto_keywords", []))

    def _state_file(self) -> Path:
        return self.state_dir / QUANTLAB_STATE_FILENAME

    def load_mem(self) -> Dict[str, Any]:
        p = self._state_file()
        if p.exists():
            try:
                loaded = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(loaded, dict) and isinstance(loaded.get(self.agent_id), dict):
                    return dict(loaded[self.agent_id])
            except Exception:
                pass
        return {}

    def save_mem(self, mem: Dict[str, Any]) -> None:
        p = self._state_file()
        all_data: Dict[str, Any] = {}
        if p.exists():
            try:
                loaded = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    all_data = loaded
            except Exception:
                all_data = {}
        all_data[self.agent_id] = mem
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(all_data, indent=2), encoding="utf-8")

    def _cadence_due(
        self,
        mem: Dict[str, Any],
        snapshot: MarketSnapshot,
        interval_days: int,
        force_rebalance: bool = False,
    ) -> Tuple[bool, int]:
        tdate = snapshot.trading_date_et
        dates: List[str] = list(mem.get("dates_seen") or [])
        if tdate and tdate not in dates:
            dates.append(tdate)
            dates.sort()
        mem["dates_seen"] = dates
        day_idx = dates.index(tdate) if tdate in dates else 0

        last_date = str(mem.get("last_rebalance_date") or "")
        last_idx = mem.get("last_rebalance_idx")
        if last_date == tdate and not force_rebalance:
            return False, day_idx
        if force_rebalance or last_idx is None or (day_idx - int(last_idx)) >= interval_days:
            return True, day_idx
        return False, day_idx

    def decide(self, snapshot: MarketSnapshot, state: AgentLedgerState) -> OrderSignal:
        batch = self.decide_batch(snapshot, state)
        return batch[0] if batch else self.hold_signal(snapshot, reasoning="HOLD_QUANTLAB: no action")

    def decide_batch(self, snapshot: MarketSnapshot, state: AgentLedgerState) -> List[OrderSignal]:
        raise NotImplementedError

    def _emit_banded_rebalance(
        self,
        snapshot: MarketSnapshot,
        state: AgentLedgerState,
        target_weights: Dict[str, float],
        min_change: float,
        stop_pct: float,
        reason_prefix: str,
        regime_tag: str,
    ) -> List[OrderSignal]:
        """Apply Garleanu-Pedersen no-trade band (`min_change`) and emit SELLs before BUYs."""
        signals: List[OrderSignal] = []
        equity = float(state.equity) if state.equity > 0 else 10_000.0
        max_w = float(self.cfg.get("max_weight_per_ticker", 0.195))
        targets = {
            k.upper(): min(max_w, float(v))
            for k, v in target_weights.items()
            if float(v) > 0.005
        }

        # 1. Full exits for positions no longer in target set, or partial trims beyond the no-trade band
        for sym in sorted(state.positions.keys()):
            pos = state.positions[sym]
            if pos.shares <= 0:
                continue
            px = _get_last_price(snapshot, sym) or pos.current_price or pos.avg_entry_price
            if px <= 0:
                continue
            cur_w = (float(pos.shares) * px) / equity
            tgt_w = targets.get(sym, 0.0)
            if tgt_w <= 0.0:
                signals.append(
                    OrderSignal(
                        agent_id=self.agent_id,
                        action="SELL",
                        ticker=sym,
                        stop_loss=None,
                        take_profit=None,
                        confidence=0.82,
                        reasoning=f"EXIT_{reason_prefix}[{regime_tag}]: rotated out of target basket (cur={cur_w*100:.1f}%)",
                        requested_shares=pos.shares,
                        decision_timestamp=snapshot.decision_timestamp,
                    )
                )
            elif (cur_w - tgt_w) > min_change:
                trim_dollars = (cur_w - tgt_w) * equity
                trim_shares = math.floor((trim_dollars / px) * 10000.0) / 10000.0
                if trim_shares > 0 and trim_dollars >= 50.0:
                    signals.append(
                        OrderSignal(
                            agent_id=self.agent_id,
                            action="SELL",
                            ticker=sym,
                            stop_loss=None,
                            take_profit=None,
                            confidence=0.78,
                            reasoning=(
                                f"TRIM_{reason_prefix}[{regime_tag}]: cur={cur_w*100:.1f}% -> tgt={tgt_w*100:.1f}% "
                                f"(exceeds {min_change*100:.0f}% no-trade band)"
                            ),
                            requested_shares=min(pos.shares, trim_shares),
                            decision_timestamp=snapshot.decision_timestamp,
                        )
                    )

        # 2. Entries and top-ups for targets exceeding the no-trade band (or brand-new entries)
        for sym, tgt_w in sorted(targets.items(), key=lambda kv: (-kv[1], kv[0])):
            px = _get_last_price(snapshot, sym)
            if px <= 0:
                continue
            existing = state.positions.get(sym)
            cur_w = ((float(existing.shares) * px) / equity) if (existing and existing.shares > 0) else 0.0
            is_new = cur_w <= 1e-6
            diff_w = tgt_w - cur_w
            if (not is_new and diff_w <= min_change) or (is_new and tgt_w <= 0.02):
                continue
            buy_dollars = diff_w * equity
            if buy_dollars < 50.0:
                continue
            shares = math.floor((buy_dollars / px) * 10000.0) / 10000.0
            if shares <= 0:
                continue
            stop_px = round(px * (1.0 - max(0.005, stop_pct)), 4)
            signals.append(
                OrderSignal(
                    agent_id=self.agent_id,
                    action="BUY",
                    ticker=sym,
                    stop_loss=stop_px,
                    take_profit=None,
                    confidence=0.80,
                    reasoning=(
                        f"ENTRY_{reason_prefix}[{regime_tag}]: target={tgt_w*100:.1f}% (cur={cur_w*100:.1f}%), "
                        f"stop=-{stop_pct*100:.1f}%"
                    ),
                    requested_shares=shares,
                    decision_timestamp=snapshot.decision_timestamp,
                )
            )

        if not signals:
            return [
                self.hold_signal(
                    snapshot,
                    reasoning=f"HOLD_{reason_prefix}[{regime_tag}]: all positions within {min_change*100:.0f}% no-trade band",
                )
            ]
        return signals


class QuantLabVolParityAgent(BaseQuantLabArenaAgent):
    """#36 — Quant-Lab Multi-Asset EWMA Vol-Parity (1/sigma across 5 asset buckets + 5% band + AA6 throttle)."""

    DEFAULT_AGENT_ID = "quantlab_vol_parity"

    def decide_batch(self, snapshot: MarketSnapshot, state: AgentLedgerState) -> List[OrderSignal]:
        mem = self.load_mem()
        interval = int(self.cfg.get("rebalance_interval_days", 5))
        regime, reg_info = classify_spy_regime(
            snapshot,
            stress_rv20=float(self.cfg.get("stress_rv20_threshold", 0.28)),
            stress_ratio=float(self.cfg.get("stress_rv_ratio_threshold", 1.50)),
        )
        prev_regime = str(mem.get("last_regime") or "")
        # Trigger immediate defensive rebalance only when entering/exiting HIGH_STRESS
        regime_flip = bool(prev_regime) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        due, day_idx = self._cadence_due(mem, snapshot, interval, force_rebalance=regime_flip)
        if not due:
            self.save_mem(mem)
            return [
                self.hold_signal(
                    snapshot,
                    reasoning=f"HOLD_QL_VOLPARITY[{regime}]: between {interval}d low-turnover rebalance dates",
                )
            ]

        com = float(self.cfg.get("ewma_com_days", 60.0))
        min_p = int(self.cfg.get("ewma_min_periods", 20))
        ann = float(self.cfg.get("ann_factor", 261.0))
        mom_lb = int(self.cfg.get("lookback_mom_days", 60))
        max_w = float(self.cfg.get("max_weight_per_ticker", 0.195))
        max_gross = float(self.cfg.get("max_gross_exposure", 0.975))
        stress_eq_scale = float(self.cfg.get("stress_equity_scale", 0.50))
        buckets: Dict[str, List[str]] = dict(self.cfg.get("buckets") or {})

        selected: Dict[str, Tuple[str, float]] = {}  # sym -> (bucket_name, sigma_ewma)

        def _metrics(sym: str) -> Tuple[Optional[float], Optional[float]]:
            closes = _strict_prior_closes(snapshot, sym)
            sig = compute_ewma_vol_annualized(closes, com=com, min_periods=min_p, ann_factor=ann)
            ret = compute_return_n(closes, mom_lb)
            return sig, ret

        # Bucket 1: Broad US Equity (lowest EWMA vol among non-vetoed ETFs, preferring positive 60d trend)
        broad_cands = []
        for sym in buckets.get("broad_equity", ["SPY", "QQQ", "DIA", "IWM"]):
            if _has_veto_news(snapshot, sym, self.veto_keywords):
                continue
            sig, ret = _metrics(sym)
            if sig is not None and _get_last_price(snapshot, sym) > 0:
                pos_flag = 0 if (ret is not None and ret >= 0) else 1
                broad_cands.append((pos_flag, sig, sym))
        if broad_cands:
            broad_cands.sort()
            _, sig, sym = broad_cands[0]
            selected[sym] = ("broad_equity", sig)

        # Buckets 2 & 3: Bonds (TLT) & Gold (GLD) — structural diversifiers
        for bname, default_syms in (("bonds", ["TLT"]), ("gold", ["GLD"])):
            for sym in buckets.get(bname, default_syms):
                if sym in selected or _has_veto_news(snapshot, sym, self.veto_keywords):
                    continue
                sig, _ = _metrics(sym)
                if sig is not None and _get_last_price(snapshot, sym) > 0:
                    selected[sym] = (bname, sig)
                    break

        # Bucket 4: Defensive Sector (lowest EWMA vol)
        def_cands = []
        for sym in buckets.get("defensive_sector", ["XLV", "XLP", "XLU", "XLRE"]):
            if sym in selected or _has_veto_news(snapshot, sym, self.veto_keywords):
                continue
            sig, _ = _metrics(sym)
            if sig is not None and _get_last_price(snapshot, sym) > 0:
                def_cands.append((sig, sym))
        if def_cands:
            def_cands.sort()
            sig, sym = def_cands[0]
            selected[sym] = ("defensive_sector", sig)

        # Bucket 5: Cyclical / Growth Sector (highest 60d risk-adjusted momentum > 0)
        cyc_cands = []
        for sym in buckets.get("cyclical_sector", ["XLK", "XLF", "XLI", "XLE", "XLY", "XLC", "XLB", "SMH"]):
            if sym in selected or _has_veto_news(snapshot, sym, self.veto_keywords):
                continue
            sig, ret = _metrics(sym)
            if sig is not None and ret is not None and ret > 0 and _get_last_price(snapshot, sym) > 0:
                cyc_cands.append((-(ret / sig), sym, sig))
        if cyc_cands:
            cyc_cands.sort()
            _, sym, sig = cyc_cands[0]
            selected[sym] = ("cyclical_sector", sig)

        if not selected:
            self.save_mem(mem)
            return [self.hold_signal(snapshot, reasoning=f"HOLD_QL_VOLPARITY[{regime}]: insufficient ETF history")]

        # Inverse-volatility weights (quant-lab 1/sigma core)
        inv_vols = {sym: 1.0 / max(sig, 0.04) for sym, (_b, sig) in selected.items()}
        tot_inv = sum(inv_vols.values())
        raw_w = {sym: (iv / tot_inv) * max_gross for sym, iv in inv_vols.items()}

        # Cap per-ticker weight at max_w and redistribute excess only if not in HIGH_STRESS
        targets: Dict[str, float] = {}
        for sym, w in raw_w.items():
            bname = selected[sym][0]
            eff_w = w
            if regime == "HIGH_STRESS" and bname in ("broad_equity", "cyclical_sector"):
                eff_w = w * stress_eq_scale
            targets[sym] = round(min(max_w, eff_w), 4)

        mem["last_rebalance_date"] = snapshot.trading_date_et
        mem["last_rebalance_idx"] = day_idx
        mem["last_regime"] = regime
        mem["last_regime_info"] = reg_info
        mem["last_targets"] = targets
        self.save_mem(mem)

        return self._emit_banded_rebalance(
            snapshot=snapshot,
            state=state,
            target_weights=targets,
            min_change=float(self.cfg.get("min_change_band", 0.05)),
            stop_pct=float(self.cfg.get("stop_pct", 0.048)),
            reason_prefix="QL_VOLPARITY",
            regime_tag=regime,
        )


class QuantLabRegimeHybridAgent(BaseQuantLabArenaAgent):
    """#37 — Quant-Lab Low-Turnover Regime Hybrid (AA6 vol gate + EWMA risk-adj momentum + sector cap + 5% band)."""

    DEFAULT_AGENT_ID = "quantlab_regime_hybrid"

    def decide_batch(self, snapshot: MarketSnapshot, state: AgentLedgerState) -> List[OrderSignal]:
        mem = self.load_mem()
        interval = int(self.cfg.get("rebalance_interval_days", 10))
        regime, reg_info = classify_spy_regime(
            snapshot,
            stress_rv20=float(self.cfg.get("stress_rv20_threshold", 0.28)),
            stress_ratio=float(self.cfg.get("stress_rv_ratio_threshold", 1.50)),
            sma_days=int(self.cfg.get("sma_trend_days", 50)),
        )
        prev_regime = str(mem.get("last_regime") or "")
        regime_flip = bool(prev_regime) and ((prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        due, day_idx = self._cadence_due(mem, snapshot, interval, force_rebalance=regime_flip)
        if not due:
            self.save_mem(mem)
            return [
                self.hold_signal(
                    snapshot,
                    reasoning=f"HOLD_QL_REGIME[{regime}]: between {interval}d low-turnover rebalance dates",
                )
            ]

        com = float(self.cfg.get("ewma_com_days", 60.0))
        min_p = int(self.cfg.get("ewma_min_periods", 20))
        ann = float(self.cfg.get("ann_factor", 261.0))
        mom_lb = int(self.cfg.get("lookback_mom_days", 60))
        sma_n = int(self.cfg.get("sma_trend_days", 50))
        max_w = float(self.cfg.get("max_weight_per_ticker", 0.195))

        targets: Dict[str, float] = {}

        if regime == "HIGH_STRESS":
            # Defensive flight-to-safety: TLT, GLD, defensive sectors + 40% cash buffer
            def_syms = list(self.cfg.get("stress_defensive_tickers", ["TLT", "GLD", "XLP", "XLU", "XLV"]))
            top_k = int(self.cfg.get("stress_top_n", 4))
            per_w = min(max_w, float(self.cfg.get("stress_weight_per_ticker", 0.15)))
            cands = []
            for sym in def_syms:
                if _has_veto_news(snapshot, sym, self.veto_keywords):
                    continue
                closes = _strict_prior_closes(snapshot, sym)
                sig = compute_ewma_vol_annualized(closes, com=com, min_periods=min_p, ann_factor=ann)
                if sig is not None and _get_last_price(snapshot, sym) > 0:
                    cands.append((sig, sym))
            cands.sort()
            for _sig, sym in cands[:top_k]:
                targets[sym] = round(per_w, 4)
        else:
            # CALM_UP or MID_NEUTRAL: 60d risk-adjusted momentum across liquid universe, max 1/sector, 1/sigma weighted
            sector_map = _load_sector_map()
            top_n = int(self.cfg.get("top_n", 5))
            max_per_sec = int(self.cfg.get("max_per_sector", 1))
            gross_cap = float(
                self.cfg.get("calm_gross_cap", 0.975)
                if regime == "CALM_UP"
                else self.cfg.get("mid_gross_cap", 0.80)
            )
            scored = []
            for sym in sorted(set(UNIVERSE)):
                if _has_veto_news(snapshot, sym, self.veto_keywords):
                    continue
                if _get_last_price(snapshot, sym) <= 0:
                    continue
                closes = _strict_prior_closes(snapshot, sym)
                sig = compute_ewma_vol_annualized(closes, com=com, min_periods=min_p, ann_factor=ann)
                ret = compute_return_n(closes, mom_lb)
                sma50 = compute_sma(closes, sma_n)
                if sig is None or ret is None or sma50 is None:
                    continue
                if ret <= 0.0 or closes[-1] < sma50:
                    continue
                scored.append((-(ret / max(sig, 0.05)), sym, sig))

            scored.sort()
            picked: List[Tuple[str, float]] = []
            sec_counts: Dict[str, int] = {}
            for _neg_score, sym, sig in scored:
                sec = sector_map.get(sym, f"OTHER_{sym}")
                if sec_counts.get(sec, 0) >= max_per_sec:
                    continue
                picked.append((sym, sig))
                sec_counts[sec] = sec_counts.get(sec, 0) + 1
                if len(picked) >= top_n:
                    break

            if picked:
                inv_vols = {sym: 1.0 / max(sig, 0.05) for sym, sig in picked}
                tot_inv = sum(inv_vols.values())
                for sym, iv in inv_vols.items():
                    targets[sym] = round(min(max_w, (iv / tot_inv) * gross_cap), 4)

        mem["last_rebalance_date"] = snapshot.trading_date_et
        mem["last_rebalance_idx"] = day_idx
        mem["last_regime"] = regime
        mem["last_regime_info"] = reg_info
        mem["last_targets"] = targets
        self.save_mem(mem)

        return self._emit_banded_rebalance(
            snapshot=snapshot,
            state=state,
            target_weights=targets,
            min_change=float(self.cfg.get("min_change_band", 0.05)),
            stop_pct=float(self.cfg.get("stop_pct", 0.048)),
            reason_prefix="QL_REGIME",
            regime_tag=regime,
        )
