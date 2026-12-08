# ==============================================================================
# QuantConnect Single-File Verification: Live Virtual Hedge Fund CORE (60/40)
# ==============================================================================
# Copy-paste this ENTIRE file into QuantConnect Web IDE `main.py` and click Play!
#
# Purpose:
#   Independent cross-verification of our LIVE Virtual Hedge Fund Core
#   (https://xxxxxxwqer.github.io/trading/fund/) on QuantConnect's institutional
#   Total-Return ETF data & Interactive Brokers fee/slippage model (2005-2026):
#     - Pod 1 (60%): US ETF EWMA 1/sigma Vol-Parity (SPY/QQQ/TLT/GLD/XLK)
#                    + AA6 SPY stress throttle (halves equity sleeves in HIGH_STRESS)
#     - Pod 2 (40%): Defensive Risk Parity 3 (SPY/TLT/GLD scaled to 10% target vol)
#     - Central CIO: 35% single-asset cap, 100% gross cap, 3% No-Trade Band,
#                    -5% DD -> 0.50x risk throttle, -10% DD -> 0.25x risk throttle
#     - Capital    : $100,000 cash account (identical to live Virtual Hedge Fund)
# ==============================================================================

# region imports
from AlgorithmImports import *
# endregion

import math
import statistics
from typing import Dict, List, Optional


def _ewma_vol(closes: List[float], com: float = 60.0, min_periods: int = 20) -> Optional[float]:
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
    decay = 1.0 - alpha
    num = den = 0.0
    for r in rets:
        num = decay * num + r * r
        den = decay * den + 1.0
    var = (num / den) if den > 0 else 0.0
    return math.sqrt(261.0 * var) if var > 1e-12 else None


def _realized_vol(closes: List[float], window: int) -> Optional[float]:
    if len(closes) < window + 1:
        return None
    sl = closes[-(window + 1) :]
    rets = [math.log(sl[i] / sl[i - 1]) for i in range(1, len(sl)) if sl[i] > 0 and sl[i - 1] > 0]
    if len(rets) < max(5, window - 2):
        return None
    m = sum(rets) / len(rets)
    var = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
    return math.sqrt(252.0 * max(0.0, var))


def _classify_spy_regime(spy_closes: List[float]) -> str:
    rv20 = _realized_vol(spy_closes, 20)
    rv60 = _realized_vol(spy_closes, 60)
    if rv20 is None:
        return "MID_NEUTRAL"
    sma50 = (sum(spy_closes[-50:]) / 50.0) if len(spy_closes) >= 50 else None
    last_c = spy_closes[-1]
    ratio = (rv20 / rv60) if (rv60 and rv60 > 1e-6) else None
    below50 = bool(sma50 and last_c < sma50)
    if rv20 >= 0.28 or (ratio is not None and ratio >= 1.50) or (below50 and rv20 >= 0.22):
        return "HIGH_STRESS"
    if not below50 and rv20 < 0.20 and (ratio is None or ratio < 1.30):
        return "CALM_UP"
    return "MID_NEUTRAL"


class VirtualHedgeFundCoreVerification(QCAlgorithm):
    """Exact 1:1 mirror of live Virtual Hedge Fund Core v1.2 (60/40 + BIL 3% band + 5-trading-day cadence + 8bp cost)."""

    def initialize(self) -> None:
        # BIL (1-3M T-Bill ETF) listed May 2007 -> start Sep 2007 for exact 19.2y v1.2 parity
        self.set_start_date(2007, 9, 4)
        self.set_end_date(2026, 12, 4)
        self.set_cash(100_000)

        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.CASH)

        self.tickers = ["SPY", "QQQ", "TLT", "GLD", "XLK"]
        self.cash_sweep_ticker = "BIL"
        self.syms: Dict[str, Symbol] = {}
        for tkr in self.tickers + [self.cash_sweep_ticker]:
            eq = self.add_equity(tkr, Resolution.DAILY)
            eq.set_data_normalization_mode(DataNormalizationMode.TOTAL_RETURN)
            # Match live config.json realistic Korean kr_event / conservative IBKR friction: 8bp per side
            eq.set_slippage_model(ConstantSlippageModel(0.0008))
            self.syms[tkr] = eq.symbol
        self.set_benchmark(self.syms["SPY"])

        self.set_warm_up(260, Resolution.DAILY)

        self._peak_eq = 100_000.0
        self._last_regime = "MID_NEUTRAL"
        self._last_risk_state = "NORMAL"
        self._trading_day_idx = 0
        self._last_reb_day_idx: Optional[int] = None
        self._throttle_days = 0
        self._prev_eq: Optional[float] = None
        self._prev_spy: Optional[float] = None
        self._fund_rets: List[float] = []
        self._spy_rets: List[float] = []

        # Daily open check matches live engine.py EXACTLY: rebalances on Day 0, every 5 trading days,
        # on HIGH_STRESS flip, or on CIO Drawdown Throttle state transition (no Monday-holiday drift!)
        self.schedule.on(
            self.date_rules.every_day(self.syms["SPY"]),
            self.time_rules.after_market_open(self.syms["SPY"], 30),
            self.daily_open_step,
        )
        # Daily EOD performance stats tracker
        self.schedule.on(
            self.date_rules.every_day(self.syms["SPY"]),
            self.time_rules.before_market_close(self.syms["SPY"], 5),
            self.record_daily_stats,
        )

    def _pull_prior_closes(self, lookback: int = 252) -> Dict[str, List[float]]:
        out: Dict[str, List[float]] = {}
        for tkr, sym in self.syms.items():
            bars = self.history[TradeBar](sym, lookback, Resolution.DAILY)
            vals = [float(b.close) for b in bars if b.close > 0]
            if vals:
                out[tkr] = vals
        return out

    def _risk_state_and_scale(self, equity: float) -> tuple[str, float]:
        if equity > self._peak_eq:
            self._peak_eq = equity
        dd = (equity / self._peak_eq) - 1.0 if self._peak_eq > 0 else 0.0
        if dd <= -0.10:
            return "HARD_THROTTLE", 0.25
        if dd <= -0.05:
            return "WARN_THROTTLE", 0.50
        return "NORMAL", 1.0

    def _compute_cio_targets(self, closes: Dict[str, List[float]], dd_scale: float) -> tuple[Dict[str, float], str]:
        regime = _classify_spy_regime(closes.get("SPY", []))

        # Pod 1 (60%): ETF Vol-Parity with AA6 HIGH_STRESS equity throttle
        inv1: Dict[str, float] = {}
        for s in self.tickers:
            sig = _ewma_vol(closes.get(s, []))
            if sig and sig > 0.02:
                mult = 0.45 if (regime == "HIGH_STRESS" and s in ("SPY", "QQQ", "XLK")) else 1.0
                inv1[s] = mult / sig
        w1: Dict[str, float] = {}
        if inv1:
            t1 = sum(inv1.values())
            w1 = {s: min(0.35, (v / t1) * 0.98) for s, v in inv1.items()}

        # Pod 2 (40%): Defensive Risk Parity 3 (SPY/TLT/GLD at 10% target vol)
        vols2: Dict[str, float] = {}
        inv2: Dict[str, float] = {}
        for s in ("SPY", "TLT", "GLD"):
            rv = _realized_vol(closes.get(s, []), 20)
            if rv and rv > 0.02:
                vols2[s] = rv
                inv2[s] = 1.0 / rv
        w2: Dict[str, float] = {}
        if len(inv2) == 3:
            t2 = sum(inv2.values())
            base = {s: v / t2 for s, v in inv2.items()}
            est_v = sum(base[s] * vols2[s] for s in base)
            sc = min(1.0, 0.10 / max(est_v, 0.02))
            w2 = {s: base[s] * sc for s in base}

        # CIO Aggregation + Caps + Drawdown Scale
        netted: Dict[str, float] = {}
        for s in self.tickers:
            w = (0.60 * w1.get(s, 0.0) + 0.40 * w2.get(s, 0.0)) * dd_scale
            if w > 0.005:
                netted[s] = min(0.35, w)

        gross = sum(netted.values())
        if gross > 1.0 and gross > 1e-9:
            netted = {s: v / gross for s, v in netted.items()}
        return netted, regime

    def daily_open_step(self) -> None:
        if self.is_warming_up:
            return
        day_i = self._trading_day_idx
        self._trading_day_idx += 1

        eq = float(self.portfolio.total_portfolio_value)
        if eq <= 0:
            return
        risk_state, dd_scale = self._risk_state_and_scale(eq)
        if risk_state != "NORMAL":
            self._throttle_days += 1

        closes = self._pull_prior_closes(252)
        if len(closes.get("SPY", [])) < 62:
            return
        regime = _classify_spy_regime(closes["SPY"])
        is_inc = day_i == 0
        regime_flip = (not is_inc) and ((self._last_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        risk_changed = (not is_inc) and (risk_state != self._last_risk_state)
        cadence_due = is_inc or self._last_reb_day_idx is None or ((day_i - self._last_reb_day_idx) >= 5)

        if not (cadence_due or regime_flip or risk_changed):
            self._last_regime = regime
            self._last_risk_state = risk_state
            return

        self._last_reb_day_idx = day_i
        targets, regime = self._compute_cio_targets(closes, dd_scale)
        self._last_regime = regime
        self._last_risk_state = risk_state

        # Current weights (risky + BIL)
        cur_w: Dict[str, float] = {}
        for tkr, sym in self.syms.items():
            if sym in self.portfolio and self.portfolio[sym].invested:
                cur_w[tkr] = float(self.portfolio[sym].holdings_value) / eq

        # 3% Garleanu-Pedersen No-Trade Band on risky ETFs + 5% band on BIL T-Bill cash sweep
        band = 0.03
        to_sell: List[tuple[str, float]] = []
        to_buy: List[tuple[str, float]] = []
        eff_risky_gross = 0.0
        for tkr in self.tickers:
            cw = cur_w.get(tkr, 0.0)
            tw = targets.get(tkr, 0.0)
            full_exit = cw > 1e-4 and tw <= 1e-4
            fresh = cw <= 1e-4 and tw >= 0.015
            if full_exit or fresh or abs(tw - cw) > band:
                eff_risky_gross += tw
                if tw < cw:
                    to_sell.append((tkr, tw))
                else:
                    to_buy.append((tkr, tw))
            else:
                eff_risky_gross += cw

        # Sweep remaining uninvested cash into BIL (1-3M US T-Bill ETF) up to 99% total
        bil_cur = cur_w.get(self.cash_sweep_ticker, 0.0)
        bil_tgt = max(0.0, 0.99 - eff_risky_gross)
        if abs(bil_tgt - bil_cur) > 0.03 or (bil_cur < 1e-4 and bil_tgt >= 0.02) or bil_tgt < 0.02:
            eff_bil = bil_tgt if bil_tgt >= 0.02 else 0.0
            if eff_bil < bil_cur:
                to_sell.append((self.cash_sweep_ticker, eff_bil))
            elif eff_bil > bil_cur:
                to_buy.append((self.cash_sweep_ticker, eff_bil))

        for tkr, tw in to_sell:
            sym = self.syms[tkr]
            if tw <= 1e-4:
                self.liquidate(sym, tag=f"CORE_EXIT[{regime}|{risk_state}]")
            else:
                self.set_holdings(sym, tw, tag=f"CORE_TRIM[{regime}|{risk_state}]")

        for tkr, tw in to_buy:
            sym = self.syms[tkr]
            # Keep 1% cash buffer in CASH account to avoid rounding/commission buying-power rejections
            self.set_holdings(sym, tw * 0.99, tag=f"CORE_BUY[{regime}|{risk_state}]")

    def record_daily_stats(self) -> None:
        if self.is_warming_up:
            return
        eq = float(self.portfolio.total_portfolio_value)
        if self._prev_eq and self._prev_eq > 0:
            self._fund_rets.append((eq / self._prev_eq) - 1.0)
        self._prev_eq = eq

        spy_sym = self.syms["SPY"]
        if spy_sym in self.securities and self.securities[spy_sym].price > 0:
            sp = float(self.securities[spy_sym].price)
            if self._prev_spy and self._prev_spy > 0:
                self._spy_rets.append((sp / self._prev_spy) - 1.0)
            self._prev_spy = sp

    @staticmethod
    def _stats(rets: List[float]) -> tuple[float, float, float, float]:
        if len(rets) < 20:
            return 0.0, 0.0, 0.0, 0.0
        eq = peak = 1.0
        mdd = 0.0
        for r in rets:
            eq *= 1.0 + r
            if eq > peak:
                peak = eq
            dd = (eq / peak) - 1.0
            if dd < mdd:
                mdd = dd
        yrs = len(rets) / 252.0
        cagr = ((eq ** (1.0 / yrs)) - 1.0) * 100.0 if yrs > 0 else 0.0
        sd = statistics.stdev(rets)
        sr = (statistics.mean(rets) / sd * math.sqrt(252.0)) if sd > 1e-12 else 0.0
        vol = sd * math.sqrt(252.0) * 100.0
        return cagr, sr, mdd * 100.0, vol

    def on_end_of_algorithm(self) -> None:
        cagr, sr, mdd, vol = self._stats(self._fund_rets)
        s_cagr, s_sr, s_mdd, _ = self._stats(self._spy_rets)
        self.set_runtime_statistic("Core CAGR / SR", f"{cagr:+.2f}% / {sr:+.2f}")
        self.set_runtime_statistic("Core MDD / Vol", f"{mdd:.1f}% / {vol:.1f}%")
        self.set_runtime_statistic("SPY CAGR / SR", f"{s_cagr:+.2f}% / {s_sr:+.2f}")
        self.set_runtime_statistic("SPY MDD", f"{s_mdd:.1f}%")
        self.set_runtime_statistic("Throttle Days", str(self._throttle_days))
        self.debug(
            f"CORE VERIFICATION (2005-2026) | Fund: CAGR {cagr:+.2f}%, SR {sr:+.2f}, MDD {mdd:.2f}%, Vol {vol:.1f}% "
            f"| SPY: CAGR {s_cagr:+.2f}%, SR {s_sr:+.2f}, MDD {s_mdd:.2f}% | ThrottleDays={self._throttle_days}"
        )
