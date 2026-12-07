# Cross-AI Quant Strategy Audit Protocol (Antigravity + Claude Code)

새 전략·파라미터 변경·위성 Pod 합류 전 **반드시 통과해야 하는 2-AI 교차 검증(Builder vs Red-Team Auditor)** 표준 규약입니다.  
기본 판정은 항상 **`REJECT` (거부)**이며, 아래 기계적 게이트와 6대 적대적 감사 항목을 **모두 `PASS`**한 경우에만 가상 펀드(`hedge-fund/config.json`)에 편입합니다.

---

## 1. 3단계 검증 루프

| 단계 | 담당 | 실행 방법 | 통과 조건 |
| :---: | :--- | :--- | :--- |
| **Stage 1. Builder** | 설계 모델 (Antigravity / Gemini 등) | 가설 수립 → 코드 구현 → QuantConnect 또는 로컬 백테스트 실행 | 재현 가능한 코드 + 전체 구간/비용 반영 결과 산출 |
| **Stage 2. Mechanical Gate** | 자동 감사 스크립트 (`audit.py`) | `PYTHONPATH=hedge-fund/src python -m hedge_fund audit` | 6대 정적/단위테스트/해시/비용 가드레일 전부 `PASS` |
| **Stage 3. Red-Team Auditor** | **다른 AI 모델** (Antigravity 모델 전환, `/boost`, 또는 Claude Code) | 생성된 `hedge-fund/audit/LATEST_AUDIT_PACKET.md` + `git diff` + QuantConnect 로그를 입력해 아래 감사 프롬프트 실행 | 6대 항목 전부 `PASS` + 치명적 결함 `0건` |

---

## 2. Red-Team 감사 6대 필수 체크리스트 (1개라도 `FAIL` 시 즉시 거부)

1. **Zero Look-Ahead (미래정보 유출 차단)**
   - `t`일 진입/리밸런싱 시그널이 오직 `t-1`일까지 마감된 종가·지표만 사용하는가?
   - `shift(-k)`, 장중 미마감 종가 참조, 사후 필터링(전 기간 평균/변동성 사용)이 없는가?
2. **Survivorship & Roll-Adjustment Integrity (생존편향·선물 롤조정)**
   - ETF/FX/선물만 사용하는가? 개별주 포함 시 Point-in-Time 구성종목이 보장되는가?
   - 선물 전략은 Yahoo 비조정 가격이 아니라 QuantConnect `BACKWARDS_RATIO` 롤조정 연속선물 + 자동 만기 롤오버로 검증되었는가?
3. **Realistic Cost & Turnover Survival (거래비용 생존력)**
   - 미국 기준(`>= 5bp/side`)과 한국 일반 계좌(`26bp/side`) 또는 IBKR 실제 선물/FX 수수료·스프레드 차감 후에도 알파가 남는가?
   - 연간 회전율이 지나치게 높지 않은가? (목표: 코어 `<= 10x/yr`, 위성 `<= 15x/yr`)
4. **Overfitting & Multiple-Testing Discipline (과최적화·다중검정)**
   - `hedge-fund/audit/trials.jsonl`에 누적 시도 횟수(`N`)가 정직하게 기록되었는가?
   - 파라미터 개수가 과도하게 많지 않으며(규칙당 핵심 파라미터 3개 이하 권장), 구간 분할(예: 2015–2020 vs 2021–2026)에서도 성과가 붕괴하지 않는가?
5. **Portfolio-Level Accretion (펀드 전체 개선 여부)**
   - **GATE 1:** 신규 위성 Pod 단독 비용 차감 후 `Net Sharpe >= 0.50`인가?
   - **GATE 2:** 기존 코어(60% ETF Vol-Parity + 40% Risk Parity 3)에 합쳤을 때 **혼합 펀드의 Sharpe가 코어 단독 Sharpe보다 실제로 상승**하고, MDD가 악화되지 않는가?
6. **Operational & Tail-Risk Resilience (예외·폭락장 방어)**
   - 결측 바, 상장 전 구간, `-5%/-10%` 낙폭 스로틀, 멱등성(같은 날 2회 실행 시 중복 주문 없음) 단위 테스트가 모두 통과하는가?

---

## 3. 바로 복사해서 쓰는 Red-Team 감사 프롬프트

### 방법 A — Antigravity에서 모델 전환(또는 `/boost`) 후 입력
```text
너는 지금부터 적대적 퀀트 리스크 감사자(Red-Team Auditor)다.
기본 판정은 무조건 REJECT(거부)다.
hedge-fund/QUANT_AUDIT_PROTOCOL.md의 6대 체크리스트와
hedge-fund/audit/LATEST_AUDIT_PACKET.md(및 아래 QuantConnect 결과/git diff)를 검토해서:
1. 이 전략이 실전에서 깨질 수 있는 치명적 결함(룩어헤드, 생존편향, 롤오버 왜곡, 거래비용 과소추정, 과최적화)을 최우선으로 찾아라.
2. 6개 항목별로 [PASS / FAIL / CONDITIONAL] 판정과 1~2줄 근거를 표로 출력하라.
3. 최종 판정(APPROVE 또는 REJECT)과 수정이 필요한 정확히 1~3가지 액션만 제시하라.
```

### 방법 B — Claude Code 터미널에서 1줄 실행
```bash
claude -p "Read hedge-fund/QUANT_AUDIT_PROTOCOL.md and hedge-fund/audit/LATEST_AUDIT_PACKET.md, inspect git diff main, and deliver a strict Reject-by-Default Red-Team quant audit against all 6 criteria in Korean."
```

---

## 4. `RESEARCH (0%)` → `ACTIVE` 정식 편입 절차

1. QuantConnect 검증 결과를 `audit` 명령으로 기록:
   ```powershell
   $env:PYTHONPATH="hedge-fund/src"
   python -m hedge_fund audit --record-trial --name "fx_fut_v2" --sat-sharpe 0.62 --core-sharpe 0.95 --blended-sharpe 1.04 --sat-mdd -14.2 --turnover 7.5 --days 2500 --notes "QC 2015-2026 BACKWARDS_RATIO"
   ```
2. Stage 2(자동 게이트) `PASS` + Stage 3(다른 AI 모델 Red-Team 감사) `APPROVE` 확보
3. `hedge-fund/config.json`의 해당 Pod 상태를 `ACTIVE`로 전환하고, `fund_state.json`의 의도적 버전 업그레이드 로그와 함께 새 SHA-256 해시를 기록
