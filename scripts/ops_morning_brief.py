#!/usr/bin/env python3
"""
Read-only 5-line morning operations briefing for:
  - Core v1.2 (hedge-fund/state/fund_state.json)
  - Track #2 v1.1 (hedge-fund/state/leveraged_state.json)
  - AI Trading Arena (state/competition_state.json)

Hard safety guarantees:
  - 100% read-only; never modifies locked files, state/, or git history.
  - Evaluates freshness strictly via `last_processed_date` vs completed NYSE
    trading sessions (2026-2027 holiday calendar), NEVER `last_updated_utc`.
  - Never reads state/agents/*.json and never exposes interim Arena rankings
    or broken `luck_vs_skill` stats before Day 30 completion.
  - Pure Python stdlib (including pure-stdlib US Eastern DST conversion so
    Windows environments without `tzdata` never fail).
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

REPO = "xxxxxxwqer/trading"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/main"
STATE_URLS = {
    "core": f"{RAW_BASE}/hedge-fund/state/fund_state.json",
    "track2": f"{RAW_BASE}/hedge-fund/state/leveraged_state.json",
    "arena": f"{RAW_BASE}/state/competition_state.json",
}

# Official NYSE full-day holidays for 2026-2027 (YYYY-MM-DD)
NYSE_HOLIDAYS = frozenset(
    {
        "2026-01-01",
        "2026-01-19",
        "2026-02-16",
        "2026-04-03",
        "2026-05-25",
        "2026-06-19",
        "2026-07-03",
        "2026-09-07",
        "2026-11-26",
        "2026-12-25",
        "2027-01-01",
        "2027-01-18",
        "2027-02-15",
        "2027-03-26",
        "2027-05-31",
        "2027-06-18",
        "2027-07-05",
        "2027-09-06",
        "2027-11-25",
        "2027-12-24",
    }
)


def _nth_sunday(year: int, month: int, n: int) -> date:
    first = date(year, month, 1)
    # Python weekday(): Monday=0 .. Sunday=6
    days_to_sun = (6 - first.weekday()) % 7
    return first + timedelta(days=days_to_sun + 7 * (n - 1))


def utc_to_us_eastern(dt_utc: datetime) -> datetime:
    """Convert timezone-aware UTC datetime to naive US Eastern (EST/EDT) wall clock."""
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    else:
        dt_utc = dt_utc.astimezone(timezone.utc)
    y = dt_utc.year
    # US DST starts 2nd Sunday of March at 02:00 EST (07:00 UTC)
    # and ends 1st Sunday of November at 02:00 EDT (06:00 UTC).
    dst_start_utc = datetime(y, 3, _nth_sunday(y, 3, 2).day, 7, 0, tzinfo=timezone.utc)
    dst_end_utc = datetime(y, 11, _nth_sunday(y, 11, 1).day, 6, 0, tzinfo=timezone.utc)
    offset_hours = -4 if (dst_start_utc <= dt_utc < dst_end_utc) else -5
    return (dt_utc + timedelta(hours=offset_hours)).replace(tzinfo=None)


def is_nyse_trading_day(d: date) -> bool:
    return d.weekday() < 5 and d.isoformat() not in NYSE_HOLIDAYS


def expected_last_completed_nyse_session(now_utc: Optional[datetime] = None) -> str:
    now_utc = now_utc or datetime.now(timezone.utc)
    et = utc_to_us_eastern(now_utc)
    after_close = (et.hour > 16) or (et.hour == 16 and et.minute >= 20)
    cur = et.date() if (is_nyse_trading_day(et.date()) and after_close) else (et.date() - timedelta(days=1))
    for _ in range(14):
        if is_nyse_trading_day(cur):
            return cur.isoformat()
        cur -= timedelta(days=1)
    return cur.isoformat()


def count_missed_nyse_sessions(processed_ymd: Optional[str], expected_ymd: str) -> int:
    if not processed_ymd or not expected_ymd:
        return 999
    if processed_ymd >= expected_ymd:
        return 0
    cur = date.fromisoformat(processed_ymd) + timedelta(days=1)
    end = date.fromisoformat(expected_ymd)
    missed = 0
    while cur <= end and missed < 400:
        if is_nyse_trading_day(cur):
            missed += 1
        cur += timedelta(days=1)
    return missed


def fetch_json(url: str, timeout: int = 15) -> Dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "ai-trading-arena-ops-brief/1.0",
            "Cache-Control": "no-cache",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_summary(
    core: Dict[str, Any],
    track2: Dict[str, Any],
    arena: Dict[str, Any],
    now_utc: Optional[datetime] = None,
) -> Dict[str, Any]:
    now_utc = now_utc or datetime.now(timezone.utc)
    kst = (now_utc.astimezone(timezone.utc) + timedelta(hours=9)).strftime("%Y-%m-%d %H:%M KST")
    expected = expected_last_completed_nyse_session(now_utc)

    core_date = str(core.get("last_processed_date") or "")
    lev_date = str(track2.get("last_processed_date") or "")
    arena_date = str(arena.get("current_trading_date_et") or "")
    arena_days = int(arena.get("trading_days_completed", 0))
    arena_total = int(arena.get("total_trading_days", 30))
    arena_done = (str(arena.get("status") or "").upper() == "COMPLETED") or (arena_days >= arena_total)

    miss_core = count_missed_nyse_sessions(core_date, expected)
    miss_lev = count_missed_nyse_sessions(lev_date, expected)
    miss_arena = 0 if arena_done else count_missed_nyse_sessions(arena_date, expected)

    sleeves = list((track2.get("sleeves") or {}).values())
    total_liq = sum(int(s.get("forced_liquidations") or 0) for s in sleeves)
    any_insolvent = any(bool(s.get("insolvent")) for s in sleeves)
    total_regt_breaches = sum(int(s.get("regt_rebalance_breaches") or 0) for s in sleeves)

    ibkr_ratios = [
        float(s["worst_intraday_eq_ratio"])
        for s in sleeves
        if s.get("track") == "ibkr_margin" and s.get("worst_intraday_eq_ratio") is not None
    ]
    min_ibkr_eq_ratio = min(ibkr_ratios) if ibkr_ratios else None

    lock_core = bool(core.get("strategy_integrity_verified"))
    lock_lev = bool(track2.get("strategy_integrity_verified"))
    lock_arena = bool(arena.get("strategy_integrity_verified"))
    all_locks_ok = lock_core and lock_lev and lock_arena

    alerts: List[str] = []
    warnings: List[str] = []
    if not all_locks_ok:
        alerts.append(f"LOCK_FAIL(core={lock_core}, track2={lock_lev}, arena={lock_arena})")
    if miss_core >= 2:
        alerts.append(f"CORE_MISSED_{miss_core}D(last={core_date}, expected={expected})")
    elif miss_core == 1:
        warnings.append(f"CORE_DELAY_1D(last={core_date}, expected={expected})")
    if miss_lev >= 2:
        alerts.append(f"TRACK2_MISSED_{miss_lev}D(last={lev_date}, expected={expected})")
    elif miss_lev == 1:
        warnings.append(f"TRACK2_DELAY_1D(last={lev_date}, expected={expected})")
    if miss_arena >= 2:
        alerts.append(f"ARENA_MISSED_{miss_arena}D(last={arena_date}, expected={expected})")
    elif miss_arena == 1:
        warnings.append(f"ARENA_DELAY_1D(last={arena_date}, expected={expected})")
    if total_liq > 0 or any_insolvent or total_regt_breaches > 0:
        alerts.append(f"TRACK2_RISK(liq={total_liq}, insolvent={any_insolvent}, regt={total_regt_breaches})")

    if alerts:
        level = "ALERT_CRITICAL"
    elif warnings:
        level = "WARN_CRON_DELAY"
    else:
        level = "OK"

    core_eq = float(core.get("equity_usd") or 0.0)
    core_cap = float(core.get("inception_capital_usd") or 100000.0)
    core_ret_pct = ((core_eq / core_cap) - 1.0) * 100.0 if core_cap > 0 else 0.0

    lev_rets = [((float(s.get("equity_usd") or 0.0) / 100000.0) - 1.0) * 100.0 for s in sleeves]
    lev_min_ret = min(lev_rets) if lev_rets else 0.0
    lev_max_ret = max(lev_rets) if lev_rets else 0.0

    return {
        "checked_at_kst": kst,
        "expected_nyse_session": expected,
        "status_level": level,
        "alerts": alerts,
        "warnings": warnings,
        "core": {
            "last_processed_date": core_date,
            "missed_nyse_days": miss_core,
            "equity_usd": round(core_eq, 2),
            "return_pct": round(core_ret_pct, 2),
            "max_drawdown_pct": float(core.get("max_drawdown_pct") or 0.0),
            "regime": str(core.get("last_regime") or ""),
            "risk_state": str(core.get("risk_state") or ""),
            "lock_ok": lock_core,
        },
        "track2": {
            "last_processed_date": lev_date,
            "missed_nyse_days": miss_lev,
            "sleeve_count": len(sleeves),
            "return_range_pct": [round(lev_min_ret, 2), round(lev_max_ret, 2)],
            "forced_liquidations": total_liq,
            "insolvent": any_insolvent,
            "regt_rebalance_breaches": total_regt_breaches,
            "min_ibkr_eq_ratio": round(min_ibkr_eq_ratio, 4) if min_ibkr_eq_ratio is not None else None,
            "lock_ok": lock_lev,
        },
        "arena": {
            "status": str(arena.get("status") or ""),
            "current_trading_date_et": arena_date,
            "trading_days_completed": arena_days,
            "total_trading_days": arena_total,
            "remaining_trading_days": max(0, arena_total - arena_days),
            "missed_nyse_days": miss_arena,
            "cycles_run": int(arena.get("cycles_run") or 0),
            "monitor_ticks_run": int(arena.get("monitor_ticks_run") or 0),
            "completed_ready_for_postmortem": arena_done,
            "lock_ok": lock_arena,
        },
        "all_locks_ok": all_locks_ok,
    }


def format_five_lines(s: Dict[str, Any]) -> str:
    c = s["core"]
    t = s["track2"]
    a = s["arena"]
    min_eq = f"{t['min_ibkr_eq_ratio'] * 100:.1f}%" if t["min_ibkr_eq_ratio"] is not None else "N/A"

    line1 = (
        f"1. [종합 판정: {s['status_level']}] 점검 {s['checked_at_kst']} | "
        f"기대 NYSE 완료일 {s['expected_nyse_session']} | "
        f"경보 {len(s['alerts'])}건 / 지연주의 {len(s['warnings'])}건"
    )
    line2 = (
        f"2. [Core v1.2] 반영일 {c['last_processed_date']} (누락 {c['missed_nyse_days']}일) | "
        f"자산 {c['equity_usd']:,.2f} USD ({c['return_pct']:+.2f}%, MDD {c['max_drawdown_pct']:.2f}%) | "
        f"레짐 {c['regime']} · {c['risk_state']}"
    )
    line3 = (
        f"3. [Track #2 v1.1] 반영일 {t['last_processed_date']} (누락 {t['missed_nyse_days']}일) | "
        f"6슬리브 수익 {t['return_range_pct'][0]:+.2f}%~{t['return_range_pct'][1]:+.2f}% | "
        f"강제청산 {t['forced_liquidations']}건 · RegT위반 {t['regt_rebalance_breaches']}건 · IBKR 최저유지 {min_eq}"
    )
    arena_note = (
        "30일 완주 완료 — 봉인된 arena_30d_postmortem.py 1회 실행 가능!"
        if a["completed_ready_for_postmortem"]
        else f"남은 거래일 {a['remaining_trading_days']}일 (예상 완주 2027-01-08, 중간 순위 비노출)"
    )
    line4 = (
        f"4. [AI 아레나] {a['trading_days_completed']}/{a['total_trading_days']}일 ({a['status']}, "
        f"반영일 {a['current_trading_date_et']}, 누락 {a['missed_nyse_days']}일, 사이클 {a['cycles_run']}회) | {arena_note}"
    )
    detail = ", ".join(s["alerts"] + s["warnings"]) if (s["alerts"] or s["warnings"]) else "이상 없음"
    line5 = (
        f"5. [잠금 무결성] Core={'PASS' if c['lock_ok'] else 'FAIL'} / "
        f"Track#2={'PASS' if t['lock_ok'] else 'FAIL'} / "
        f"Arena={'PASS' if a['lock_ok'] else 'FAIL'} | 특이사항: {detail}"
    )
    return "\n".join([line1, line2, line3, line4, line5])


def run_self_test() -> int:
    checks: List[Tuple[str, bool]] = [
        ("Christmas 2026 holiday", not is_nyse_trading_day(date(2026, 12, 25))),
        ("New Year 2027 holiday", not is_nyse_trading_day(date(2027, 1, 1))),
        ("Before 16:20 ET (EST)", expected_last_completed_nyse_session(datetime(2026, 12, 15, 21, 15, tzinfo=timezone.utc)) == "2026-12-14"),
        ("After 16:20 ET (EST)", expected_last_completed_nyse_session(datetime(2026, 12, 15, 21, 25, tzinfo=timezone.utc)) == "2026-12-15"),
        ("After 16:20 ET (EDT summer)", expected_last_completed_nyse_session(datetime(2026, 7, 15, 20, 25, tzinfo=timezone.utc)) == "2026-07-15"),
        ("Before 16:20 ET (EDT summer)", expected_last_completed_nyse_session(datetime(2026, 7, 15, 20, 15, tzinfo=timezone.utc)) == "2026-07-14"),
        ("Holiday gap 12/24->12/28 = 1d", count_missed_nyse_sessions("2026-12-24", "2026-12-28") == 1),
        ("Same day = 0d", count_missed_nyse_sessions("2026-12-16", "2026-12-16") == 0),
    ]
    failed = [name for name, ok in checks if not ok]
    if failed:
        print(f"SELF_TEST_FAIL: {failed}", file=sys.stderr)
        return 1
    print(f"OPS_MORNING_BRIEF_SELF_TEST_PASS ({len(checks)}/{len(checks)})")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Read-only 5-line morning trading ops briefing.")
    p.add_argument("--json", action="store_true", help="Output structured JSON instead of 5-line Korean text")
    p.add_argument("--self-test", action="store_true", help="Run offline NYSE calendar/DST self-test")
    args = p.parse_args(argv)

    if args.self_test:
        return run_self_test()

    try:
        core = fetch_json(STATE_URLS["core"])
        track2 = fetch_json(STATE_URLS["track2"])
        arena = fetch_json(STATE_URLS["arena"])
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        print(f"REMOTE_FETCH_ERROR: {exc}", file=sys.stderr)
        return 2

    summary = build_summary(core, track2, arena)
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(format_five_lines(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
