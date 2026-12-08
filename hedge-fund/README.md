# Automated Multi-Asset Hedge Fund (Virtual $100k Paper · v1.2)

실돈 **$0**, 서버비 **$0**로 GitHub Actions 위에서 매일 자동 운용되는 가상 헤지펀드(`$100,000` 페이퍼 원장) + QuantConnect 검증 + 자체 FX Replay 스튜디오 + 2-AI 교차 감사(Antigravity ↔ Claude Code) 패키지입니다.

## 구성 요약 (`v1.2.0-kr-event-8bp-hardened`)

| 구성 요소 | 경로 | 상태 |
| :--- | :--- | :---: |
| **코어 가상 펀드 엔진 (60% ETF Vol-Parity + 40% Risk Parity 3 + `BIL` T-Bill 예치 + CIO `-5%/-10%`)** | `src/hedge_fund/` + `config.json` | **ACTIVE (매일 자동 운용)** |
| **가상 펀드 실시간 대시보드** | `../docs/fund/index.html` (`https://xxxxxxwqer.github.io/trading/fund/`) | **LIVE** |
| **매일 자동 실행 워크플로 (평일 22:15 UTC / 07:15 KST)** | `../.github/workflows/hedge_fund_daily.yml` | **ACTIVE** |
| **FX·선물 위성 전략 QuantConnect 단일 파일 검증기** | `quantconnect/fx_futures_satellite_research.py` | **RESEARCH (0% · QC Trial #1 `-31%` 기각)** |
| **QuantConnect `v1.2` 코어 교차 검증기 (`8bp` · 5거래일 주기 · `BIL` 포함)** | `quantconnect/core_only_verification.py` | **READY** |
| **2-AI 교차 감사 규약 · 시행 기록 (`trials.jsonl`)** | `QUANT_AUDIT_PROTOCOL.md` · `audit/trials.jsonl` | **ACTIVE (Git 태그 `fund-lock-v1.2` 불변 잠금)** |
| **FX Replay 스타일 자체 웹 스튜디오** | `replay_studio/index.html` | **READY (더블클릭 즉시 실행)** |

## 검증 수치 및 투명 공개 사항 (Claude Red-Team 감사 반영)
- **동일 코드 19.2년 실데이터 검증 (`2007-09-04` ~ `2026-12-04`, 편도 `8bp` 한국 우대/IBKR 기준):**
  - `$100,000 → $345,882` (`CAGR +6.67%`, **Sharpe `+0.97`** vs SPY `+0.61`, **MDD `-12.56%`** vs SPY `-55.19%`, 연 회전율 `6.93x`)
- **수수료·세금 전제:**
  - `8bp`(한국 우대 `kr_event` / IBKR)에서는 `BIL` 자동 예치가 무이자 현금(`+6.21%`, Sharpe `+0.92`, MDD `-12.93%`)을 전 지표에서 상회합니다.
  - 반면 **한국 일반 수수료(`26bp`)**에서는 `BIL` 예치 시 회전율 비용으로 오히려 손해(`+4.20%` vs 무이자 `+4.99%`)이므로, 일반 수수료 계좌에서는 `BIL`을 끄고 스로틀 완화/해제를 검토해야 합니다.
  - `BIL` 수익은 거의 전액 월 분배금이므로 한국 거주자 기준 양도세(22%)가 아닌 **미국 배당소득 원천징수 15%**(금융소득 연 2,000만 원 이하 분리과세 종결)가 적용됩니다.
- **사후 선택 편향 주의:** `QQQ`·`XLK` 편입은 2010년 이후 미국 기술주 강세를 반영한 선택으로, 비-기술주 광범위 ETF 대비 연 `~1.0~1.5%p`의 수익률 민감도가 존재합니다.
- **운영 안전장치 (`v1.2`):** 30거래일 초과 중단 시 날짜 무음 건너뛰기 금지(즉시 중단 + `--allow-catchup` 전 기간 순차 복구), 일간 가격 이상치 가드(위험 ETF `±15%` / `BIL ±5%`), 복리 NAV 원장 대조, 불변 Git 태그(`fund-lock-v1.2`) 해시 검증.
