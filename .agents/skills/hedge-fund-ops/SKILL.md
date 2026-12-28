---
name: hedge-fund-ops
description: >-
  Standard operating procedure for developing, testing, backtesting, rendering dashboards,
  logging trials, and cutting immutable SHA-256 lock tags for the Virtual Automated Hedge Fund
  (Core v1.2 and Track #2 Leveraged 6-Sleeve Suite). Use when adding features, fixing audit
  blockers, running backtests, or preparing releases in hedge-fund/.
---

# Virtual Hedge Fund Operations & Release Skill

## Hard Isolation Boundaries
1. **AI Trading Arena (`src/arena/`, `state/`)**: NEVER modify `state/` or any of the 18 SHA-256 locked files.
2. **Core v1.2 (`fund-lock-v1.2`)**: Locked files are `hedge-fund/config.json`, `src/hedge_fund/engine.py`, `src/hedge_fund/pods/cio_risk_allocator.py`, `src/hedge_fund/pods/etf_vol_parity_pod.py`. Preserve real live Day 1+ ledger in `hedge-fund/state/fund_state.json`.
3. **Track #2 Leveraged Suite (`fund-lev-lock-v1.1` @ `c9a93b19`)**: Locked files are `hedge-fund/leveraged_config.json`, `src/hedge_fund/leveraged_engine.py`, `src/hedge_fund/pods/etf_vol_parity_pod.py`. State lives in `hedge-fund/state/leveraged_state.json`.
4. **Virtual Paper Only**: Zero live brokerage endpoints or real-money API keys.

## Engineering Rules
- Keep `hedge-fund/src/` **100% pure Python stdlib** (Windows Smart App Control blocks native numpy/pandas DLLs locally).
- Use `C:\trading\ai-trading-arena\.venv\Scripts\python.exe` with `PYTHONPATH=hedge-fund/src`.
- Log EVERY tested strategy variant (PASS, FAIL, and SUPERSEDED) in `hedge-fund/audit/trials.jsonl` before picking winners.
- Never allow silent date-skipping on outages (>30 trading days must halt with `CATCHUP_HALT` unless `--allow-catchup` is passed).

## Pre-Commit & Release Checklist
1. Compile-check QuantConnect scripts: `python -m py_compile hedge-fund/quantconnect/*.py`.
2. Re-render dashboards if state/UI changed: `python -m hedge_fund render` and `python -m hedge_fund lev-render`.
3. Run full verification gates:
   - `python -m hedge_fund audit --check-only` (Core gate; Track #2 tests excluded)
   - `python -m hedge_fund lev-audit` (Track #2 gate)
   - `python -m hedge_fund verify`
   - `python -m hedge_fund lev-verify`
   - Lock checks are fail-closed (missing/unreadable/lightweight tag = FAIL). On a trusted network add `--remote origin` to reject forged or unpushed local tags.
4. Remove `__pycache__` directories under `hedge-fund/` before staging.
5. For intentional locked-file releases only: update `strategy_hashes` in state without altering historical NAV rows, commit, rebase onto `origin/main` first, then cut an annotated immutable git tag (`fund-lock-vX.Y` or `fund-lev-lock-vX.Y`) embedding the exact JSON hash manifest.
6. Never push automatically if the user indicated they are on untrusted/open Wi-Fi — commit locally and wait for user confirmation.
