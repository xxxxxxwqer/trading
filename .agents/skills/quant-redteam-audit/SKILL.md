---
name: quant-redteam-audit
description: >-
  Run a strict Reject-by-Default 6-point quantitative Red-Team audit on the Virtual Automated Hedge Fund
  (Core v1.2 or Track #2 Leveraged 6-Sleeve Suite), QuantConnect verification scripts, or strategy diffs.
  Use whenever the user asks for a quant audit, pre-push review, look-ahead check, cost/tax stress test,
  or red-team verification.
---

# Quantitative Red-Team Audit Skill (Reject-by-Default)

Act as an **Adversarial Institutional Quantitative Risk Auditor**. Default verdict is **REJECT** unless every mechanical gate and empirical reproduction passes cleanly.

## Pre-Flight Context & Invariants
- Never modify production code, state files, or git tags during an audit (only write an audit report `.md` under `hedge-fund/audit/` when requested).
- Never run `git push` or call live real-money brokerage endpoints.
- Local Windows Python: `C:\trading\ai-trading-arena\.venv\Scripts\python.exe` (pure Python stdlib only; `PYTHONPATH=hedge-fund/src`).
- Local offline Yahoo total-return cache:
  `C:\Users\엄동현\.gemini\antigravity\brain\18e0e87b-004c-4df9-81f1-66ad8d5168b7\scratch\yahoo_1993_cache`

## Mandatory Audit Procedure

1. **Read Audit Baseline & Trial History**
   - Read `hedge-fund/QUANT_AUDIT_PROTOCOL.md`, `hedge-fund/audit/LATEST_AUDIT_PACKET.md`, and `hedge-fund/audit/trials.jsonl`.
   - Check `git status --short`, `git log -n 5 --oneline`, and `git tag -l "fund-*"`.

2. **Run Deterministic Stage-2 Mechanical Gates**
   - Execute:
     - `python -m hedge_fund audit --check-only` (verifies Core v1.2 `fund-lock-v1.2`, ledger reconciliation, guardrails, static scan, and Core unit tests).
     - `python -m hedge_fund verify` (Core v1.2 lock + NAV compounding check).
     - `python -m hedge_fund lev-verify` (Track #2 `fund-lev-lock-v1.1` @ `c9a93b19` + 6-sleeve NAV compounding check).
     - `python -m hedge_fund lev-audit` (Track #2 gate: lock tag, ledger, static scan, Track #2 unit tests).
     - On a trusted network only: add `--remote origin` to confirm the lock tags are identical on GitHub.
   - Confirm ZERO unintentional edits to AI Trading Arena's 18 locked files or `state/`.

3. **Empirical Reproduction (Never Code-Read Only)**
   - Reproduce baseline backtest numbers on the local Yahoo cache without editing engine files.
   - Run **future-price perturbation** (e.g. multiply all bars after `2020-03-16` by `2.5x`) and confirm pre-cutoff NAV and trades are bit-for-bit identical.
   - Stress-test **realistic Korean & IBKR friction**:
     - `8bp/side` (IBKR / KR promo `kr_event`) vs `26bp/side` (KR retail `kr_base`).
     - Tax reality: `BIL` distributions incur **15% US dividend withholding** (final for KR residents under 20M KRW/yr financial income), whereas risky ETF capital gains incur **22% CGT** above 2.5M KRW/yr deduction.
     - For Track #2 Margin (`ibkr_margin`): verify daily dynamic `BIL + 1.50%` interest drag, maintenance equity ratio vs 25% margin-call floor, and 2022–2026 high-rate survival.
     - For Track #2 Cash ETF (`cash_etf`): verify cash weights `<= 100%`, `1x <-> 2x <-> 3x` boundary turnover, and 3x overnight gap tail risk.
   - Check **selection bias** (`SPY/TLT/GLD` non-tech subset vs 5-ETF `QQQ/XLK` universe) and **QuantConnect 1:1 parity** (`core_only_verification.py`, `leveraged_track2_verification.py`).
   - Audit **GitHub Actions** (`.github/workflows/hedge_fund_daily.yml`) operational edge cases: >30d outage halt, price-anomaly halts, Yahoo partial symbol failure, 60-day inactivity schedule pause, and local vs Actions race conditions.

4. **Required Korean Output Format**
   - **6대 항목 판정표** (`PASS` / `CONDITIONAL` / `FAIL`) with reproduced numerical evidence:
     1. Zero Look-Ahead (D-1 인과성)
     2. Survivorship Bias & Universe Selection Tilt
     3. Cost, Margin Interest & Korean Tax Survival (`8bp` vs `26bp`)
     4. Overfitting & Multiple-Testing Discipline (`trials.jsonl` count `N`)
     5. Portfolio-Level Accretion & Benchmark Comparison
     6. Operational & Tail-Risk Resilience (halts, reconciliation, locks, CI)
   - **실행한 명령 및 실제 출력 요약**
   - **최종 판정 (`APPROVE` / `CONDITIONAL` / `REJECT`)** + **푸시 전 필수 수정 블로커 Top 1–3** (no investment advice).
