# region imports
from AlgorithmImports import *
# endregion

from typing import Dict, List

from pods.cio_risk_allocator import CIOConfig, CIORiskAllocator
from pods.etf_vol_parity_pod import ETFVolParityPod, RiskParity3Pod
from pods.fx_futures_trend_pod import FXFuturesTrendPod


class MultiAssetAutomatedFund(QCAlgorithm):
    """QuantConnect LEAN Multi-Asset Automated Hedge Fund (US ETF Core + FX/Futures Satellite + CIO Netting).

    Runs identically across:
      1. QuantConnect Cloud / Local LEAN CLI Backtest (Point-in-Time Equities + OANDA FX + Roll-Adjusted CME Futures)
      2. Interactive Brokers (IBKR) Paper Trading (recommended 3-6 month forward verification)
      3. Interactive Brokers Live Execution (after paper reconciliation passes all checks)

    Architecture:
      - Core Pod 1 (45% budget): US ETF EWMA 1/sigma Vol-Parity (SPY, QQQ, TLT, GLD, XLK) + AA6 SPY Stress Throttle
      - Core Pod 2 (25% budget): Defensive Risk Parity 3 (SPY, TLT, GLD at 10% target vol)
      - Satellite Pod 3 (30% budget): Long/Short Trend Follower on FX Majors (EURUSD, USDJPY, GBPUSD) & Micro Futures (MES, MNQ, MGC)
      - Central CIO Allocator: Cross-Pod Order Netting + 3% No-Trade Band + -5%/-10% Portfolio Drawdown Throttle
    """

    def initialize(self) -> None:
        self.set_start_date(2015, 1, 1)
        self.set_end_date(2026, 12, 1)
        self.set_cash(100_000)

        # Institutional Interactive Brokers brokerage & realistic fee/margin modeling
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)
        self.set_benchmark("SPY")

        # 1. Subscribe to Core US ETFs (total-return adjusted daily history)
        self.etf_tickers = ["SPY", "QQQ", "TLT", "GLD", "XLK"]
        self.sym_map: Dict[str, Symbol] = {}
        for tkr in self.etf_tickers:
            eq = self.add_equity(tkr, Resolution.DAILY)
            eq.set_data_normalization_mode(DataNormalizationMode.TOTAL_RETURN)
            self.sym_map[tkr] = eq.symbol

        # 2. Subscribe to Satellite FX Majors (OANDA / IBKR spot FX)
        self.fx_tickers = ["EURUSD", "USDJPY", "GBPUSD"]
        for pair in self.fx_tickers:
            fx = self.add_forex(pair, Resolution.DAILY, Market.OANDA)
            self.sym_map[pair] = fx.symbol

        # 3. Subscribe to Satellite CME Micro Futures (Backwards-Ratio continuous contracts for clean roll-adjusted trends!)
        self.fut_specs = {
            "MES": (Futures.Indices.MICRO_SP_500_E_MINI, Market.CME),
            "MNQ": (Futures.Indices.MICRO_NASDAQ_100_E_MINI, Market.CME),
            "MGC": (Futures.Metals.MICRO_GOLD, Market.COMEX),
        }
        self.fut_objects: Dict[str, Future] = {}
        for alias, (root_code, mkt) in self.fut_specs.items():
            fut = self.add_future(
                root_code,
                Resolution.DAILY,
                market=mkt,
                data_mapping_mode=DataMappingMode.OPEN_INTEREST,
                data_normalization_mode=DataNormalizationMode.BACKWARDS_RATIO,
                contract_depth_offset=0,
            )
            fut.set_filter(0, 90)
            self.fut_objects[alias] = fut
            self.sym_map[alias] = fut.symbol

        # Instantiate shared pure-Python Pods & CIO Allocator (identical logic to local research & Replay Studio!)
        self.pod_etf = ETFVolParityPod()
        self.pod_rp3 = RiskParity3Pod()
        self.pod_sat = FXFuturesTrendPod(tickers=("EURUSD", "USDJPY", "GBPUSD", "MES", "MNQ", "MGC"))
        self.cio = CIORiskAllocator(
            CIOConfig(
                pod_budgets={
                    "pod_etf_vol_parity": 0.45,
                    "pod_risk_parity_3": 0.25,
                    "pod_fx_futures_trend": 0.30,
                },
                max_single_asset_weight=0.35,
                max_gross_leverage=1.25,
                dd_warn_threshold=-0.05,
                dd_warn_scale=0.50,
                dd_hard_threshold=-0.10,
                dd_hard_scale=0.25,
                hard_flatten_on_breach=False,
                no_trade_band=0.03,
            )
        )

        # Warm up 80 completed daily bars so 60-day EWMA/TSMOM indicators are valid before Day 1 rebalance
        self.set_warm_up(80, Resolution.DAILY)

        # Weekly scheduled rebalance: Monday 10:00 AM ET (strictly uses prior completed daily closes — zero look-ahead)
        self.schedule.on(
            self.date_rules.every(DayOfWeek.MONDAY),
            self.time_rules.after_market_open("SPY", 30),
            self.rebalance_fund,
        )

        # Daily mid-session risk monitor: checks portfolio drawdown throttle & SPY stress flip
        self.schedule.on(
            self.date_rules.every_day("SPY"),
            self.time_rules.after_market_open("SPY", 60),
            self.daily_risk_check,
        )

        self._last_regime = "MID_NEUTRAL"

    def _fetch_prior_daily_closes(self, lookback: int = 80) -> Dict[str, List[float]]:
        """Pull strictly completed prior daily closes per symbol (QuoteBar for Forex, TradeBar for Equities/Futures)."""
        closes_by_alias: Dict[str, List[float]] = {}
        for alias, sym in self.sym_map.items():
            try:
                if sym.security_type == SecurityType.FOREX:
                    bars = self.history[QuoteBar](sym, lookback, Resolution.DAILY)
                else:
                    bars = self.history[TradeBar](sym, lookback, Resolution.DAILY)
                vals = [float(b.close) for b in bars if b.close > 0]
                if vals:
                    closes_by_alias[alias] = vals
            except Exception:
                continue
        return closes_by_alias

    def _current_portfolio_weights(self) -> Dict[str, float]:
        eq = float(self.portfolio.total_portfolio_value)
        if eq <= 0:
            return {}
        out: Dict[str, float] = {}
        for alias, sym in self.sym_map.items():
            exec_sym = self._execution_symbol(alias)
            if exec_sym is not None and exec_sym in self.portfolio:
                holding = self.portfolio[exec_sym]
                if holding.invested:
                    out[alias] = float(holding.holdings_value) / eq
        return out

    def _execution_symbol(self, alias: str) -> Symbol | None:
        """Resolve continuous futures alias -> currently mapped front-month tradable contract."""
        if alias in self.fut_objects:
            mapped = self.fut_objects[alias].mapped
            return mapped if mapped is not None else None
        return self.sym_map.get(alias)

    def daily_risk_check(self) -> None:
        if self.is_warming_up:
            return
        equity = float(self.portfolio.total_portfolio_value)
        scale, risk_state, dd = self.cio.update_equity_and_get_scale(equity)
        closes = self._fetch_prior_daily_closes(lookback=75)
        _, regime = self.pod_etf.compute_targets(closes)

        regime_flip = (self._last_regime == "HIGH_STRESS") != (regime == "HIGH_STRESS")
        if regime_flip or risk_state in ("HARD_THROTTLE", "KILL_SWITCH_FLAT"):
            self.debug(f"[{self.time.date()}] Risk trigger: regime={self._last_regime}->{regime}, state={risk_state} (DD={dd*100:.2f}%)")
            self._last_regime = regime
            self.rebalance_fund()
        else:
            self._last_regime = regime

    def rebalance_fund(self) -> None:
        if self.is_warming_up:
            return
        closes = self._fetch_prior_daily_closes(lookback=85)
        if len(closes.get("SPY", [])) < 65:
            return

        etf_w, regime = self.pod_etf.compute_targets(closes)
        rp3_w = self.pod_rp3.compute_targets(closes)
        sat_w = self.pod_sat.compute_targets(closes)
        self._last_regime = regime

        cur_w = self._current_portfolio_weights()
        equity = float(self.portfolio.total_portfolio_value)

        alloc = self.cio.allocate(
            pod_targets={
                "pod_etf_vol_parity": etf_w,
                "pod_risk_parity_3": rp3_w,
                "pod_fx_futures_trend": sat_w,
            },
            current_weights=cur_w,
            current_equity=equity,
        )

        # Execute ONLY deltas exceeding the CIO no-trade band (exits/reductions before new entries)
        ordered_aliases = sorted(alloc.order_deltas.keys(), key=lambda a: abs(alloc.final_weights.get(a, 0.0)))
        for alias in ordered_aliases:
            exec_sym = self._execution_symbol(alias)
            if exec_sym is None or not self.securities.contains_key(exec_sym):
                continue
            tgt_w = alloc.final_weights.get(alias, 0.0)
            if alias in self.fut_objects:
                # Explicit notional-based integer contract sizing to prevent futures margin over-leverage
                sec = self.securities[exec_sym]
                if not sec.is_tradable or sec.price <= 0:
                    continue
                mult = float(sec.symbol_properties.contract_multiplier)
                if mult <= 0:
                    continue
                target_qty = int(round((tgt_w * equity) / (float(sec.price) * mult)))
                cur_qty = int(self.portfolio[exec_sym].quantity) if exec_sym in self.portfolio else 0
                delta_qty = target_qty - cur_qty
                if delta_qty != 0:
                    self.market_order(exec_sym, delta_qty, tag=f"CIO_FUT[{regime}|{alloc.risk_state}]")
            else:
                if abs(tgt_w) < 1e-4:
                    self.liquidate(exec_sym, tag=f"CIO_EXIT[{alloc.risk_state}]")
                else:
                    self.set_holdings(exec_sym, tgt_w, tag=f"CIO_TARGET[{regime}|{alloc.risk_state}]")

        self.plot("CIO Risk", "Gross Leverage %", alloc.netted_gross * 100.0)
        self.plot("CIO Risk", "Netting Saved %", alloc.netting_saved_weight * 100.0)
        self.plot("CIO Risk", "DD Scale", alloc.dd_scale)
