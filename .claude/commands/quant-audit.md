---
description: Run a strict Reject-by-Default 6-point Red-Team quantitative audit on Core v1.2 and/or Track #2 Leveraged Suite.
---

Follow the complete procedure in `.claude/skills/quant-redteam-audit/SKILL.md`:
1. Read `hedge-fund/QUANT_AUDIT_PROTOCOL.md`, `hedge-fund/audit/LATEST_AUDIT_PACKET.md`, and `hedge-fund/audit/trials.jsonl`.
2. Run `PYTHONPATH=hedge-fund/src python -m hedge_fund audit --check-only`, `verify`, and `lev-verify`. Confirm ZERO unintended changes to Arena (18 locked files), Core v1.2 (`fund-lock-v1.2`), or Track #2 (`fund-lev-lock-v1.1` @ `c9a93b19`).
3. Empirically reproduce on the local offline Yahoo cache (do not code-read only): D-1 future-price perturbation, outage catchup halt, price-anomaly halts, `8bp` vs `26bp` fees, Korean tax rules (`BIL` 15% US dividend withholding vs 22% CGT on risky ETFs), Track B `BIL+1.5%` margin drag, Track A `1x/2x/3x` turnover & gap risk, and QuantConnect 1:1 parity.
4. Report in Korean with the 6-point verdict table (`PASS` / `CONDITIONAL` / `FAIL`), executed commands and actual outputs, weakest spots, final verdict (`APPROVE` / `CONDITIONAL` / `REJECT`), and Top 1–3 blockers before push. Never modify locked code/state during an audit.
