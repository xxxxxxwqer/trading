# Track X 운영 가이드: 펀드 정시 외부 Cron · GitHub 밖 Dead-Man 감시 · 토큰 보안

작성일: `2026-12-15`  
기준: `hedge-fund/audit/PREMORTEM_master_roadmap_xy.md` §3 최소 보완 조건 반영.  
**핵심 원칙:** 기존 잠금 파일과 진행 중인 `.github/workflows/trading_cycle.yml`은 일절 수정하지 않습니다.

---

## 1. 펀드 `8~13시간` 크론 지연 해결 (코드 변경 0줄)

- **원인:** GitHub Actions 무료 `schedule: cron` (`15 22 * * 1-5`)은 최근 5회 연속 `8.5~13.6시간` 지연 실행되었습니다. (`drop_incomplete_today` 구조상 다음 날 ET 16:20 전에만 실행되면 NAV는 정상이나, 대시보드 반영이 반나절 늦습니다.)
- **해결 방법 (기존 아레나 외부 cron과 동일 방식):**
  - 이미 `hedge_fund_daily.yml`에 `workflow_dispatch`가 구현되어 있으므로, 사용 중인 외부 cron 서비스(예: `cron-job.org`)에 **월~금 `22:25 UTC` (`07:25 KST`)** 호출 1건만 추가합니다.
  - **Method:** `POST`
  - **URL:** `https://api.github.com/repos/xxxxxxwqer/trading/actions/workflows/hedge_fund_daily.yml/dispatches`
  - **Headers:**
    - `Accept: application/vnd.github+json`
    - `Authorization: Bearer <FINE_GRAINED_PAT>`
    - `X-GitHub-Api-Version: 2022-11-28`
  - **Body:** `{"ref":"main"}` *(워크플로 기본값 `run_tests_only: "false"`, `allow_catchup: "false"` 자동 적용)*
  - 기존 GitHub `schedule: cron`은 **백업**으로 그대로 둡니다. 이미 처리된 날짜는 `step`이 NOOP으로 안전하게 빠져나갑니다(최대 1~2건의 무해한 timestamp 확인 외 NAV 영향 없음).

---

## 2. GitHub 밖 Dead-Man 신선도 감시 (진짜 중단만 감지)

GitHub Actions 내부 알림은 **"실행 자체가 누락됨(cron 누락·토큰 만료·60일 비활성화)"**을 감지할 수 없고, 아레나의 정상 `cancelled`(concurrency 큐 교체)로 오경보가 쏟아집니다.

- **올바른 알림 기준:** 워크플로 성공/실패가 아니라 **`last_processed_date` vs 마지막 완료 NYSE 영업일** 비교! *(절대 `last_updated_utc`를 신선도 기준으로 쓰지 마세요 — 새 거래일 없는 수동 실행에도 갱신됩니다.)*
- **확인할 공개 JSON 2개 (인증 불필요, CORS `*`, 캐시 300초):**
  - Core v1.2: `https://raw.githubusercontent.com/xxxxxxwqer/trading/main/hedge-fund/state/fund_state.json` → `last_processed_date`, `strategy_integrity_verified`
  - Track #2 v1.1: `https://raw.githubusercontent.com/xxxxxxwqer/trading/main/hedge-fund/state/leveraged_state.json` → `last_processed_date`, `strategy_integrity_verified`, `sleeves.*.forced_liquidations`
- **통합 관제 페이지 (추가 커밋·Pages 배포 0건):**
  - https://xxxxxxwqer.github.io/trading/ops/
  - 미국 NYSE 공휴일(2026–2027)을 자동 반영해 `0일(정상) / 1일(크론 지연) / 2일+(중단 경고) / 25일+(CATCHUP_HALT 임박)`으로 구분 표시합니다.
- **외부 무료 Dead-Man 체크 예시 (선택):**
  - 별도 외부 모니터링(예: Healthchecks.io, UptimeRobot, 또는 로컬/개인 PC 주 1회 스크립트)에서 위 `raw.githubusercontent.com` JSON을 읽어 `missed_nyse_days >= 2`일 때만 알림 발송.

---

## 3. 외부 Cron 토큰 보안 체크리스트

- **Classic PAT(`repo` 전체 권한) 금지:** Classic PAT는 저장소 전체 쓰기 권한을 가지므로 제3자 cron 서비스에 맡길 때 위험 범위가 과도합니다.
- **권장 설정 (GitHub Fine-Grained PAT):**
  - Repository access: **Only select repositories → `xxxxxxwqer/trading`** (단일 저장소 한정)
  - Permissions: **Actions → Read and write** 만 부여 (`Contents` 쓰기 권한 불필요 — `workflow_dispatch` 트리거만 허용)
  - Expiration: 90일 또는 180일 설정 후, 개인 캘린더에 **만료 7일 전 갱신 알림** 등록.
- **아레나 완주(`2027-01-08`) 전까지 금지 사항:**
  - `.github/workflows/trading_cycle.yml` 수정 금지
  - `git` 히스토리 압축·리라이트 금지 (`state/llm_cycle_logs.json`의 과거분은 git 이력에서만 복원 가능)
  - 같은 Gemini 프로젝트에서 추가 LLM 배치 실행 금지 (아레나 LLM 에이전트 429 한도 오염 방지)
