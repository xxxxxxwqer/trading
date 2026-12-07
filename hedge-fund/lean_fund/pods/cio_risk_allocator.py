"""Central CIO Capital Allocator, Cross-Pod Order Netting, and Portfolio Drawdown Throttle.

Turns independent strategy "Pods" into a unified Multi-Strategy Automated Hedge Fund:
  1. Allocates Master Capital across low-correlation Core (US ETFs) and Satellite (FX/Futures) Pods.
  2. Nets overlapping/opposing exposures across Pods before sending orders to the broker (saves fees/spread).
  3. Enforces portfolio-level Gross/Net Leverage caps and Single-Instrument exposure limits.
  4. Applies continuous Drawdown Throttling (-5% -> 50% risk, -10% -> 25% / Kill-Switch halt).
  5. Suppresses tiny churn via Garleanu-Pedersen No-Trade Band.

100% pure Python stdlib — runs identically inside QuantConnect LEAN, local backtests, or live KIS/IBKR bots.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class CIOConfig:
    pod_budgets: Dict[str, float] = field(
        default_factory=lambda: {
            "pod_etf_vol_parity": 0.45,
            "pod_risk_parity_3": 0.25,
            "pod_fx_futures_trend": 0.30,
        }
    )
    max_single_asset_weight: float = 0.35
    max_gross_leverage: float = 1.25
    dd_warn_threshold: float = -0.05      # -5% portfolio DD -> cut risk budget to dd_warn_scale
    dd_warn_scale: float = 0.50
    dd_hard_threshold: float = -0.10      # -10% portfolio DD -> defensive kill-switch scale
    dd_hard_scale: float = 0.25
    hard_flatten_on_breach: bool = False  # True -> flatten all to 0% cash on -10% breach
    no_trade_band: float = 0.03           # Ignore weight drift <= 3% unless sign flip or full exit


@dataclass
class NettedAllocation:
    final_weights: Dict[str, float]
    raw_gross_before_netting: float
    netted_gross: float
    netting_saved_weight: float
    dd_scale: float
    risk_state: str
    order_deltas: Dict[str, float]
    notes: List[str] = field(default_factory=list)


class CIORiskAllocator:
    """Master Book risk manager & cross-pod order netter."""

    def __init__(self, config: CIOConfig | None = None) -> None:
        self.cfg = config or CIOConfig()
        self.peak_equity: float = 0.0

    def update_equity_and_get_scale(self, current_equity: float) -> Tuple[float, str, float]:
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
        if self.peak_equity <= 0:
            return 1.0, "NORMAL", 0.0
        dd = (current_equity / self.peak_equity) - 1.0
        if dd <= self.cfg.dd_hard_threshold:
            if self.cfg.hard_flatten_on_breach:
                return 0.0, "KILL_SWITCH_FLAT", dd
            return self.cfg.dd_hard_scale, "HARD_THROTTLE", dd
        if dd <= self.cfg.dd_warn_threshold:
            return self.cfg.dd_warn_scale, "WARN_THROTTLE", dd
        return 1.0, "NORMAL", dd

    def allocate(
        self,
        pod_targets: Dict[str, Dict[str, float]],
        current_weights: Dict[str, float],
        current_equity: float,
    ) -> NettedAllocation:
        dd_scale, risk_state, dd = self.update_equity_and_get_scale(current_equity)
        notes: List[str] = [f"risk_state={risk_state}(dd={dd*100:.2f}%,scale={dd_scale:.2f}x)"]

        # 1. Aggregate across Pods using budget weights (measuring gross before netting!)
        raw_gross_before_netting = 0.0
        netted: Dict[str, float] = {}
        for pod_id, w_map in sorted(pod_targets.items()):
            budget = self.cfg.pod_budgets.get(pod_id, 0.0)
            if budget <= 0.0:
                continue
            for sym, w in w_map.items():
                contrib = budget * float(w) * dd_scale
                raw_gross_before_netting += abs(contrib)
                netted[sym] = netted.get(sym, 0.0) + contrib

        # 2. Enforce per-asset exposure cap
        capped: Dict[str, float] = {}
        for sym, w in netted.items():
            if abs(w) < 1e-4:
                continue
            cap = self.cfg.max_single_asset_weight
            if abs(w) > cap:
                notes.append(f"cap:{sym}({w*100:+.1f}%->{cap*100 if w>0 else -cap*100:+.1f}%)")
                w = cap if w > 0 else -cap
            capped[sym] = w

        # 3. Enforce portfolio-level gross leverage cap
        netted_gross = sum(abs(v) for v in capped.values())
        if netted_gross > self.cfg.max_gross_leverage and netted_gross > 1e-9:
            ratio = self.cfg.max_gross_leverage / netted_gross
            notes.append(f"gross_cap:{netted_gross*100:.1f}%->{self.cfg.max_gross_leverage*100:.1f}%")
            capped = {s: v * ratio for s, v in capped.items()}
            netted_gross = self.cfg.max_gross_leverage

        # 4. Apply Garleanu-Pedersen No-Trade Band against current live portfolio weights
        band = self.cfg.no_trade_band
        final_w: Dict[str, float] = {}
        all_syms = sorted(set(current_weights.keys()) | set(capped.keys()))
        order_deltas: Dict[str, float] = {}

        for sym in all_syms:
            cur = float(current_weights.get(sym, 0.0))
            tgt = float(capped.get(sym, 0.0))
            sign_flip = (cur * tgt) < 0
            full_exit = abs(cur) > 1e-4 and abs(tgt) <= 1e-4
            fresh_entry = abs(cur) <= 1e-4 and abs(tgt) >= max(0.01, band * 0.5)
            exceeds_band = abs(tgt - cur) > band

            if sign_flip or full_exit or fresh_entry or exceeds_band:
                eff = tgt
            else:
                eff = cur  # Hold inside no-trade band to save brokerage commissions

            if abs(eff) > 1e-4:
                final_w[sym] = round(eff, 5)
            delta = eff - cur
            if abs(delta) > 1e-4:
                order_deltas[sym] = round(delta, 5)

        saved = max(0.0, raw_gross_before_netting - netted_gross)
        return NettedAllocation(
            final_weights=final_w,
            raw_gross_before_netting=round(raw_gross_before_netting, 5),
            netted_gross=round(netted_gross, 5),
            netting_saved_weight=round(saved, 5),
            dd_scale=dd_scale,
            risk_state=risk_state,
            order_deltas=order_deltas,
            notes=notes,
        )
