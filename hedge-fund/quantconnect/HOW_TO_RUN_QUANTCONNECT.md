# QuantConnect(LEAN) 위성 전략(FX·선물) 1-클릭 검증 가이드

가상 헤지펀드 코어(미국 ETF 60/40)가 매일 자동으로 도는 동안, **FX·선물 위성 전략이 합격 기준을 넘는지 QuantConnect 무료 클라우드에서 5분 만에 검증하는 방법**입니다.

---

## 1. QuantConnect 무료 실행 5단계

1. **[QuantConnect](https://www.quantconnect.com/) 무료 가입 & 로그인**
2. 좌측 메뉴 **`Lab` → `Create New Algorithm` (Python 선택)**
3. 기본으로 열린 **`main.py`의 내용을 전부 지우고**, 아래 파일의 코드를 **그대로 복사·붙여넣기**합니다:
   - `hedge-fund/quantconnect/fx_futures_satellite_research.py` *(단일 파일 — 다른 파일 추가 필요 없음)*
4. 우측 상단 파란색 **`Backtest`** 버튼 클릭 (약 20~60초 소요)
5. 백테스트가 끝나면 하단 **`Logs`** 탭 맨 아래에 출력되는 **`DEPLOYMENT GATE REPORT`** 블록과 상단 성과 화면을 캡처(또는 복사)해서 공유해 주세요!

---

## 2. 합격(Deployment Gate) 판정 기준

백테스트가 끝나면 코드가 자동으로 아래 두 가지 기준을 채점해 `Logs`에 출력합니다:

| 게이트 | 기준 | 의미 |
| :---: | :--- | :--- |
| **GATE 1** | `Satellite Net Sharpe >= 0.50` | 롤오버·수수료·스프레드를 모두 차감한 뒤에도 FX·선물 위성 자체의 수익성이 충분한가? |
| **GATE 2** | `Blended (75% Core + 25% Sat) Sharpe > Core-Only Sharpe` | 위성을 섞었을 때 기존 미국 ETF 코어만 굴릴 때보다 펀드 전체 위험조정 수익률이 실제로 올라가는가? |

- **둘 다 `PASS`:** 가상 헤지펀드(`hedge-fund/config.json`)에 위성 Pod를 정식 합류시킵니다.
- **하나라도 `FAIL`:** 위성은 `RESEARCH (0%)` 상태로 유지하고, 코어 가상 펀드만 안전하게 계속 운용하면서 다음 가설(예: FX 금리차 캐리 데이터 추가, 변동성 돌파 등)을 테스트합니다.

---

## 3. 참고 사항
- 코드 상단의 `MODE` 값을 `"SATELLITE_ONLY"`(기본) → `"BLENDED_75_25"` 또는 `"CORE_ONLY"`로 바꾸면 QuantConnect 공식 차트에서도 3가지 구성을 각각 직접 비교할 수 있습니다.
- 10년 이상(2015~2026)의 롤조정 연속선물 데이터를 쓰기 위해 연구 백테스트는 표준 선물(`ES`, `NQ`, `GC`, `CL`, `ZN`) + 가상 연구자본 `$1,000,000`으로 설정했습니다. 실제 소액 계좌 연결 시에는 마이크로 선물(`MES`, `MNQ`, `MGC`, `MCL`)로 치환합니다.
