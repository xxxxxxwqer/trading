# region imports
from AlgorithmImports import *
import math
# endregion


class Trial13MacroSatelliteVerification(QCAlgorithm):
    """QuantConnect LEAN Independent Cross-Verification for Trial #13 (Core Upgraded 70% + Pod B Macro-TSMOM Cash 30%).

    Switch ONLY these two class constants to verify any Trial #13 configuration on QuantConnect Cloud:
      - MODE              : "CASH_1_0X"        (100% Cash Account, 0% margin; local ref: CAGR +7.13%, SR 1.13, MDD -11.22%)
                            | "IBKR_REG_T_1_5X" (IBKR Reg T Margin, vol target 11%, gross <= 1.85x; local ref: +11.19%, SR 1.09, MDD -17.24%)
      - INCLUDE_TECH_ETFS : True (SPY/QQQ/XLK/TLT/GLD) | False (Non-Tech SPY/TLT/GLD bias check)

    Parity & honesty notes vs local `run_satellite_gate_trial13.py`:
      - Window: 2008-06-02 .. 2026-12-04 (~18.5y, includes 2008 Lehman crash, 2020 COVID, 2022 rate shock, 2022-26 high rates)
      - Fills: Scheduled 1 minute after market open (`after_market_open("SPY", 1)`) using strictly D-1 completed daily closes (253 bars)
      - Costs: IBKR Pro brokerage fees + `ConstantSlippageModel(0.0008)` (8bp/side) + LEAN native IBKR margin financing in Margin mode
      - Satellite Pod B uses 100% cash-account ETFs (`SPY, TLT, IEF, GLD, DBC, UUP` + inverse `SH`, `TBF` once >= 65d history exists)
    """

    # === SELECT CONFIGURATION HERE ===
    MODE = "CASH_1_0X"           # "CASH_1_0X" | "IBKR_REG_T_1_5X"
    INCLUDE_TECH_ETFS = True     # True (5-ETF Core) | False (Non-Tech 3-ETF Core)

    CORE_WEIGHT = 0.70
    MACRO_WEIGHT = 0.30
    REBALANCE_EVERY_N_DAYS = 10

    def initialize(self) -> None:
        self.set_start_date(2008, 6, 2)
        self.set_end_date(2026, 12, 4)
        self.set_cash(100_000)

        self.is_margin = self.MODE == "IBKR_REG_T_1_5X"
        acct_type = AccountType.MARGIN if self.is_margin else AccountType.CASH
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, acct_type)
        self.set_security_initializer(self._init_security)

        self.target_vol = 0.11 if self.is_margin else 0.0
        self.max_gross = 1.85 if self.is_margin else 0.99
        self.no_trade_band = 0.05 if self.is_margin else 0.04

        self.core_tickers = ["SPY", "QQQ", "TLT", "GLD", "XLK"] if self.INCLUDE_TECH_ETFS else ["SPY", "TLT", "GLD"]
        self.eq_tickers = {"SPY", "QQQ", "XLK"} if self.INCLUDE_TECH_ETFS else {"SPY"}
        self.macro_tickers = ["SPY", "TLT", "IEF", "GLD", "DBC", "UUP"]
        self.inverse_map = {"SPY": "SH", "TLT": "TBF"}
        self.cash_ticker = "BIL"

        all_tickers = sorted(set(self.core_tickers) | set(self.macro_tickers) | set(self.inverse_map.values()) | {self.cash_ticker})
        self.syms = {}
        for t in all_tickers:
            eq = self.add_equity(t, Resolution.DAILY)
            eq.set_data_normalization_mode(DataNormalizationMode.TOTAL_RETURN)
            self.syms[t] = eq.symbol

        self.set_benchmark("SPY")
        self.set_warm_up(255, Resolution.DAILY)

        self.trading_days = 0
        self.last_reb_day = None
        self.prev_regime = "MID_NEUTRAL"
        self.regt_breach_days = 0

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
    def _port_vol(closes_map, weights, window):
        if not weights:
            return None
        if any(len(closes_map.get(s, [])) < window + 1 for s in weights):
            return None
        rets = []
        for k in range(-window, 0):
            rp = 0.0
            for s, w in weights.items():
                c0, c1 = closes_map[s][k - 1], closes_map[s][k]
                if c0 > 0:
                    rp += w * ((c1 / c0) - 1.0)
            rets.append(rp)
        m = sum(rets) / len(rets)
        v = sum((r - m) ** 2 for r in rets) / max(1, len(rets) - 1)
        return math.sqrt(252.0 * max(0.0, v))

    def _pod_b_macro_cash(self, closes_map):
        bil_c = closes_map.get(self.cash_ticker, [])
        if len(bil_c) < 253:
            return {}
        b63 = (bil_c[-1] / bil_c[-64]) - 1.0
        b126 = (bil_c[-1] / bil_c[-127]) - 1.0
        b252 = (bil_c[-1] / bil_c[-253]) - 1.0

        groups = [
            (("SPY",), 0.25),
            (("TLT", "IEF"), 0.25),
            (("GLD", "DBC"), 0.25),
            (("UUP",), 0.25),
        ]
        raw_w = {}
        for syms, grp_budget in groups:
            elig = []
            for s in syms:
                cs = closes_map.get(s, [])
                if len(cs) < 253:
                    continue
                vol = self._rv(cs, 60)
                if not vol or vol < 0.02:
                    continue
                t63 = ((cs[-1] / cs[-64]) - 1.0) - b63
                t126 = ((cs[-1] / cs[-127]) - 1.0) - b126
                t252 = ((cs[-1] / cs[-253]) - 1.0) - b252
                votes = (1 if t63 > 0 else -1) + (1 if t126 > 0 else -1) + (1 if t252 > 0 else -1)
                elig.append((s, vol, votes / 3.0))
            if not elig:
                continue
            sub_b = grp_budget / len(elig)
            for s, vol, strength in elig:
                w = max(-0.35, min(0.35, sub_b * (0.12 / vol) * strength))
                if w > 0.01:
                    raw_w[s] = raw_w.get(s, 0.0) + w
                elif w < -0.01:
                    inv_s = self.inverse_map.get(s)
                    if inv_s and len(closes_map.get(inv_s, [])) >= 65 and self.securities[self.syms[inv_s]].has_data:
                        raw_w[inv_s] = raw_w.get(inv_s, 0.0) + abs(w) * 0.65

        gross = sum(abs(v) for v in raw_w.values())
        if gross > 0.98:
            raw_w = {s: v * (0.98 / gross) for s, v in raw_w.items()}
        return raw_w

    def _on_daily_open(self) -> None:
        if self.is_warming_up:
            return
        eq = float(self.portfolio.total_portfolio_value)
        if eq <= 0:
            return

        # Track Reg T gross leverage every session
        gross_now = sum(abs(float(self.portfolio[sym].holdings_value)) for t, sym in self.syms.items() if t != self.cash_ticker and self.portfolio[sym].invested) / eq
        if gross_now > 2.0:
            self.regt_breach_days += 1

        # Strictly D-1 completed closes
        closes = {}
        for t, sym in self.syms.items():
            if not self.securities[sym].has_data:
                continue
            hist = self.history[TradeBar](sym, 253, Resolution.DAILY)
            vals = [float(b.close) for b in hist if float(b.close) > 0]
            if vals:
                closes[t] = vals

        if any(len(closes.get(t, [])) < 253 for t in self.core_tickers + [self.cash_ticker]):
            return

        regime = self._classify_regime(closes["SPY"])
        is_inc = self.trading_days == 0
        regime_flip = (not is_inc) and ((self.prev_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS"))
        cadence = is_inc or (self.last_reb_day is None) or ((self.trading_days - self.last_reb_day) >= self.REBALANCE_EVERY_N_DAYS)

        if cadence or regime_flip:
            # Core Pod 1 (60%)
            inv1 = {}
            for t in self.core_tickers:
                sig = self._ewma_vol(closes[t], 60.0)
                if sig and sig > 0.02:
                    mult = 0.45 if (regime == "HIGH_STRESS" and t in self.eq_tickers) else 1.0
                    inv1[t] = mult / sig
            tot1 = sum(inv1.values())
            w1 = {t: min(0.35, (v / tot1) * 0.98) for t, v in inv1.items()} if tot1 > 0 else {}

            # Core Pod 2 (40%)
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

            # Bond 200d SMA rate-hike shield on TLT
            tlt_c = closes.get("TLT", [])
            if "TLT" in w_core and len(tlt_c) >= 200 and tlt_c[-1] < (sum(tlt_c[-200:]) / 200.0):
                w_core.pop("TLT", None)

            # Satellite Pod B Macro-TSMOM Cash
            w_mac = self._pod_b_macro_cash(closes)

            # Cross-pod netting (70% Core + 30% Macro-TSMOM)
            tgt = {}
            for t, v in w_core.items():
                tgt[t] = tgt.get(t, 0.0) + self.CORE_WEIGHT * v
            for t, v in w_mac.items():
                if self.securities[self.syms[t]].has_data:
                    tgt[t] = tgt.get(t, 0.0) + self.MACRO_WEIGHT * v

            # Optional D-1 continuous vol target (strict Reg T <= 1.85x, HIGH_STRESS <= 1.0x)
            if self.target_vol > 0.0 and tgt:
                v20 = self._port_vol(closes, tgt, 20)
                v60 = self._port_vol(closes, tgt, 60)
                vols = [v for v in (v20, v60) if v and v > 0.02]
                pvol = max(vols) if vols else 0.07
                g_cur = max(sum(abs(v) for v in tgt.values()), 0.25)
                sc = min(self.max_gross / g_cur, max(0.35, self.target_vol / pvol))
                if regime == "HIGH_STRESS":
                    sc = min(sc, 1.0 / g_cur)
                tgt = {t: v * sc for t, v in tgt.items()}

            cap_s = min(0.45, 0.35 * max(1.0, self.max_gross))
            tgt = {t: min(cap_s, v) for t, v in tgt.items() if v > 1e-4}
            gt = sum(abs(v) for v in tgt.values())
            if gt > self.max_gross:
                tgt = {t: v * (self.max_gross / gt) for t, v in tgt.items()}

            # Current weights & no-trade band
            cur_w = {
                t: float(self.portfolio[sym].holdings_value) / eq
                for t, sym in self.syms.items()
                if self.portfolio[sym].invested
            }
            final_w = {}
            for t in sorted((set(cur_w.keys()) | set(tgt.keys())) - {self.cash_ticker}):
                c, tg = cur_w.get(t, 0.0), tgt.get(t, 0.0)
                if is_inc or (c > 1e-4 and tg <= 1e-4) or (c <= 1e-4 and tg >= 0.02) or abs(tg - c) > self.no_trade_band:
                    eff = tg
                else:
                    eff = c
                if eff > 1e-4:
                    final_w[t] = eff

            r_sum = sum(abs(v) for v in final_w.values())
            if r_sum > self.max_gross:
                final_w = {t: v * (self.max_gross / r_sum) for t, v in final_w.items()}
                r_sum = self.max_gross

            # BIL idle cash sweep
            idle = max(0.0, 0.985 - r_sum)
            c_bil = cur_w.get(self.cash_ticker, 0.0)
            if abs(idle - c_bil) > 0.03 or (c_bil < 1e-4 and idle >= 0.02) or idle < 0.02:
                if idle >= 0.02:
                    final_w[self.cash_ticker] = idle
            elif c_bil >= 0.02:
                final_w[self.cash_ticker] = min(c_bil, max(0.0, 0.99 - r_sum))

            # Sell first to free buying power before buying
            all_t = sorted(set(cur_w.keys()) | set(final_w.keys()))
            sells = [t for t in all_t if final_w.get(t, 0.0) < cur_w.get(t, 0.0) - 1e-4]
            buys = [t for t in all_t if final_w.get(t, 0.0) > cur_w.get(t, 0.0) + 1e-4]
            for t in sells + buys:
                val = final_w.get(t, 0.0)
                if val <= 1e-4:
                    self.liquidate(self.syms[t])
                else:
                    self.set_holdings(self.syms[t], val)

            self.last_reb_day = self.trading_days

        self.prev_regime = regime
        self.trading_days += 1

    def on_end_of_algorithm(self) -> None:
        self.set_runtime_statistic("Mode", f"{self.MODE} | Tech={self.INCLUDE_TECH_ETFS}")
        self.set_runtime_statistic("TradingDays", str(self.trading_days))
        self.set_runtime_statistic("RegTBreachDays", str(self.regt_breach_days))
