# ==============================================================================
# QuantConnect Single-File Research Script (v2): FX & Futures Satellite Gate Test
# ==============================================================================
# Copy-paste this ENTIRE file into QuantConnect Web IDE `main.py` and click
# "Backtest". Zero external files or imports needed.
#
# Key v2 institutional fixes (verified after v1 diagnostic run):
#   1. EXPLICIT NOTIONAL CONTRACT SIZING (`price * contract_multiplier`) instead
#      of margin-scaled `set_holdings` -> eliminates accidental 15x futures leverage!
#   2. CME Currency Futures (`6E` EUR, `6J` JPY, `6B` GBP, `6A` AUD) replace OANDA
#      spot FX -> eliminates IBKR Forex Market-on-Close rejections AND captures real
#      interest-rate carry directly inside CME futures roll yield!
#   3. Typed `self.history[TradeBar]` per symbol -> zero mixed-type DataFrame errors.
#   4. $5,000,000 virtual research capital -> smooth integer contract sizing across
#      all 9 full-size CME/COMEX/NYMEX/CBOT continuous contracts (micro futures
#      launched 2019-2021; live small accounts swap in MES/MNQ/MGC/M6E/M6J).
#
# Deployment Gate (printed cleanly in BOTH Cloud Terminal & Logs at completion):
#   - GATE 1: Real QC Satellite Net-of-Cost Sharpe >= 0.50
#   - GATE 2: Blended Portfolio (75% ETF Core + 25% Satellite) Sharpe > Core-Only Sharpe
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


def _multi_horizon_tsmom(closes: List[float]) -> Optional[float]:
    """Moskowitz-Ooi-Pedersen multi-horizon ensemble signal in [-1.0, +1.0], skipping noisy last 2 bars."""
    if len(closes) < 256:
        return None
    c_ref = closes[-3]
    c_last = closes[-1]
    if c_ref <= 0 or c_last <= 0:
        return None

    horizons = (21, 63, 126, 252)
    votes: List[float] = []
    for h in horizons:
        c_old = closes[-(h + 3)]
        if c_old <= 0:
            return None
        r = (c_ref / c_old) - 1.0
        scaled = r / (0.04 * math.sqrt(h / 21.0))
        votes.append(math.tanh(scaled))

    raw_score = sum(votes) / len(votes)
    sma50 = sum(closes[-50:]) / 50.0
    if raw_score > 0.20 and c_last > sma50:
        return min(1.0, raw_score)
    if raw_score < -0.20 and c_last < sma50:
        return max(-1.0, raw_score)
    return 0.0


class FXFuturesSatelliteResearch(QCAlgorithm):
    """Single-file QuantConnect Gate Test (v2) — 9 Roll-Adjusted CME FX & Macro Futures at True 1x Notional Vol Target."""

    # "SATELLITE_ONLY" (default for Gate 1+2) | "CORE_ONLY" | "BLENDED_75_25"
    MODE = "SATELLITE_ONLY"

    def initialize(self) -> None:
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2026, 12, 1)
        self.set_cash(5_000_000)

        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)

        # 1. Core US ETFs (Total-Return adjusted for shadow Core comparison)
        self.core_tickers = ["SPY", "QQQ", "TLT", "GLD", "XLK"]
        self.core_syms: Dict[str, Symbol] = {}
        for tkr in self.core_tickers:
            eq = self.add_equity(tkr, Resolution.DAILY)
            eq.set_data_normalization_mode(DataNormalizationMode.TOTAL_RETURN)
            self.core_syms[tkr] = eq.symbol
        self.set_benchmark(self.core_syms["SPY"])

        # 2. All 9 Satellite Markets as Institutional Roll-Adjusted Futures (FX Carry + Macro Trend)
        fut_defs = {
            # FX Majors (CME Currency Futures — include real interest-rate carry!)
            "6E": (Futures.Currencies.EUR, Market.CME),
            "6J": (Futures.Currencies.JPY, Market.CME),
            "6B": (Futures.Currencies.GBP, Market.CME),
            "6A": (Futures.Currencies.AUD, Market.CME),
            # Equity Index, Metals, Energy, Rates Futures
            "ES": (Futures.Indices.SP_500_E_MINI, Market.CME),
            "NQ": (Futures.Indices.NASDAQ_100_E_MINI, Market.CME),
            "GC": (Futures.Metals.GOLD, Market.COMEX),
            "CL": (Futures.Energy.CRUDE_OIL_WTI, Market.NYMEX),
            "ZN": (Futures.Financials.Y_10_TREASURY_NOTE, Market.CBOT),
        }
        self.fut_objs: Dict[str, Future] = {}
        self.sat_syms: Dict[str, Symbol] = {}
        for alias, (root, mkt) in fut_defs.items():
            fut = self.add_future(
                root,
                resolution=Resolution.DAILY,
                market=mkt,
                data_mapping_mode=DataMappingMode.OPEN_INTEREST,
                data_normalization_mode=DataNormalizationMode.BACKWARDS_RATIO,
                contract_depth_offset=0,
            )
            fut.set_filter(0, 90)
            self.fut_objs[alias] = fut
            self.sat_syms[alias] = fut.symbol

        self.set_warm_up(270, Resolution.DAILY)

        self._week_counter = 0
        self._last_targets: Dict[str, float] = {}
        self._pending_rolls: Dict[Symbol, int] = {}
        self._prev_eq: Optional[float] = None
        self._algo_daily_rets: List[float] = []
        self._notional_lev_samples: List[float] = []
        self._core_shadow_w: Dict[str, float] = {}
        self._core_prev_px: Dict[str, float] = {}
        self._core_shadow_rets: List[float] = []
        self._peak_eq = 5_000_000.0

        self.schedule.on(
            self.date_rules.every(DayOfWeek.MONDAY),
            self.time_rules.after_market_open("SPY", 30),
            self.on_weekly_schedule,
        )
        self.schedule.on(
            self.date_rules.every_day("SPY"),
            self.time_rules.before_market_close("SPY", 5),
            self.record_daily_stats,
        )

    def _pull_tradebar_closes(self, symbols_dict: Dict[str, Symbol], lookback: int = 265) -> Dict[str, List[float]]:
        out: Dict[str, List[float]] = {}
        for alias, sym in symbols_dict.items():
            bars = self.history[TradeBar](sym, lookback, Resolution.DAILY)
            vals = [float(b.close) for b in bars if b.close > 0]
            if vals:
                out[alias] = vals
        return out

    def _compute_core_weights(self, core_closes: Dict[str, List[float]]) -> Dict[str, float]:
        """Exact mirror of live Virtual Hedge Fund Core (60% ETF Vol-Parity + 40% Risk Parity 3)."""
        spy_c = core_closes.get("SPY", [])
        rv20 = _realized_vol(spy_c, 20)
        rv60 = _realized_vol(spy_c, 60)
        sma50 = (sum(spy_c[-50:]) / 50.0) if len(spy_c) >= 50 else None
        ratio = (rv20 / rv60) if (rv20 and rv60 and rv60 > 1e-6) else None
        below50 = bool(spy_c and sma50 and spy_c[-1] < sma50)
        high_stress = bool(
            rv20 is not None and (rv20 >= 0.28 or (ratio is not None and ratio >= 1.50) or (below50 and rv20 >= 0.22))
        )

        inv1: Dict[str, float] = {}
        for s in self.core_tickers:
            sig = _ewma_vol(core_closes.get(s, []))
            if sig and sig > 0.02:
                mult = 0.45 if (high_stress and s in ("SPY", "QQQ", "XLK")) else 1.0
                inv1[s] = mult / sig
        w1 = {}
        if inv1:
            t1 = sum(inv1.values())
            w1 = {s: min(0.35, (v / t1) * 0.98) for s, v in inv1.items()}

        vols2, inv2 = {}, {}
        for s in ("SPY", "TLT", "GLD"):
            rv = _realized_vol(core_closes.get(s, []), 20)
            if rv and rv > 0.02:
                vols2[s] = rv
                inv2[s] = 1.0 / rv
        w2 = {}
        if len(inv2) == 3:
            t2 = sum(inv2.values())
            base = {s: v / t2 for s, v in inv2.items()}
            est_v = sum(base[s] * vols2[s] for s in base)
            sc = min(1.0, 0.10 / max(est_v, 0.02))
            w2 = {s: base[s] * sc for s in base}

        comb: Dict[str, float] = {}
        for s in self.core_tickers:
            w = 0.60 * w1.get(s, 0.0) + 0.40 * w2.get(s, 0.0)
            if w > 0.005:
                comb[s] = min(0.35, w)
        return comb

    def _compute_satellite_weights(self, sat_closes: Dict[str, List[float]]) -> Dict[str, float]:
        """Multi-Horizon TSMOM + 1/sigma Notional Volatility Targeting across 9 CME FX & Macro Futures."""
        n_assets = len(self.sat_syms)
        raw: Dict[str, float] = {}
        for alias in self.sat_syms:
            closes = sat_closes.get(alias, [])
            sig_dir = _multi_horizon_tsmom(closes)
            vol = _ewma_vol(closes, com=60.0, min_periods=20)
            if sig_dir is None or vol is None or vol < 0.02 or abs(sig_dir) < 0.05:
                continue
            # True Notional weight targeting ~10% annualized vol (hard cap 25% notional per contract)
            w = sig_dir * min(0.25, (0.10 / vol) / max(1, n_assets) * 2.2)
            raw[alias] = w

        # Strict portfolio gross notional leverage cap = 1.25x
        gross = sum(abs(v) for v in raw.values())
        max_gross = 1.25
        if gross > max_gross and gross > 1e-9:
            raw = {k: v * (max_gross / gross) for k, v in raw.items()}
        return raw

    def _set_notional_future_target(self, alias: str, target_notional_weight: float, equity: float) -> None:
        """Explicit notional-based integer contract sizing: qty = round((w * equity) / (price * multiplier))."""
        fut = self.fut_objs[alias]
        mapped = fut.mapped
        if mapped is None or not self.securities.contains_key(mapped):
            return
        sec = self.securities[mapped]
        if not sec.is_tradable or not sec.has_data or sec.price <= 0:
            return
        mult = float(sec.symbol_properties.contract_multiplier)
        if mult <= 0:
            return
        notional_per_contract = float(sec.price) * mult
        # Hard single-contract notional safety clamp (<= 30% of equity)
        clamped_w = max(-0.30, min(0.30, target_notional_weight))
        target_qty = int(round((clamped_w * equity) / notional_per_contract))

        # Liquidate any stale non-mapped contracts of this root first
        for kvp in self.portfolio:
            sym = kvp.key
            holding = kvp.value
            if holding.invested and sym.security_type == SecurityType.FUTURE and sym.canonical == fut.symbol and sym != mapped:
                self.liquidate(sym, tag="STALE_CONTRACT_EXIT")

        cur_qty = int(self.portfolio[mapped].quantity) if mapped in self.portfolio else 0
        delta_qty = target_qty - cur_qty
        if delta_qty != 0:
            self.market_order(mapped, delta_qty, tag=f"{self.MODE}_{alias}")

    def on_symbol_changed_events(self, symbol_changed_events: SymbolChangedEvents) -> None:
        """Roll open continuous futures safely: exit old contract immediately, enter new contract once it has price data."""
        for canonical, changed in symbol_changed_events.items():
            old_sym = changed.old_symbol
            new_sym = changed.new_symbol
            if old_sym in self.portfolio and self.portfolio[old_sym].invested:
                qty = int(self.portfolio[old_sym].quantity)
                self.liquidate(old_sym, tag="FUT_ROLL_EXIT")
                if qty != 0:
                    if new_sym in self.securities and self.securities[new_sym].has_data and self.securities[new_sym].price > 0:
                        self.market_order(new_sym, qty, tag="FUT_ROLL_ENTER")
                    else:
                        self._pending_rolls[new_sym] = qty

    def on_data(self, slice: Slice) -> None:
        if self.is_warming_up or not self._pending_rolls:
            return
        for sym in list(self._pending_rolls.keys()):
            if sym in self.securities and self.securities[sym].has_data and self.securities[sym].price > 0 and self.securities[sym].is_tradable:
                qty = self._pending_rolls.pop(sym)
                if qty != 0:
                    self.market_order(sym, qty, tag="FUT_ROLL_ENTER")

    def on_weekly_schedule(self) -> None:
        if self.is_warming_up:
            return
        self._week_counter += 1

        # Always update shadow Core weekly
        core_closes = self._pull_tradebar_closes(self.core_syms, lookback=85)
        core_w = self._compute_core_weights(core_closes)
        if core_w:
            self._core_shadow_w = core_w

        # Rebalance Satellite bi-weekly (every 2 weeks) to keep turnover low
        if self._week_counter % 2 != 1 and self.MODE == "SATELLITE_ONLY":
            return

        sat_closes = self._pull_tradebar_closes(self.sat_syms, lookback=265)
        sat_w = self._compute_satellite_weights(sat_closes)

        desired: Dict[str, float] = {}
        if self.MODE == "SATELLITE_ONLY":
            desired = dict(sat_w)
        elif self.MODE == "CORE_ONLY":
            desired = dict(core_w)
        else:
            for s, w in core_w.items():
                desired[s] = desired.get(s, 0.0) + 0.75 * w
            for s, w in sat_w.items():
                desired[s] = desired.get(s, 0.0) + 0.25 * w

        eq = float(self.portfolio.total_portfolio_value)
        if eq > self._peak_eq:
            self._peak_eq = eq
        dd = (eq / self._peak_eq) - 1.0 if self._peak_eq > 0 else 0.0
        dd_scale = 1.0
        if self.MODE != "SATELLITE_ONLY":
            if dd <= -0.10:
                dd_scale = 0.25
            elif dd <= -0.05:
                dd_scale = 0.50
        desired = {k: v * dd_scale for k, v in desired.items()}

        band = 0.04
        all_aliases = sorted(set(self._last_targets.keys()) | set(desired.keys()))
        for alias in all_aliases:
            old_w = self._last_targets.get(alias, 0.0)
            new_w = desired.get(alias, 0.0)
            sign_flip = (old_w * new_w) < 0
            full_exit = abs(old_w) > 1e-4 and abs(new_w) <= 1e-4
            fresh = abs(old_w) <= 1e-4 and abs(new_w) >= 0.02
            if not (sign_flip or full_exit or fresh or abs(new_w - old_w) > band):
                continue

            if alias in self.fut_objs:
                self._set_notional_future_target(alias, new_w, eq)
            elif alias in self.core_syms:
                sym = self.core_syms[alias]
                if abs(new_w) < 1e-4:
                    self.liquidate(sym, tag="CORE_EXIT")
                else:
                    self.set_holdings(sym, new_w, tag="CORE_TARGET")

            if abs(new_w) < 1e-4:
                self._last_targets.pop(alias, None)
            else:
                self._last_targets[alias] = new_w

    def record_daily_stats(self) -> None:
        if self.is_warming_up:
            return
        eq = float(self.portfolio.total_portfolio_value)
        if self._prev_eq and self._prev_eq > 0:
            self._algo_daily_rets.append((eq / self._prev_eq) - 1.0)
        self._prev_eq = eq

        # Measure true actual notional leverage for verification
        if eq > 0:
            gross_notional = 0.0
            for kvp in self.portfolio:
                h = kvp.value
                if h.invested:
                    mult = float(self.securities[kvp.key].symbol_properties.contract_multiplier)
                    gross_notional += abs(float(h.quantity) * float(h.price) * mult)
            self._notional_lev_samples.append(gross_notional / eq)

        # Shadow Core daily return using real QC total-return ETF prices
        cur_px: Dict[str, float] = {}
        for alias, sym in self.core_syms.items():
            if sym in self.securities and self.securities[sym].price > 0:
                cur_px[alias] = float(self.securities[sym].price)
        if self._core_prev_px and self._core_shadow_w:
            r_core = 0.0
            for alias, w in self._core_shadow_w.items():
                p0 = self._core_prev_px.get(alias, 0.0)
                p1 = cur_px.get(alias, 0.0)
                if p0 > 0 and p1 > 0:
                    r_core += w * ((p1 / p0) - 1.0)
            self._core_shadow_rets.append(r_core)
        self._core_prev_px = cur_px

    @staticmethod
    def _metrics(rets: List[float]) -> tuple[float, float, float, float]:
        if len(rets) < 20:
            return 0.0, 0.0, 0.0, 0.0
        eq = 1.0
        peak = 1.0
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
        n = min(len(self._algo_daily_rets), len(self._core_shadow_rets))
        if n < 30:
            self.debug("GATE REPORT: Insufficient trading days.")
            return

        sat_r = self._algo_daily_rets[-n:]
        core_r = self._core_shadow_rets[-n:]
        blend_r = [0.75 * c + 0.25 * s for c, s in zip(core_r, sat_r)]

        s_cagr, s_sr, s_mdd, s_vol = self._metrics(sat_r)
        c_cagr, c_sr, c_mdd, c_vol = self._metrics(core_r)
        b_cagr, b_sr, b_mdd, b_vol = self._metrics(blend_r)

        avg_lev = statistics.mean(self._notional_lev_samples) if self._notional_lev_samples else 0.0
        max_lev = max(self._notional_lev_samples) if self._notional_lev_samples else 0.0

        ms, mc = statistics.mean(sat_r), statistics.mean(core_r)
        cov = sum((a - ms) * (b - mc) for a, b in zip(sat_r, core_r)) / max(1, n - 1)
        sds, sdc = statistics.stdev(sat_r), statistics.stdev(core_r)
        corr = cov / (sds * sdc) if (sds > 1e-12 and sdc > 1e-12) else 0.0

        gate1 = (self.MODE == "SATELLITE_ONLY") and (s_sr >= 0.50)
        gate2 = (self.MODE == "SATELLITE_ONLY") and (b_sr > c_sr)
        verdict = "PASS -> APPROVE" if (gate1 and gate2) else "FAIL -> KEEP 0%"

        # Always display directly in QuantConnect's top Runtime Statistics banner (never truncated by 10KB log cap!)
        self.set_runtime_statistic("Avg Notional Lev", f"{avg_lev:.2f}x (max {max_lev:.2f}x)")
        self.set_runtime_statistic("Sat CAGR / Sharpe", f"{s_cagr:+.2f}% / {s_sr:+.2f}")
        self.set_runtime_statistic("Core CAGR / Sharpe", f"{c_cagr:+.2f}% / {c_sr:+.2f}")
        self.set_runtime_statistic("Blend 75/25 Sharpe", f"{b_sr:+.2f} (corr {corr:+.2f})")
        self.set_runtime_statistic("Gate Verdict", f"G1:{'P' if gate1 else 'F'} G2:{'P' if gate2 else 'F'} | {verdict}")

        report = (
            f"\n==================== DEPLOYMENT GATE REPORT (v2.1) ==================\n"
            f"MODE={self.MODE} | N={n} days | Avg Notional Lev={avg_lev:.2f}x (Max {max_lev:.2f}x)\n"
            f"1. Active ({self.MODE}): CAGR {s_cagr:+.2f}% | Sharpe {s_sr:+.2f} | MDD {s_mdd:.2f}% | Vol {s_vol:.1f}%\n"
            f"2. Shadow Core (60/40) : CAGR {c_cagr:+.2f}% | Sharpe {c_sr:+.2f} | MDD {c_mdd:.2f}% | Vol {c_vol:.1f}%\n"
            f"3. Blended (75/25)     : CAGR {b_cagr:+.2f}% | Sharpe {b_sr:+.2f} | MDD {b_mdd:.2f}% | Vol {b_vol:.1f}%\n"
            f"Corr(Sat, Core)={corr:+.3f} | GATE1(SR>=0.50)={'PASS' if gate1 else 'FAIL'} | GATE2(Blend>Core)={'PASS' if gate2 else 'FAIL'}\n"
            f"FINAL VERDICT: {verdict}\n"
            f"====================================================================="
        )
        self.log(report)
        self.debug(report)
