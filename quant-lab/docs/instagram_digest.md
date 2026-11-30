# 인스타그램 자료 24건 요약 (2026-11-29 확인)

내장 브라우저로 각 게시물을 열어 캡션 전체를 읽었고, 캐러셀은 한 장씩 넘겨 가며, 릴스(영상)는 여러 시점의 화면을 캡처해서 확인했다.
퀀트와 직접 관련된 것은 ★로 표시했다. "출처 신뢰도"는 원 논문이나 교재로 거슬러 올라갈 수 있는지를 기준으로 판단했다.

| # | 게시물 | 형식 | 핵심 내용 | 이 프로젝트에서 쓰는 곳 |
|---|---|---|---|---|
| 1 ★ | Det1c1UjVvM (mirkovicdev) | 캐러셀 7장 | 팩터·백테스트를 믿기 전에 읽을 논문 5편: Jensen·Kelly·Pedersen "Is There a Replication Crisis in Finance?", Chen·Welch "What Useful Alphas?"(2026.07), Arnott·Harvey·Markowitz "A Backtesting Protocol in the Era of ML", Lopez-Lira 외 "The Memorization Problem"(LLM 백테스트의 기억 누수), Pedersen·Babu·Levine "Enhanced Portfolio Optimization" | `quant_context.md` A장 전체 |
| 2 ★ | DfztwFuxh4f (quantfinance.ai) | 이미지 1장 | 페어트레이딩 4단계: Engle-Granger 공적분, OU 반감기, Kalman 동적 헤지비율, Z-score 진입/청산. "Kalman Sharpe 0.46 vs OLS 0.23"은 **시뮬레이션 1개 경로, 비용 0**이라 근거로는 약함 | `features/stats.py`, `strategies/pairs_kalman.py` |
| 3 ★ | DfrpJ9UmrVu (aryanbuildsai) | 캐러셀 5장 | 변동성 모델 4종: GARCH(1,1), Heston, EWMA(λ=0.94), 단순 역사적 변동성. 각자 다른 부분을 틀린다는 점 | `features/volatility.py` |
| 4 ★ | DfMvmQAE2L- (aryanbuildsai) | 캐러셀 5장 | 프로젝트 4개: Fama-French 회귀(Newey-West 표준오차), HMM 레짐(**smoothed 확률은 미래 데이터라 쓰면 안 되고 filtered만 써야 함**), Longstaff-Schwartz, Heston 캘리브레이션 | `features/regimes.py` (filtered 전용) |
| 5 ★ | DgHymlQIJdX (YeahFinance) | 릴스 65초 | 퀀트 로드맵: ① 백테스트 엔진(데이터→신호→슬리피지·수수료 반영 체결) ② 옵션 가격(BS+몬테카를로) ③ 견고한 전략(**랜덤 전략 26개와 비교해 과최적화가 아님을 증명**) ④ 리스크 모델 | `backtest/engine.py`, `backtest/validation.py`의 랜덤 벤치마크 |
| 6 ★ | De4uChvoxE- (nishantaqc) | 릴스 66초 | 포트폴리오 프로젝트 3개: 내재변동성 표면, 레짐 클러스터링, **이벤트 기반 백테스터**(이벤트를 하나씩 처리해 미래 누수를 원천 차단) | 엔진 설계 원칙 |
| 7 ★ | DgM0ED1BjcA (maxims.dailylife) | 릴스 10초 | 6가지 전략: 모멘텀, 평균회귀(2σ), 추세추종(MA 교차), 페어, 돌파, 마켓메이킹 | 전략 후보 목록 (MA 교차는 제외) |
| 8 ★ | DgM0RLGBFdc (maxims.dailylife) | 릴스 10초 | 퀀트 ML 6종: Lasso, 랜덤포레스트, 그래디언트 부스팅, K-means, HMM, Kalman | `features/` |
| 9 ★ | Df43LG6NktV (quantfinance.ai) | 이미지 | 확률과정 6종: BM, GBM, OU, CIR, Heston, Merton 점프. 실세계 측도와 위험중립 측도의 구분 | `data/synthetic.py`(GBM+OU), 학습 문서 |
| 10 ★ | DgGCXHaxw5q (QuantFinanceToGo) | 릴스 3분 | PCA: 50종목에서 1주성분 ≈ 시장(설명력 약 50%), 2주성분 ≈ 섹터 대비(11%), 나머지는 잡음 | Avellaneda-Lee 통계적 차익 설명 |
| 11 ★ | Df94TkwS-9q (maxims.dailylife) | 릴스 42초 | 무료 자료 5개: Moonlabs 입문, Quantra "Python for Trading", AQR "A Century of Evidence on Trend-Following", AQR 자료+yfinance, Kaggle "Optiver: Trading at the Close" | 참고문헌 |
| 12 ★ | DeuoALAt_HX (josholdmixon) | 릴스 102초 | 퀀트 도서: Isichenko "Quantitative Portfolio Management", Hand "Dark Data", Huff "How to Lie with Statistics" 등 | 학습 로드맵 |
| 13 ★ | DfUoqcejS2R (mirkovicdev) | 캐러셀 15장 | 수학 과목 티어: S=확률모형·통계·선형대수, A=미적분·최적화·전산통계, B=측도론·PDE·수치해석, C=복소해석·수치PDE, D=위상·추상대수. **"시계열에서는 일반 k-fold가 미래를 학습에 섞으므로 교차검증을 바꿔야 한다"** | `validation.py`의 purged k-fold |
| 14 ★ | Dezf2KRkYwy (chrispathway) | 캐러셀 7장 | 수학 학습 순서: 미적분 → 선형대수 → 확률·통계 → 확률미적분 → 가격결정 (Strang, Blitzstein, Shreve, Hull) | 학습 로드맵 |
| 15 ★ | DfgWcppFVb2 (Rui Fu) | 캐러셀 7장 | Claude 에이전트 3개(데이터 수집 → 가격·거래량 괴리 분석 → 매매 신호)로 시장 전체를 분석한다는 내용. 결과표에 검증 기간·비용·표본 수가 없어 **성과 주장은 검증 불가** | 에이전트 구조만 참고(신호 대신 리포트) |
| 16 ★ | DfPKH40kmPr (하니) | 캐러셀 7장 | Claude 금융 에이전트 3종(Market Researcher, Model Builder, Earnings Reviewer). 내 가설을 검증 가능한 문장 3개로 적고 실적 발표 원문으로 판정받기. "사라/팔아라" 권유 대신 분석만 하게 할 것 | 에이전트의 "가설 → 검증 → 판정" 구조 |
| 17 | DffKIrtjP1o (baniascodes) | 캐러셀 | ML 수학 책 5권: MML, Axler 선형대수, Strang 미적분, Blitzstein 확률, Boyd 볼록최적화 | 학습 로드맵 |
| 18 | DfQoUQ4COGp (nishantaqc) | 캡션 | 무료 AI 강의: CS50 AI, CS229, MIT 6.S191, CS231n, DeepMind×UCL | 참고 |
| 19 | Dfn474IGtXh (Drona Sharma) | 캡션 | UCLA·CMU·버클리 무료 ML 강의 5개 | 참고 |
| 20 | DgF_UHiDP38 (baniascodes) | 캡션 | LLM 논문 9편: Transformer, MoE, FlashAttention, Chinchilla, LoRA, RAG, InstructGPT, DPO, GRPO | 퀀트와 무관 |
| 21 | DgP88EZDGIx (Volkan Erdogan) | 캡션 | AI 엔지니어링 순서: Python → LLM 원리 → RAG·도구 → 에이전트 루프 → 평가(evals) | 에이전트 설계 원칙("evals로 증명") |
| 22 | DgFpXeyMR-O (Volkan Erdogan) | 캡션 | ML 프로젝트 5개, 그중 "주문장(order book)+트레이딩 봇" | 참고 |
| 23 | DebBqQzhcHC (nishantaqc) | 캡션 | Wharton·Columbia 금융 자격 과정 | 참고 |
| 24 | DfwiLiwxX2c (Christian) | 캡션 | 계정 소개(코딩·AI·인턴십) | 내용 없음 |

## 자료 전체에서 나온 공통 메시지
1. **백테스트는 의심부터 한다.** 5편 논문 묶음, "랜덤 전략과 비교", "filtered vs smoothed", "시계열 CV"가 모두 같은 이야기를 한다.
2. **비용을 넣지 않은 성과는 성과가 아니다.** 페어트레이딩 카드조차 "비용 0, 한 경로"라고 스스로 밝히고 있다.
3. **LLM 에이전트는 가설 검증과 리포트 작성에 쓰고, 매매 판단은 맡기지 않는다.** 하니의 "분석만 하게 하라"와 Memorization Problem 논문이 같은 방향이다.

## 비판적으로 걸러낸 부분
- "6가지 전략" 카드의 MA 교차는 규칙이 단순한 만큼 경쟁도 많아 수수료를 넘기 어렵다. 분봉에서는 더 그렇다. 그래서 이 프로젝트에서는 구현하지 않았다.
- "Claude로 시장 전체를 분석해 매매 신호를 낸다"는 게시물은 표본 기간·비용·실패 사례가 없다. 그리고 LLM은 학습 데이터에 포함된 과거 가격을 "기억"할 수 있어서, 과거 구간 백테스트가 실제보다 좋아 보이기 쉽다(Lopez-Lira 외 2025).
- 마켓메이킹은 호가창(L2) 데이터와 낮은 지연시간이 필요하다. 무료 분봉 데이터로는 검증할 수 없으므로 제외했다.
