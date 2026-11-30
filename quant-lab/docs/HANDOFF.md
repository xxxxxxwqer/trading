# 인계 문서: quant-lab (다른 AI 또는 새 세션에게 넘길 때)

> 최종 갱신 2026-11-30 16:30 KST. 이 파일 하나만 읽으면 작업을 이어받을 수 있도록 썼다.
> 구성: 1 요약 · 2 규칙 · 3 설계 불변식 · 4 지금까지 한 것 · 5 실데이터 결과 · 6 이제 할 일(우선순위) · 7 실행 방법과 환경 · 8 새 AI에게 줄 첫 지시문.

## 1. 프로젝트 한 줄 요약
미국 주식·ETF **연구·백테스트 에이전트**(Python). 원래 1분봉 일중 전략 중심이었고, 국내 증권사 비용을 견디는 **일봉 저회전 경로**를 추가했다. 실주문은 절대 내지 않는다. 핵심은 논문 근거, 과최적화·미래정보 누수·비용 검증이다. 사용자는 한국 거주자로 국내 증권사 계좌를 쓸 가능성이 높다(수수료 편도 7~25bp, 공매도·레버리지 사실상 불가).

## 2. 반드시 지킬 규칙
1. **실주문 금지.** 브로커 API로 주문을 보내는 코드를 만들지 않는다.
2. **API 키를 저장소에 넣지 않는다.** (`ANTHROPIC_API_KEY`, Alpaca 키 등은 환경변수만)
3. **GitHub 푸시는 사용자가 따로 요청할 때만.** 지금까지 모든 커밋은 로컬에만 있다. 사용자의 GitHub 저장소는 `xxxxxxwqer/trading`이지만, Claude GitHub App이 설치되지 않아 푸시가 거절된 적이 있다.
4. 사용자에게는 **한국어**로 답한다. 결과부터, 숫자에는 출처나 "직접 계산/시뮬레이션"을 밝힌다. 사용자는 비전공자라 실행 안내는 클릭 단위로 쓴다.
5. 컨텍스트 문서(`docs/quant_context.md`)는 **전문가용**으로 유지한다(사용자 요청). 학습 문서(`docs/learn/`)는 건드리지 않기로 했다.
6. 확인하지 못한 사실은 "확인 못 함"이라고 적는다. 지어내지 않는다.
7. 결과는 연구 결과로만 전달한다. 개인 맞춤 투자 권유를 하지 않는다.

## 3. 설계 불변식 (코드를 고칠 때 깨면 안 되는 것)
- **타이밍:** 전략은 봉 t 종가 시점에 목표 비중 `w[t]`만 만든다. 엔진이 `held = w.shift(1)`로 t+1부터 수익을 준다(`backtest/engine.py`). 미래 데이터를 잘라도 과거 비중이 같아야 한다(`tests/test_no_lookahead.py`, `tests/test_daily.py::test_tsmom_is_causal`).
- **일중 전략은 매일 마감 청산**(`flat_eod=True`). 보유형(일봉) 전략은 `flat_eod=False`이고 `walk_forward`·`cost_stress`가 이 값을 그대로 전달한다.
- **시도 횟수 장부:** 모든 실행은 `<out_dir>/trials.jsonl`에 기록되고, 누적 시도 수가 Deflated Sharpe의 N이 된다. 파라미터 그리드는 작게, 사전에 정한다. 장부를 지우지 않는다.
- **판정:** `agent/pipeline.py`의 `CRITERIA`(컨텍스트 G장)와 `ACCOUNT_CRITERIA`(G2장).
- **보유형 전략은 패시브 쌍둥이를 이겨야 한다:** 새 보유형 전략을 만들면 `benchmark_weights()`(같은 자산·크기로 항상 롱)를 반드시 구현한다. 없으면 위험 프리미엄만으로 PROMISING이 나온다(5절 근거).
- **비용 스트레스:** 0·1·2·3배와 손익분기 비용(`break_even_bps`)을 보고한다.

## 4. 지금까지 한 것
### 1~3단계 (최초 요청, 완료)
- **1단계 논문 컨텍스트:** `docs/quant_context.md` 약 1,660줄. 맨 앞에 목차와 질문별 지도. 0, A~F, I~N, P~Z, AA~AI장 + O(구현 후보 1~40번), G·G2(판정 기준), H(의도적으로 뺀 것). 인스타그램 게시물 선별은 `docs/instagram_digest.md`.
- **2단계 백테스트·리서치 에이전트:** 엔진, 일중 전략 5개(`intraday_momentum`, `intraday_momentum_hmm`, `noise_area`, `orb`, `pairs_kalman`), 검증(워크포워드, DSR, PBO, 무작위 부호 검정, purged k-fold), 에이전트·리포트, 선택형 Claude 코멘트(`--llm`).
- **3단계 한국어 학습 문서:** `docs/learn/00~06`.

### 이번 세션의 코드 작업 (O표 31·37·25번, 2026-11-30)
- **31 국내 수수료·G2:** `backtest/costs.py`에 `commission_bps`, `ACCOUNT_PRESETS`(`us`=주당 $0.0035, `kr_event`=7bp, `kr_base`=25bp), `CostModel.for_account()`, `one_way_bps()`(수수료 + 슬리피지). `pipeline._account_check()`가 계좌별 Sharpe, 손익분기 ≥ 2 × 편도 비용, 숏 제거 Sharpe, 1배 상한 Sharpe를 보고 FEASIBLE/NOT_FEASIBLE을 정한다. 실패하면 "PROMISING (US account only)". CLI `--commission-bps`, `--account`.
- **37 일봉 모드 + 다자산 TSMOM:** `config.is_daily()`, `data/base.daily_index()`(UTC 자정 스탬프도 같은 날짜로 뉴욕 09:30에 찍음), Yahoo 일봉 `auto_adjust=True`(총수익 가격), 합성 일봉(`trend_strength`, `trend_halflife`, `drift_annual`). `strategies/tsmom.py`: MOP 2012 규칙(12개월 부호, EWMA 질량중심 60일 × 261, 자산당 40%/σ, 롱온리, 총노출 ≤ 1, 매월 첫 거래일 결정, 무거래 구간 `min_change=0.05`).
- **25 국면표:** `backtest/regimes.py`. 첫 종목의 t−1 20일 변동성으로 확장 3분위(low/mid/high) 성과표, 상위 5·10일 제거 Sharpe.
- **패시브 쌍둥이 기준(G표 새 행, 계획에 없던 추가):** 추세 없는(드리프트 연 4%만 있는) 합성 데이터에서 롱온리 TSMOM이 Sharpe 0.66, DSR 1.00, 랜덤 백분위 100%로 PROMISING이 나왔다. 랜덤 부호 검정의 귀무가 "기대수익 0"이라 위험 프리미엄을 못 거르기 때문이다. 그래서 `Strategy.benchmark_weights()`와 `metrics.alpha_vs_benchmark()`(Newey-West 10일)를 추가하고, 보유형 전략은 알파 t > 2.0을 요구한다. 결과: 추세 없음 알파 t 1.48 → REJECT, 추세 심음 7.72 → PROMISING. 시드 1~6에서도 추세 있음 2.9~6.6, 없음 −1.6~0.9로 갈렸다.
- **설정 파일:** `configs/synthetic_daily_tsmom.json`, `synthetic_daily_null.json`, `yahoo_daily_tsmom.json`.
- **테스트:** `tests/test_daily.py` 21개 추가, 전체 60개 통과(약 35초).
- **문서:** 컨텍스트 O표 25·31·37 "구현됨", 32·39 "일부 구현" 표시, G표에 쌍둥이 기준 행과 설명, G2 문구를 코드와 일치(편도 비용 = 수수료 + 슬리피지, 7bp 계좌면 손익분기 16bp). README에 일봉 실행 절.
- **커밋(로컬 `main`):** `93d6182`(코드), `21f99db`(실데이터 결과 기록), 이 문서 갱신 커밋.

### 후속 세션의 코드 작업 (할 일 1~4번 완료, O표 33·38·40번, 2026-11-30)
- **할 일 1번 (15-ETF 다자산 롱온리 TSMOM 1회 사전등록):** `configs/yahoo_daily_tsmom_15.json` 추가. 자산 15개(주식 `SPY, EFA, EEM, VNQ` / 채권 `IEF, TLT, TIP, LQD` / 원자재 `GLD, SLV, DBC, USO` / 통화 `UUP, FXE, FXY`), 시작일 `2007-03-01`(UUP 상장 직후)~`2026-10-30`, 기존 MOP 2012 규칙·파라미터 고정(재튜닝 금지). 이전 6-ETF REJECT 결과를 `reports/yahoo_daily_tsmom/trials.jsonl`에 선기입해 Colab 새 세션에서도 DSR 시도 횟수 `N=2`가 누락되지 않도록 했다.
- **할 일 2번 (O33·O40 원화 세후 연도별 손익 열):** `backtest/tax.py` 신설(`align_fx_series`, `annual_krw_after_tax`). `yahoo` 실행 시 `KRW=X` 일별 종가를 사후 회계 전용으로 불러와(미가용 시 상수 1,350원 폴백) 연도별 원화 세전·세후 손익을 계산한다. `us_direct`(250만 원 공제, 22%, 손실 이월 없음)와 `kr_listed_etf`(15.4% 배당소득세, 공제 없음, 연 2,000만 원 초과 시 종합소득세·건보료 위험 플래그)를 나란히 비교한다. CLI `--tax-account`, `--capital-krw` 추가. **보고 전용이며 G2 판정에는 절대 쓰지 않는다.**
- **할 일 3번 (O38 저회전 이벤트 전략):** `data/events.py`(순수 달력 함수 `us_market_holidays`, `trading_day_of_month`, `trading_days_left_in_month`, `next_us_trading_day` + `federalreserve.gov` 공식 정기 FOMC 발표일 2000~2026년 216개, 긴급회의 제외) 및 `strategies/events.py`(`turn_of_month` −1~+3 거래일, `fomc_drift` 정기 FOMC 직전 1일 보유) 구현. 두 전략 모두 `flat_eod=False`, 완전 인과적(`index[t+1]` 미참조), `benchmark_weights()` 패시브 쌍둥이 구현, 파라미터 1세트 사전등록. `pipeline._subperiods()`가 발표 전·후 구간(`2008-01-01` / `2015-01-01`) 성과를 자동 분리 보고한다. 설정: `configs/yahoo_daily_events.json`, `configs/synthetic_daily_events.json`.
- **할 일 4번 (일중 전략 국내 계좌 G2 실패 확인):** `configs/synthetic_intraday_kr_check.json`(기존 일중 5개 전략 + `primary_account: "kr_event"`)과 단위 테스트 추가.
- **Windows 견고성 & 리포트:** `pipeline.py`·`report.py` 파일 입출력에 `encoding="utf-8"` 명시, `report.md`는 순수 ASCII 유지, `_append_trials`가 실제 `verdict`를 기록하도록 보완.
- **테스트 (`tests/test_events_and_tax.py` 추가):** 로컬 Windows PC의 애플리케이션 제어 정책(numpy DLL 차단) 때문에 로컬 `pytest -q`는 실행 못 함(정적 컴파일 48파일 및 순수 파이썬 달력·세금 검증은 통과). Colab에서 3개 파이프라인(`yahoo_daily_tsmom_15`, `yahoo_daily_events`, `synthetic_intraday_kr_check`)이 끝까지 정상 실행되어 실데이터 리포트를 생성했다(`pytest -q` 개별 출력 로그는 미전달되어 통과 건수는 확인 못 함).

## 5. 실데이터 결과 (2026-11-30, 사용자가 Google Colab에서 실행)
### 5-1. 6-ETF 롱온리 TSMOM (시도 #1)
- 6개 ETF(SPY, EFA, IEF, TLT, GLD, DBC), 2006-03~2026-10, OOS 2008-03 이후 4,697일, OOS 결정 125회.
- **판정 REJECT.** OOS Sharpe 0.68(`kr_event` 0.66, `kr_base` 0.60), CAGR 5.7%, 변동성 8.7%, MDD −16.6%, t 2.93(< 3.0).
- **패시브 쌍둥이 Sharpe 0.75로 전략보다 높다.** 알파 연 1.4%, 알파 t 1.01, 베타 0.83, 상관 0.70. 성과는 분산과 변동성 비례 배분에서 나왔고, 12개월 추세 타이밍의 추가 기여는 확인되지 않았다.
- **G2 FEASIBLE:** 손익분기 202bp(기준 16bp). 회전율이 매우 낮아 비용 영향이 거의 없다.
- **국면:** SPY 변동성 중간 구간이 손익의 70%. 고변동성 구간 Sharpe 0.28로 "위기 알파"가 안 보인다. 롱온리라 하락 추세에서 숏으로 벌던 부분이 없기 때문이다(컨텍스트 AI1 "국내 계좌로 옮길 때의 핵심 문제" 2번의 예측과 일치). 상위 5·10일 제거 Sharpe 0.59/0.53.

### 5-2. 15-ETF 롱온리 TSMOM (시도 #2, 사전등록 1회, `run 20261130-072419`)
- 15개 ETF(`SPY, EFA, EEM, VNQ, IEF, TLT, TIP, LQD, GLD, SLV, DBC, USO, UUP, FXE, FXY`), 2007-03-01~2026-10-30, OOS 2009-03~2026-10 (4,446일, 결정 173회, DSR 시도 수 `N=2`).
- **판정 REJECT** (G2 `FEASIBLE`, 손익분기 147.3bp). OOS Sharpe 0.70(`kr_event` 0.67, `kr_base` 0.58), CAGR 3.8%, 변동성 5.6%, MDD −11.2%, t 2.94(≤ 3.0).
- **패시브 쌍둥이 Sharpe 0.83으로 전략보다 더 높다.** 알파 연 0.5%, **알파 t 0.58**(베타 0.78, 상관 0.73). 자산을 6개→15개로 늘렸더니 패시브 쌍둥이도 0.75→0.83으로 강해졌고 추세 타이밍 알파는 오히려 약해졌다(1.01→0.58). 고변동성 구간 Sharpe 0.05(P&L 2.0%), 중간 변동성 구간이 P&L의 86.6%.
- **원화 세후(5,000만 원, `kr_event`, 실제 `KRW=X`):** `us_direct` 기말 7,359만 원(세금 524만 원, 세전 CAGR 2.7% → 세후 2.2%), `kr_listed_etf` 기말 6,969만 원(세금 744만 원, 세후 1.9%).
- **결론:** 사전등록 약속대로 **"국내 롱온리 ETF로는 12개월 추세 타이밍의 추가 알파 근거 없음"**으로 정리하고 이 방향은 **접는다(파라미터 재튜닝 금지).**

### 5-3. 저회전 이벤트 전략 (`run 20261130-072437`, SPY 2000-01-03~2026-10-30, OOS 6,244일)
- **`turn_of_month[SPY]` (−1~+3 거래일):** **REJECT**, **G2 NOT_FEASIBLE**. OOS Sharpe 0.31(`kr_event` 0.10, `kr_base` −0.44), CAGR 2.1%, MDD −18.5%, t 1.53, 손익분기 11.3bp(< 16bp), 패시브 쌍둥이 Sharpe 0.59, 알파 t 0.35. 발표 전(`pre-2008`) Sharpe 0.27(알파 t 0.23) / 후(`post-2008`) 0.32(알파 t 0.28). 원화 세후 `us_direct` CAGR 0.7%(`kr_listed_etf` 0.4%).
- **`fomc_drift[SPY]` (정기 FOMC 직전 1일):** **REJECT**, **G2 NOT_FEASIBLE**. 전체 OOS Sharpe 0.44(`kr_event` 0.14, `kr_base` −0.65), CAGR 1.5%, MDD −9.3%, t 2.21, 손익분기 11.2bp(< 16bp), 알파 t 1.71.
  - **발표 전·후 극명한 붕괴(`2015-01-01`, Lucca & Moench 2015):** `pre-2015`(3,269일) Sharpe **0.83** · t **3.00** · 알파 t **2.86** → `post-2015`(2,975일) Sharpe **−0.04** · t **−0.13** · 알파 t **−0.67** (발표 후 완전 소멸).
  - **환차익 과세 실증(AF3):** 2024년 달러 수익 −2.4% 손실인데 환율 1278→1467 상승으로 원화 +710만 원 흑자 → 세금 101만 원 발생.

### 5-4. 기존 분봉 전략의 국내 계좌(G2) 실패 예시 (`run 20261130-072452`, 합성 1분봉 2021~2023)
- 상세 표는 `docs/results/20261130_colab_verification.md` 참조.
- **5개 일중 전략 전부 G2 NOT_FEASIBLE.** 강한 모멘텀(`momentum_beta=0.4`)을 심어 미국 계좌에서 Sharpe 6.73 / 3.38이 나온 `intraday_momentum`·`intraday_momentum_hmm`조차 손익분기 13.7bp / 12.5bp(< 16bp)로 `PROMISING (US account only)` 판정(`kr_base`에서는 Sharpe −6.76 / −4.03). `noise_area`(4.2bp), `orb`(4.7bp), `pairs_kalman`(0.7bp, 일 회전율 23.2배, `kr_event` Sharpe −64.46) 모두 국내 수수료에서 실패.

## 6. 이제 할 일 (우선순위, 사용자 확인 후 진행)
1. **O32 나머지:** 숏만 성과 분리(일중 전략용).
2. 나머지 O표 후보: 21 거래 중단 플래그, 22 Rule 201, 23 MOC 청산, 26 CUSUM 감시, 39 무거래 구간 일반화 등.
3. (선택) 국내 롱온리 TSMOM·월말·FOMC가 모두 REJECT된 만큼, 다음 연구 방향은 컨텍스트 AI장 기준 **저비용 패시브/리스크패리티·채권/캐리·다중 팩터(밸류+모멘텀+퀄리티)** 등 롱온리 계좌에 본질적으로 맞는 저회전 축으로 재설계 검토.

## 7. 실행 방법과 환경
- **사용자 PC(Windows)에서는 로컬 실행이 안 된다.** 설치는 되지만 Windows 애플리케이션 제어 정책(스마트 앱 컨트롤로 추정)이 numpy DLL을 막는다(`DLL load failed while importing mtrand`). 보안 기능을 끄라고 권하지 않는다.
- **실데이터 및 전체 `pytest`는 Google Colab에서 돌린다(확인된 방법).**
  1. 새 Colab 노트 코드 칸 1(업로드 + 테스트 검증):
     ```python
     from google.colab import files
     import zipfile, os
     up = files.upload()                      # quant-lab-v2.zip 선택
     zipfile.ZipFile(list(up)[0]).extractall("/content")
     os.chdir("/content/quant-lab")
     !pip install -q yfinance pytest
     !PYTHONPATH=src pytest -q
     ```
  2. 코드 칸 2(15-ETF TSMOM 1회 + 월말/FOMC 이벤트 + 분봉 `kr_event` 확인):
     ```python
     !PYTHONPATH=src python -m quantlab run --config configs/yahoo_daily_tsmom_15.json
     !PYTHONPATH=src python -m quantlab run --config configs/yahoo_daily_events.json
     !PYTHONPATH=src python -m quantlab run --config configs/synthetic_intraday_kr_check.json
     ```
  3. 코드 칸 3(리포트 3건 화면 출력):
     ```python
     import glob
     for name, pat in [
         ("15-ETF TSMOM", "/content/quant-lab/reports/yahoo_daily_tsmom/*/report.md"),
         ("EVENTS (TOM & FOMC)", "/content/quant-lab/reports/yahoo_daily_events/*/report.md"),
         ("INTRADAY KR CHECK", "/content/quant-lab/reports/synthetic_intraday_kr_check/*/report.md"),
     ]:
         paths = sorted(glob.glob(pat))
         print("=" * 70 + f"\n[{name}]\n" + "=" * 70)
         print(open(paths[-1], encoding="utf-8").read() if paths else "리포트 없음")
     ```
  Colab 세션이 끝나면 `trials.jsonl`도 사라진다. 이번 `quant-lab-v2.zip`에는 이전 6-ETF REJECT 기록 1건이 `reports/yahoo_daily_tsmom/trials.jsonl`에 미리 들어 있어 15-ETF 실행 시 자동으로 `N=2`로 집계된다.
- **이 클라우드 작업 환경**은 프록시가 Yahoo·Stooq를 막는다(403). 여기서는 합성 데이터와 테스트만 돌린다. Yahoo 경로는 yfinance 출력 모양(MultiIndex 열, 날짜 인덱스)을 흉내 낸 가짜 데이터로 끝까지 도는 것을 확인했다.
- 설치(일반): `pip install -e ".[dev,yahoo]"`, Python 3.10 이상.
- 커밋 작성자: `git -c user.name="quant-lab" -c user.email="quant-lab@users.noreply.github.com" commit ...`
- 공유 폴더 갱신(Claude 프로젝트 환경일 때): `/mnt/project-files/quant-lab/`에 저장소 사본, `/mnt/project-files/quant-lab.zip`은 `git archive --format=zip --prefix=quant-lab/ -o /mnt/project-files/quant-lab.zip HEAD`로 다시 만든다.

## 8. 새 AI에게 줄 첫 지시문 (복사해서 사용)
```
너는 quant-lab 저장소를 이어받는 퀀트 리서처이자 파이썬 엔지니어이자 튜터다.
먼저 docs/HANDOFF.md 전체를 읽고, docs/quant_context.md의 "목차와 질문별 지도", G·G2장, AI장, O표를 읽어라.
규칙: 실주문 코드 금지, API 키 저장 금지, GitHub 푸시는 내가 요청할 때만, 답은 한국어로,
확인 못 한 사실은 "확인 못 함"으로 표시, 투자 권유 금지(연구 결과로만 설명).
현재 상태: 6개 ETF 롱온리 TSMOM 실데이터 결과는 REJECT(패시브 쌍둥이 대비 알파 t 1.01).
작업: HANDOFF.md 6절 "이제 할 일" 중 내가 고른 번호만 한다. 기본은 1번(자산 수를 늘린 TSMOM,
실행 전에 목록을 고정하고 나에게 확인받기). 숫자를 바꿔 다시 돌리는 과최적화는 하지 마라.
불변식: 엔진의 w.shift(1) 타이밍, 시도 횟수 장부(trials.jsonl), 보유형 전략의 benchmark_weights.
모든 변경 후 pytest -q가 통과해야 한다(현재 60개).
내 PC(Windows)는 보안 정책 때문에 numpy가 막히므로, 실데이터 실행은 HANDOFF.md 7절의 Colab 코드로 안내하라.
끝나면 바꾼 것, 테스트 결과, 내가 Colab에서 실행할 코드를 한국어로 짧게 보고하라.
```
