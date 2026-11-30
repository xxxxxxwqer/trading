# quant-lab: 미국 주식 분봉 리서치·백테스트 에이전트

> **이 저장소는 주문을 내지 않습니다.** 증권사 API 연결, 주문 함수, 실계좌 키가 어디에도 없습니다.
> 하는 일은 "데이터 수집 → 전략 백테스트 → 과최적화 검증 → 리포트 작성"까지입니다.

## 무엇을 하는가

`quantlab run` 한 줄로 다음이 자동으로 돌아갑니다.

1. **데이터 로드**: 합성 데이터(오프라인), yfinance, Alpaca(무료 IEX), 로컬 CSV/Parquet 중 선택
2. **전략 백테스트**: 논문 기반 분봉 전략 5종 + 일봉 다자산 추세 1종 (`quantlab list`로 확인)
3. **워크포워드 검증**: 과거 120일로 파라미터를 고르고 다음 40일에 적용, 이를 반복해서 이어 붙인 "아웃오브샘플(OOS)" 성과만 보고
4. **과최적화 검사**: 비용 0·1·2·3배 스트레스, Deflated Sharpe(DSR), PBO, 무작위 방향 귀무검정, t>3 기준
5. **판정**: `PROMISING` / `REJECT` / `INSUFFICIENT_DATA`와 그 이유
6. **리포트**: `reports/<이름>/<시각>/report.md`, `report.json`, `equity.png`
7. (선택) Claude가 리포트를 한국어로 비평하는 코멘트 추가 (`--llm`)

## 설치

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"            # 핵심 + 테스트
pip install -e ".[yahoo]"          # yfinance를 쓸 때
pip install -e ".[alpaca]"         # Alpaca를 쓸 때 (requests만 필요)
pip install -e ".[llm]"            # Claude 코멘트를 쓸 때
```

Python 3.10 이상이 필요합니다.

## 바로 해보기 (인터넷 없이 됨)

```bash
quantlab list                                         # 전략 목록
quantlab run --config configs/synthetic_demo.json    # 효과를 심어 둔 합성 데이터 (약 2분)
quantlab run --config configs/synthetic_null.json    # 효과가 전혀 없는 합성 데이터 (약 1분)
pytest -q                                             # 테스트 60개 (약 35초)
```

두 결과를 비교하는 것이 첫 수업입니다. 효과를 심은 데이터에서는 해당 전략만 `PROMISING`이 나오고, 효과가 없는 데이터에서는 전부 `REJECT`가 나와야 엔진과 검증이 믿을 만합니다. 해설은 [docs/learn/04_validation.md](docs/learn/04_validation.md)에 있고, 미리 돌려 둔 결과는 [docs/sample_reports/](docs/sample_reports/)에 있습니다.

## 실데이터로 돌리기 (본인 PC에서)

| 소스 | 명령 | 받을 수 있는 범위 | 주의 |
|---|---|---|---|
| yfinance | `quantlab run --config configs/yahoo_60m.json` | 1분봉 약 30일, 2~30분봉 60일, 60분봉 약 730일 | 비공식 API라 차단·변경이 잦음. 30일로는 통계 결론 불가 |
| Alpaca 무료 | 환경변수 설정 후 `quantlab run --config configs/alpaca_1m.json` | 1분봉 2016년~ | **무료는 IEX 거래소만**(전체 거래량의 몇 %). 가격은 대체로 맞지만 거래량·고저가가 실제와 다름 |
| 로컬 파일 | `--source local` + config의 `source_kwargs.root` | 무제한 | 유료 벤더에서 받은 `<심볼>.csv`(timestamp, open, high, low, close, volume) |

Alpaca 키는 **절대 코드나 config에 쓰지 말고** 환경변수로만 넣으세요.

```bash
export ALPACA_API_KEY_ID=...        # Windows PowerShell: $env:ALPACA_API_KEY_ID="..."
export ALPACA_API_SECRET_KEY=...
```

이 프로젝트를 만든 클라우드 환경에서는 프록시가 Yahoo를 막아서(403) 실데이터 실행을 하지 못했습니다. 실데이터 결과는 본인 PC에서 처음 만들어집니다.

### 일봉 저회전 전략 (국내 증권사 계좌용)

분봉 일중 전략은 국내 수수료(편도 7~25bp)를 견디기 어렵습니다(`docs/quant_context.md` AF1, AI0). 그래서 일봉으로 6개 ETF(SPY, EFA, IEF, TLT, GLD, DBC)에 다자산 추세(TSMOM, MOP 2012)를 월 1회 리밸런싱하는 경로를 따로 두었습니다.

```bash
quantlab run --config configs/synthetic_daily_tsmom.json   # 추세를 심은 합성 일봉 -> PROMISING이어야 정상
quantlab run --config configs/synthetic_daily_null.json    # 드리프트만 있고 추세 없음 -> REJECT이어야 정상
quantlab run --config configs/yahoo_daily_tsmom.json       # 실데이터 (본인 PC, 2006-03~)
quantlab run --config configs/yahoo_daily_tsmom.json --account kr_base   # 수수료 0.25% 계좌로 G2 판정
```

리포트에는 기존 판정 외에 세 가지가 더 나옵니다.

- **계좌 실행 가능성(G2):** `us`(주당 $0.0035), `kr_event`(0.07%), `kr_base`(0.25%) 비용별 Sharpe, 손익분기 ≥ 2 × 편도 비용(수수료 + 슬리피지) 여부, 숏·레버리지 의존 여부. 통과 못 하면 `PROMISING (US account only)`로 표시됩니다.
- **패시브 쌍둥이 대비 알파:** 같은 자산·같은 크기로 항상 롱인 포트폴리오에 회귀한 알파 t(Newey-West)가 2를 넘어야 합니다. 롱만 하는 전략은 신호가 잡음이어도 위험 프리미엄만으로 Sharpe가 좋게 나오기 때문입니다.
- **국면별 성과와 상위 5·10일 제거 Sharpe:** 몇몇 위기일에 수익이 몰려 있는지 확인합니다.

월 1회 결정이라 20년이 지나도 결정은 240번 정도입니다. 일수가 아니라 결정 수가 표본 크기라는 점을 기억하세요.

## Claude 코멘트 (선택)

```bash
export ANTHROPIC_API_KEY=...
quantlab run --config configs/synthetic_demo.json --llm
```

- 모델 `claude-opus-5-5`를 씁니다. 서버 측 폴백(`server-side-fallback-2026-07-01`)이 켜져 있어서 주 모델이 거절하면 서버가 다른 모델로 다시 시도합니다.
- 시스템 프롬프트로 **매수·매도 추천을 금지**하고, 과최적화·비용·데이터 한계만 비평하게 했습니다.
- 응답이 거절(`stop_reason == "refusal"`)이면 리포트에 그 사실만 적고 넘어갑니다.

## 폴더 구조

```
src/quantlab/
  config.py            시간대(뉴욕), 정규장 09:30~16:00, 연 252일
  data/                데이터 소스(합성/로컬/yahoo/alpaca), 장 달력, 캐시
  features/            VWAP·노이즈 영역·RVOL·ATR, 변동성(EWMA·GARCH·HAR), OU·공적분·칼만, HMM
  strategies/          전략 6종(일중 5종 + 일봉 tsmom). 모두 weights(bars, params) → 목표 비중 표를 반환
  backtest/            engine(타이밍 규칙), costs(계좌 프리셋), metrics(Sharpe·PSR·DSR·알파), validation(워크포워드·PBO·무작위검정), regimes(국면표)
  agent/               ResearchAgent(파이프라인·판정·시도 장부), report, llm
configs/               실행 설정 JSON
examples/              연습문제 모범답안, 새 전략 템플릿
tests/                 미래 정보 누수·엔진·지표·검증·전략·모델 테스트
docs/
  instagram_digest.md  인스타그램 24개 게시물 요약과 비판적 선별
  quant_context.md     1단계: 논문 컨텍스트
  learn/               3단계: 학습 문서 (00부터 순서대로)
```

## 꼭 알아야 할 한계

- **합성 데이터의 PROMISING은 실제 시장에 대해 아무 말도 하지 않습니다.** 엔진이 심어 둔 효과를 찾아내는지 확인하는 용도입니다.
- 백테스트는 **봉 종가에 체결**된다고 가정합니다. 실제로는 다음 호가에 체결되므로 슬리피지를 기본 편도 1bp로 보수적으로 잡았습니다(SPY 실제 비용의 약 6배).
- `trials.jsonl`이 지금까지 시도한 전략·파라미터 수를 누적합니다. 이 파일을 지우고 다시 돌리면 DSR이 부풀려집니다. **지우지 마세요.**
- ORB 전략은 원 논문처럼 "그날 뉴스가 있는 종목 상위 20개"를 고르지 않고 SPY 같은 지정 종목에 적용합니다. 종목 선정 단계가 빠진 근사입니다.

## 학습 순서

[docs/learn/00_roadmap.md](docs/learn/00_roadmap.md)에서 시작하세요.
