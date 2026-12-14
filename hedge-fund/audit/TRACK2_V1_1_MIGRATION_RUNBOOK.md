# Track #2 Live Migration & Atomic Cutover Runbook (`v1.0` -> `v1.1`)

- **Target Lock Tag:** `fund-lev-lock-v1.1` (supersedes `fund-lev-lock-v1.0` @ `f62b82af`)
- **Precondition (Strict):** Independent Red-Team audit returns `APPROVE`, OR `CONDITIONAL` with **every condition explicitly closed and verified in a recorded follow-up sign-off** referencing the exact audited commit SHA below. NEVER execute this runbook while any `CONDITIONAL` item remains open.
- **Audited Merge Target SHA:** Pin `AUDITED_SHA` to the exact signed-off commit on `feat/track2-blocker3-v1.1` (NEVER merge a floating branch name without verifying `git rev-parse`).
- **Ledger Provenance Note:** Because `v1.1` retains `ibkr_margin_aggressive_3_0x` `target_vol = 0.18` (only lowering Reg T `max_leverage` caps to `1.90x`/`1.95x`), Day 1–6 (`HIGH_STRESS <= 1.0x`) re-execution produces identical trades within `<= $1/day` (max `$0.99`; `$0.08` close-drift interest on Aggressive IBKR). `lev-migrate` preserves all historical live `equity_history`, `trade_log`, and `spy_history` rows byte-for-byte and records the exact version transition boundary in `version_history`.

## Concurrency Reality (Why Time-Window Bans Are Insufficient)

GitHub Actions Arena bots push up to 6 times per day across `03:21–23:38 UTC`, and manual `workflow_dispatch` runs for Track #2 have pushed on weekends (e.g. `1ce6e5fb` on Sunday `17:50 UTC`). Therefore, **no clock window or weekend guarantees zero concurrent bot pushes**. Safety relies on:
1. Checking that no `automated-hedge-fund-daily` workflow run is active right before Step 1.
2. Atomic `git push --atomic origin main fund-lev-lock-v1.1`.
3. Full clean replay recovery (NOT `git rebase` on migrated JSON!) if push is rejected non-ff.

## Step-by-Step Procedure (Run ONLY After Final Red-Team Sign-Off)

```bash
# Set AUDITED_SHA to the exact signed-off commit SHA from the final audit report!
AUDITED_SHA="<REPLACE_WITH_SIGNED_OFF_COMMIT_SHA>"
CACHE_DIR="C:/Users/엄동현/.gemini/antigravity/brain/18e0e87b-004c-4df9-81f1-66ad8d5168b7/scratch/yahoo_1993_cache"

# 1. Verify exact audited SHA exists and matches expected branch tip, then sync main
test "$(git rev-parse --short feat/track2-blocker3-v1.1)" = "${AUDITED_SHA}" || { echo "SHA MISMATCH — ABORT"; exit 1; }
git checkout main
git pull --ff-only origin main

# 2. Merge the EXACT pinned audited commit SHA (never an unverified floating tip)
git merge --no-ff "${AUDITED_SHA}" -m "feat(hedge-fund): merge Track #2 v1.1 Reg T & liquidation hardening (${AUDITED_SHA}, post-audit)"

# 3. Migrate leveraged_state.json metadata + 16.5y backtest references + v1.1 hashes
#    Note: lev-migrate FAILS CLOSED if --cache-dir is omitted (prevents stale v1.0 refs next to v1.1 labels).
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund lev-migrate \
  --cache-dir "${CACHE_DIR}" \
  --refresh-hashes

# 4. Rebuild static Track #2 comparison dashboard from migrated state + v1.1 config
PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -m hedge_fund lev-render

# 5. Stage ONLY Track #2 migrated state + rebuilt dashboard, commit atomically
git add hedge-fund/state/leveraged_state.json docs/fund/leveraged/index.html docs/fund/leveraged/leveraged_data.json
git commit -m "chore(hedge-fund): migrate Track #2 state & dashboard to v1.1.0-regt-hardened"

# 6. Compute exact v1.1 lock hashes and create immutable annotated git tag fund-lev-lock-v1.1
HASHES=$(PYTHONPATH=hedge-fund/src .venv/Scripts/python.exe -c "import json; from hedge_fund.leveraged_engine import compute_leveraged_hashes; print(json.dumps(compute_leveraged_hashes()))")
git tag -a fund-lev-lock-v1.1 -m "Track #2 Leveraged 6-Sleeve Suite v1.1.0-regt-hardened (audited ${AUDITED_SHA}; supersedes fund-lev-lock-v1.0)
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

## Recovery & Rollback Procedures

### A. If Step 8 (`git push --atomic`) Is Rejected Non-FF (Bot Pushed During Steps 1–7)
**NEVER run `git rebase` on migrated `leveraged_state.json` or `docs/fund/leveraged/` JSON** — rebasing leaves `fund-lev-lock-v1.1` pointing at an orphaned pre-rebase commit and risks corrupting JSON state rows. Instead, cleanly replay on top of the new `origin/main`:
```bash
git tag -d fund-lev-lock-v1.1
git fetch origin main
git reset --hard origin/main
# Then re-run Steps 2 through 9 cleanly on top of the updated origin/main.
```

### B. If Step 7 Fails Before Step 8
Delete local tag (`git tag -d fund-lev-lock-v1.1`) and reset `main` (`git reset --hard origin/main`). Neither `origin/main` nor `fund-lev-lock-v1.0` was altered.

### C. If a Defect Is Discovered AFTER Step 8 (Post-Push)
Annotated lock tags on `origin` are **immutable** (never delete or force-push `fund-lev-lock-v1.1`). Fix the issue on a new feature branch, run a fresh Red-Team audit + `trials.jsonl` entry, and cut a new forward tag **`fund-lev-lock-v1.1.1`** following this runbook.
