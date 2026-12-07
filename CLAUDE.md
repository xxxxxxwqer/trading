# CLAUDE.md — Project Guide & Safety Rules for Claude Code

This repository (`https://github.com/xxxxxxwqer/trading`) hosts three coexisting quantitative trading & research systems built and verified across Antigravity and QuantConnect. Read these rules before editing any file.

---

## 1. Repository Layout

| Path | Role | Runtime / Schedule |
| :--- | :--- | :--- |
| `src/arena/` + `state/` + `docs/` | **AI Trading Arena**: 36-agent live 30-day US stock/ETF paper-trading competition on Alpaca Paper API | `.github/workflows/trading_cycle.yml` (Mon–Fri live market loop) |
| `quant-lab/` | **Quant-Lab**: Scientific multi-asset backtester with DSR/multiple-testing tracking, Korean `kr_event`/`kr_base` cost models, and KRW after-tax monthly reporter | `.github/workflows/quantlab_monthly_report.yml` (1st business day/month) |
| `hedge-fund/` + `docs/fund/` | **Automated Multi-Asset Hedge Fund (Virtual $100k Paper, v1.1)**: Core-only 60% ETF Vol-Parity + 40% Risk Parity 3 + BIL T-Bill Cash Sweep + Central CIO (`-5%/-10%` DD throttle) + QuantConnect scripts + Replay Studio + 2-AI Audit Gate | `.github/workflows/hedge_fund_daily.yml` (Mon–Fri `22:15 UTC` / `07:15 KST`) |

---

## 2. HARD SAFETY RULES (NEVER VIOLATE)

1. **NO REAL-MONEY ORDERS:** Never connect live brokerage execution endpoints (e.g., non-paper `https://api.alpaca.markets`). All live automation here is strictly virtual/paper only.
2. **NEVER MODIFY LOCKED ARENA FILES (18 SHA-256 LOCKED FILES):**
   Do NOT edit `state/` or any of the 18 SHA-256 locked files under `src/arena/` while the 30-day competition is active:
   - `coded_agents.py`, `llm_agents.py`, `style_agents.py`, `claude_rmp_agent.py`, `claude_rmp_params.json`, `kiro_pair_reversion_agent.py`, `kiro_pair_reversion_params.json`, `part_b_params.json`, `part_b_common.py`, `calendar_agents.py`, `allocation_agents.py`, `factor_agents.py`, `timing_agents.py`, `microstructure_agents.py`, `risk_manager.py`, `simulator.py`, `quantlab_agents.py`, `quantlab_params.json`.
3. **NEVER MODIFY LOCKED HEDGE-FUND CORE FILES WITHOUT EXPLICIT USER APPROVAL + VERSIONED TRIAL RECORD:**
   The 4 SHA-256 locked files in `hedge-fund/` are:
   - `hedge-fund/config.json`
   - `hedge-fund/src/hedge_fund/engine.py`
   - `hedge-fund/src/hedge_fund/pods/cio_risk_allocator.py`
   - `hedge-fund/src/hedge_fund/pods/etf_vol_parity_pod.py`
4. **NO SILENT OVERFITTING / P-HACKING:**
   - Every satellite or core research test MUST be logged in `hedge-fund/audit/trials.jsonl` (PASS and FAIL alike).
   - `pod_fx_futures_trend` was **REJECTED** in QuantConnect Trial #1 (`-31.0%`, PSR `0.0%`) and MUST remain `RESEARCH (budget: 0.0)` until a new hypothesis passes all Deployment Gates.
5. **NO CONCURRENT EDITS:** Always run `git pull --rebase origin main` before starting work (GitHub Actions pushes daily updates to `state/`, `docs/`, and `hedge-fund/state/`). Use a feature branch (`git checkout -b exp/...`) for experimental research.

---

## 3. Essential Commands

- **Run Hedge Fund Stage-2 Automated Audit Gate + All 15 Unit Tests (pure Python stdlib — zero pip installs):**
  ```powershell
  $env:PYTHONPATH="hedge-fund/src"
  python -m hedge_fund audit
  ```
- **Verify Hedge Fund SHA-256 Strategy Locks:**
  ```powershell
  $env:PYTHONPATH="hedge-fund/src"
  python -m hedge_fund verify
  ```
- **Run Virtual Fund Backtest Locally (offline cache or Yahoo):**
  ```powershell
  $env:PYTHONPATH="hedge-fund/src"
  python -m hedge_fund backtest --start 2007-09-01
  ```
- **Note on Windows Local Environment:** Local `.venv` (`C:\trading\ai-trading-arena\.venv\Scripts\python.exe`) runs pure-Python stdlib cleanly (`numpy`/`pandas` native DLLs may be blocked by Windows Smart App Control — run `quant-lab` pytest on GitHub Actions Linux, and keep `hedge-fund/src/` 100% pure Python stdlib).

---

## 4. Cross-AI Audit Workflow (Antigravity <-> Claude Code)

- Standard protocol: read `hedge-fund/QUANT_AUDIT_PROTOCOL.md` and `hedge-fund/audit/LATEST_AUDIT_PACKET.md`.
- Run the `/quant-audit` slash command inside Claude Code to execute a strict **Reject-by-Default 6-point Red-Team audit** on any new strategy, QuantConnect result, or `git diff`.
- QuantConnect single-file verification scripts live in:
  - `hedge-fund/quantconnect/core_only_verification.py` (v1.1 Core + `BIL` cash sweep)
  - `hedge-fund/quantconnect/fx_futures_satellite_research.py` (Satellite research template)
- Language preference: Respond to the user in **Korean**, concise and result-first, without personalized investment advice.
