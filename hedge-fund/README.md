# Automated Multi-Asset Hedge Fund (Virtual $100k Paper)

실돈 **$0**, 서버비 **$0**로 GitHub Actions 위에서 매일 자동 운용되는 가상 헤지펀드(`$100,000` 페이퍼 원장) + QuantConnect 위성 연구 + 자체 FX Replay 스튜디오 패키지입니다.

## 구성 요약

| 구성 요소 | 경로 | 상태 |
| :--- | :--- | :---: |
| **코어 가상 펀드 엔진 (60% ETF Vol-Parity + 40% Risk Parity 3 + CIO)** | `src/hedge_fund/` + `config.json` | **ACTIVE (매일 자동 운용)** |
| **가상 펀드 실시간 대시보드** | `../docs/fund/index.html` (`https://xxxxxxwqer.github.io/trading/fund/`) | **LIVE** |
| **매일 자동 실행 워크플로 (평일 22:15 UTC / 07:15 KST)** | `../.github/workflows/hedge_fund_daily.yml` | **ACTIVE** |
| **FX·선물 위성 전략 QuantConnect 단일 파일 검증기** | `quantconnect/fx_futures_satellite_research.py` | **RESEARCH (0% · 게이트 검증 대기)** |
| **FX Replay 스타일 자체 웹 스튜디오** | `replay_studio/index.html` | **READY (더블클릭 즉시 실행)** |
| **QuantConnect(LEAN) 멀티포드 스캐폴드** | `lean_fund/` | **READY** |

## 검증 결과 (2005–2026 동일 코드 21.8년 실데이터 백테스트)
- **Virtual Core (60/40 + CIO -5%/-10% 스로틀, 편도 5bp):** `$100,000 → $437,793` (`CAGR +7.02%`, **Sharpe `+1.03`** vs SPY `+0.63`, **MDD `-12.88%`** vs SPY `-55.19%`, 연 회전율 `3.32x`)
- **단위 테스트:** `hedge-fund/tests/` (5/5) + `hedge-fund/lean_fund/tests/` (5/5) 전원 통과
- **위성 합류 기준 (Deployment Gate):** QuantConnect 롤조정 실데이터에서 **① 비용 차감 후 Net Sharpe >= 0.50** AND **② 코어+위성 혼합 Sharpe > 코어 단독 Sharpe** 동시 충족 시에만 `config.json`에서 활성화
