# region imports
from AlgorithmImports import *
import math
# endregion


class Track2LeveragedHedgeFundVerification(QCAlgorithm):
    """Exact 1:1 QuantConnect LEAN Cross-Verification for Track #2 Leveraged 6-Sleeve Suite.

    Switch ONLY these two class constants to verify any of the 6 sleeves on QuantConnect Cloud:
      - TIER  : "CONSERVATIVE_1_5X" | "BALANCED_2_0X" | "AGGRESSIVE_3_0X"
      - TRACK : "CASH_ETF" (100% cash account, SSO/QLD/ROM/UBT/UGL + UPRO/TQQQ/TECL/TMF)
                | "IBKR_MARGIN" (IBKR margin account on 1x Core ETFs)

    Parity checklist vs local `leveraged_engine.py`:
      - Window: 2010-06-01 .. 2026-12-04 (16.5y, 100% real traded ETFs)
      - Slippage: 8bp/side (`ConstantSlippageModel(0.0008)`)
      - Signals: Strictly D-1 completed closes (252-bar lookback), Pod 1 (60%) + Pod 2 (40%)
      - Vol targeting: max(20d, 60d) D-1 portfolio realized vol + HIGH_STRESS <= 1.0x cap
      - Rebalance: Every 5 trading days OR HIGH_STRESS flip OR DD throttle state change
    """

    # === SELECT SLEEVE HERE (1 of 6) ===
    TIER = "CONSERVATIVE_1_5X"   # "CONSERVATIVE_1_5X" | "BALANCED_2_0X" | "AGGRESSIVE_3_0X"
    TRACK = "CASH_ETF"           # "CASH_ETF" | "IBKR_MARGIN"

    TIER_SPECS = {
        "CONSERVATIVE_1_5X": dict(target_vol=0.10, max_lev=1.50, dd_w=-0.08, ws=0.60, dd_h=-0.14, hs=0.30, band=0.04, allow_3x=False),
        "BALANCED_2_0X":     dict(target_vol=0.13, max_lev=2.00, dd_w=-0.11, ws=0.55, dd_h=-0.18, hs=0.25, band=0.05, allow_3x=False),
        "AGGRESSIVE_3_0X":   dict(target_vol=0.18, max_lev=3.00, dd_w=-0.15, ws=0.50, dd_h=-0.24, hs=0.25, band=0.06, allow_3x=True),
    }

    ETF_2X = {"SPY": "SSO", "QQQ": "QLD", "XLK": "ROM", "TLT": "UBT", "GLD": "UGL"}
    ETF_3X = {"SPY": "UPRO", "QQQ": "TQQQ", "XLK": "TECL", "TLT": "TMF", "GLD": "UGL"}

    def initialize(self) -> None:
        self.set_start_date(2010, 6, 1)
        self.set_end_date(2026, 12, 4)
        self.set_cash(100_000)

        acct_type = AccountType.CASH if self.TRACK == "CASH_ETF" else AccountType.MARGIN
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, acct_type)
        self.set_security_initializer(self._init_security)

        self.spec = self.TIER_SPECS[self.TIER]
        self.core_tickers = ["SPY", "QQQ", "TLT", "GLD", "XLK"]
        self.eq_tickers = {"SPY", "QQQ", "XLK"}
        self.cash_ticker = "BIL"

        all_tickers = list(self.core_tickers) + [self.cash_ticker]
        if self.TRACK == "CASH_ETF":
            for u in self.core_tickers:
                if self.ETF_2X[u] not in all_tickers:
                    all_tickers.append(self.ETF_2X[u])
                if self.spec["allow_3x"] and self.ETF_3X[u] not in all_tickers:
                    all_tickers.append(self.ETF_3X[u])

        self.syms = {}
        for t in all_tickers:
            eq = self.add_equity(t, Resolution.DAILY)
            eq.set_data_normalization_mode(DataNormalizationMode.TOTAL_RETURN)
            self.syms[t] = eq.symbol

        self.set_benchmark("SPY")
        self.set_warm_up(252, Resolution.DAILY)

        self.peak_equity = 100_000.0
        self.trading_days = 0
        self.last_reb_day = None
        self.prev_regime = "MID_NEUTRAL"
        self.prev_risk_state = "NORMAL"

        self.schedule.on(
            self.date_rules.every_day("SPY"),
            self.time_rules.after_market_open("SPY", 1),
            self._on_daily_open,
        )

    def _init_security(self, security: Security) -> None:
        security.set_slippage_model(ConstantSlippageModel(0.0008))  # 8bp/side realistic friction

    @staticmethod
    def _ewma_vol(closes, com=60.0):
        if len(closes) < 21:
            return None
        rets = [(closes[i] / closes[i - 1]) - 1.0 for i in range(1, len(closes)) if closes[i - 1] > 0]
        if len(rets) < 20:
            return None
        alpha = 1.0 / (1.0 + com)
        decay = 1.0 - alpha
        num = den = 0.0
        for r in rets:
            num = decay * num + r * r
            den = decay * den + 1.0
        return math.sqrt(261.0 * num / den) if den > 0 and num > 0 else None

    @staticmethod
    def _rv(closes, window):
        if len(closes) < window + 1:
            return None
        sl = closes[-(window + 1):]
        rets = [math.log(sl[i] / sl[i - 1]) for i in range(1, len(sl)) if sl[i] > 0 and sl[i - 1] > 0]
        if len(rets) < max(5, window - 2):
            return None
        m = sum(rets) / len(rets)
        v = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
        return math.sqrt(252.0 * max(0.0, v))

    def _classify_regime(self, spy_c):
        rv20 = self._rv(spy_c, 20)
        rv60 = self._rv(spy_c, 60)
        if rv20 is None:
            return "MID_NEUTRAL"
        sma50 = sum(spy_c[-50:]) / 50.0 if len(spy_c) >= 50 else None
        ratio = (rv20 / rv60) if (rv60 and rv60 > 1e-6) else None
        below50 = bool(sma50 and spy_c[-1] < sma50)
        if rv20 >= 0.28 or (ratio is not None and ratio >= 1.50) or (below50 and rv20 >= 0.22):
            return "HIGH_STRESS"
        if not below50 and rv20 < 0.20 and (ratio is None or ratio < 1.30):
            return "CALM_UP"
        return "MID_NEUTRAL"

    @staticmethod
    def _port_vol(closes_by_sym, weights, window):
        min_len = min(len(closes_by_sym[s]) for s in weights)
        if min_len < window + 1:
            return None
        rets = []
        for k in range(-window, 0):
            rp = 0.0
            for s, w in weights.items():
                c0 = closes_by_sym[s][k - 1]
                c1 = closes_by_sym[s][k]
                if c0 > 0:
                    rp += w * ((c1 / c0) - 1.0)
            rets.append(rp)
        m = sum(rets) / len(rets)
        v = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
        return math.sqrt(252.0 * max(0.0, v))

    def _map_cash_etf(self, eff_targets):
        clean = {s: max(0.0, v) for s, v in eff_targets.items() if v > 1e-4}
        g_tot = sum(clean.values())
        if g_tot <= 1e-6:
            return {}
        if g_tot <= 1.0:
            return clean
        shares = {s: v / g_tot for s, v in clean.items()}
        cw = {}
        if g_tot <= 2.0 or not self.spec["allow_3x"]:
            gc = min(2.0, g_tot)
            a2, a1 = gc - 1.0, 2.0 - gc
            for s, p in shares.items():
                if a1 * p > 1e-4:
                    cw[s] = cw.get(s, 0.0) + a1 * p
                if a2 * p > 1e-4:
                    cw[self.ETF_2X[s]] = cw.get(self.ETF_2X[s], 0.0) + a2 * p
            return cw
        gc = min(3.0, g_tot)
        a3, a2 = gc - 2.0, 3.0 - gc
        for s, p in shares.items():
            if self.ETF_3X[s] == self.ETF_2X[s]:
                cw[self.ETF_2X[s]] = cw.get(self.ETF_2X[s], 0.0) + p
            else:
                if a2 * p > 1e-4:
                    cw[self.ETF_2X[s]] = cw.get(self.ETF_2X[s], 0.0) + a2 * p
                if a3 * p > 1e-4:
                    cw[self.ETF_3X[s]] = cw.get(self.ETF_3X[s], 0.0) + a3 * p
        tot = sum(cw.values())
        if tot > 0.995:
            cw = {s: v * (0.995 / tot) for s, v in cw.items()}
        return cw

    def _on_daily_open(self) -> None:
        if self.is_warming_up:
            return
        eq = float(self.portfolio.total_portfolio_value)
        if eq <= 0:
            return

        # Strictly D-1 completed daily closes
        closes = {}
        for t in self.core_tickers:
            hist = self.history[TradeBar](self.syms[t], 252, Resolution.DAILY)
            vals = [float(b.close) for b in hist if float(b.close) > 0]
            if len(vals) < 65:
                return
            closes[t] = vals

        regime = self._classify_regime(closes["SPY"])
        # Pod 1 (60%)
        inv1 = {}
        for t in self.core_tickers:
            sig = self._ewma_vol(closes[t], 60.0)
            if sig and sig > 0.02:
                mult = 0.45 if (regime == "HIGH_STRESS" and t in self.eq_tickers) else 1.0
                inv1[t] = mult / sig
        tot1 = sum(inv1.values())
        w1 = {t: min(0.35, (v / tot1) * 0.98) for t, v in inv1.items()} if tot1 > 0 else {}

        # Pod 2 (40%)
        rv_map = {t: self._rv(closes[t], 20) for t in ("SPY", "TLT", "GLD")}
        w2 = {}
        if all(rv_map[t] and rv_map[t] > 0.02 for t in rv_map):
            inv2 = {t: 1.0 / rv_map[t] for t in rv_map}
            tot2 = sum(inv2.values())
            base2 = {t: v / tot2 for t, v in inv2.items()}
            est_v = sum(base2[t] * rv_map[t] for t in base2)
            sc2 = min(1.0, 0.10 / max(est_v, 0.02))
            w2 = {t: base2[t] * sc2 for t in base2}

        w_core = {}
        for t, v in w1.items():
            w_core[t] = w_core.get(t, 0.0) + 0.60 * v
        for t, v in w2.items():
            w_core[t] = w_core.get(t, 0.0) + 0.40 * v
        w_core = {t: min(0.35, v) for t, v in w_core.items() if v > 1e-4}
        cg = sum(w_core.values())
        if cg > 1.0:
            w_core = {t: v / cg for t, v in w_core.items()}
            cg = 1.0

        self.peak_equity = max(self.peak_equity, eq)
        dd = (eq / self.peak_equity) - 1.0
        if dd <= self.spec["dd_h"]:
            dd_scale, risk_state = self.spec["hs"], "HARD_THROTTLE"
        elif dd <= self.spec["dd_w"]:
            dd_scale, risk_state = self.spec["ws"], "WARN_THROTTLE"
        else:
            dd_scale, risk_state = 1.0, "NORMAL"

        is_inc = self.trading_days == 0
        regime_flip = (not is_inc) and ((self.prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        risk_esc = (not is_inc) and (risk_state != self.prev_risk_state)
        cadence = is_inc or (self.last_reb_day is None) or ((self.trading_days - self.last_reb_day) >= 5)

        if cadence or regime_flip or risk_esc:
            v20 = self._port_vol(closes, w_core, 20)
            v60 = self._port_vol(closes, w_core, 60)
            vols = [v for v in (v20, v60) if v and v > 0.015]
            pvol = max(vols) if vols else 0.08
            max_lev = self.spec["max_lev"]
            vm = min(max_lev / max(cg, 0.25), max(0.35, self.spec["target_vol"] / pvol))
            scap = 1.0 if regime == "HIGH_STRESS" else max_lev
            eff_g = min(scap, max_lev, cg * vm * dd_scale)
            sf = (eff_g / cg) if cg > 1e-6 else 0.0
            eff_t = {t: v * sf for t, v in w_core.items()}
            desired = self._map_cash_etf(eff_t) if self.TRACK == "CASH_ETF" else eff_t

            # Current weights & no-trade band
            cur_w = {
                t: float(self.portfolio[sym].holdings_value) / eq
                for t, sym in self.syms.items()
                if self.portfolio[sym].invested
            }
            band = self.spec["band"]
            final_w = {}
            for t in sorted((set(cur_w.keys()) | set(desired.keys())) - {self.cash_ticker}):
                c, tg = cur_w.get(t, 0.0), desired.get(t, 0.0)
                if is_inc or (abs(c) > 1e-4 and abs(tg) <= 1e-4) or (abs(c) <= 1e-4 and abs(tg) >= max(0.015, band * 0.5)) or abs(tg - c) > band:
                    eff = tg
                else:
                    eff = c
                if abs(eff) > 1e-4:
                    final_w[t] = eff

            r_sum = sum(abs(v) for v in final_w.values())
            if self.TRACK == "CASH_ETF" and r_sum > 0.99:
                final_w = {t: v * (0.99 / r_sum) for t, v in final_w.items()}
                r_sum = 0.99

            # BIL sweep when unborrowed idle cash exists
            idle = max(0.0, 0.985 - r_sum)
            c_bil = cur_w.get(self.cash_ticker, 0.0)
            if abs(idle - c_bil) > 0.03 or (c_bil < 1e-4 and idle >= 0.02) or idle < 0.02:
                if idle >= 0.02:
                    final_w[self.cash_ticker] = idle
            elif c_bil >= 0.02:
                final_w[self.cash_ticker] = min(c_bil, max(0.0, 0.99 - r_sum))

            # Sell/reduce first to free cash/margin before buying
            all_t = sorted(set(cur_w.keys()) | set(final_w.keys()))
            sells = [t for t in all_t if final_w.get(t, 0.0) < cur_w.get(t, 0.0) - 1e-4]
            buys = [t for t in all_t if final_w.get(t, 0.0) > cur_w.get(t, 0.0) + 1e-4]
            for t in sells + buys:
                tgt = final_w.get(t, 0.0)
                if tgt <= 1e-4:
                    self.liquidate(self.syms[t])
                else:
                    self.set_holdings(self.syms[t], tgt)

            self.last_reb_day = self.trading_days

        self.prev_regime = regime
        self.prev_risk_state = risk_state
        self.trading_days += 1

    def on_end_of_algorithm(self) -> None:
        self.set_runtime_statistic("Sleeve", f"{self.TIER} | {self.TRACK}")
        self.set_runtime_statistic("TradingDays", str(self.trading_days))
