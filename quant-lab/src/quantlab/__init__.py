"""quantlab: US equity intraday research & backtesting toolkit.

Design rules (enforced in code, explained in docs/learn):
1. Decisions use information up to the CLOSE of bar t; P&L starts from bar t+1.
2. Every backtest is charged transaction costs (commission + half spread + slippage).
3. Every parameter combination tried is counted (for the Deflated Sharpe Ratio).
4. Research only: nothing in this package sends orders to a broker.
"""

__version__ = "0.1.0"
