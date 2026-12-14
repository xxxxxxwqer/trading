# Track #2 Live Migration & Atomic Cutover Runbook (`v1.0` -> `v1.1`)

- **Target Lock Tag:** `fund-lev-lock-v1.1` (supersedes `fund-lev-lock-v1.0` @ `f62b82af`)
- **Precondition:** Independent Red-Team re-audit (`RED_TEAM_AUDIT_track2_v1_1.md` / follow-up) returns `CONDITIONAL` or `APPROVE` on branch `feat/track2-blocker3-v1.1`.
- **Ledger Provenance Guarantee:** Because `v1.1` retains `ibkr_margin_aggressive_3_0x` `target_vol = 0.18` (only lowering Reg T `max_leverage` caps to `1.90x`/`1.95x`), all prior live sessions (`HIGH_STRESS <= 1.0x`, zero margin borrowing) reproduce identically across all 6 sleeves (`6/6`), and `version_history` records the exact transition boundary (`from_version`, `to_version`, `boundary_date`, `boundary_day`).

## Atomic Cutover Window (Avoids GitHub Actions 22:15 UTC Bot Conflict)

Execute outside the daily bot window (`22:00–22:35 UTC`, Mon–Fri) — ideally `00:00–21:00 UTC` or on a weekend, when no `automated-hedge-fund-daily` workflow run is active.

## Step-by-Step Procedure (Run ONLY After Red-Team Approval)

```bash
# 1. Sync latest main (captures any bot daily NAV commits before cutover)
git checkout main
git pull --ff-only origin main

# 2. Merge audited Track #2 v1.1 branch into main (no-ff preserves audit history)
git merge --no-ff feat/track2-blocker3-v1.1 -m "feat(hedge-fund): merge Track #2 v1.1 Reg T & liquidation hardening (post-audit)"

# 3. Migrate leveraged_state.json metadata + 16.5y backtest references + v1.1 hashes
#    (preserves 100% of live equity_history, trade_log, spy_history, and Day 1..N NAV rows)
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund lev-migrate \
  --cache-dir "C:/Users/엄동현/.gemini/antigravity/brain/18e0e87b-004c-4df9-81f1-66ad8d5168b7/scratch/yahoo_1993_cache" \
  --refresh-hashes

# 4. Rebuild static Track #2 comparison dashboard from migrated state + v1.1 config
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund lev-render

# 5. Stage ONLY Track #2 migrated state + rebuilt dashboard, commit atomically
git add hedge-fund/state/leveraged_state.json docs/fund/leveraged/index.html docs/fund/leveraged/leveraged_data.json
git commit -m "chore(hedge-fund): migrate Track #2 state & dashboard to v1.1.0-regt-hardened"

# 6. Compute exact v1.1 lock hashes and create immutable annotated git tag fund-lev-lock-v1.1
HASHES=$(PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -c "import json; from hedge_fund.leveraged_engine import compute_leveraged_hashes; print(json.dumps(compute_leveraged_hashes()))")
git tag -a fund-lev-lock-v1.1 -m "Track #2 Leveraged 6-Sleeve Suite v1.1.0-regt-hardened (supersedes fund-lev-lock-v1.0)
${HASHES}"

# 7. Verify BOTH Core and Track #2 fail-closed gates locally BEFORE pushing
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund audit --check-only
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund lev-audit

# 8. Atomic push of main + fund-lev-lock-v1.1 together (CI never sees mismatched branch/tag!)
git push --atomic origin main fund-lev-lock-v1.1

# 9. Confirm remote tag byte-identity on origin
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund verify --remote origin
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund lev-verify --remote origin
```

## Rollback Plan

If step 7 fails before step 8, simply delete the local tag (`git tag -d fund-lev-lock-v1.1`) and reset `main` (`git reset --hard origin/main`). Neither `origin/main` nor `fund-lev-lock-v1.0` has been altered.
