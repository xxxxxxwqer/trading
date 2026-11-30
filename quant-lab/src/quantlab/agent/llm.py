"""Optional Korean commentary on a finished report, written by Claude.

Guardrails (see docs/quant_context.md A7, the Memorization Problem):
- The model only READS the numbers we computed. It does not forecast prices or choose trades.
- The prompt forbids buy/sell recommendations.
Requires `pip install anthropic` and credentials (ANTHROPIC_API_KEY or `ant auth login`).
"""
from __future__ import annotations

import json
from pathlib import Path

MODEL = "claude-opus-5-5"

SYSTEM = """You are a skeptical quantitative research reviewer writing in Korean for a learner who is not a
finance major but codes in Python. You receive a JSON backtest report produced by code.
Rules:
- Use only the numbers in the JSON. Never invent results, never predict prices.
- Never recommend buying, selling or trading anything. Analysis only.
- For each strategy: explain the verdict in plain Korean with one concrete numeric example
  (e.g. what the break-even cost in bp means for a $600 stock), name the single biggest risk
  (overfitting, look-ahead, costs, short sample), and propose one next experiment.
- Finish with a short checklist of what the learner should verify by hand."""


def narrate(report_json: str | Path, effort: str = "medium") -> str:
    import anthropic

    data = json.loads(Path(report_json).read_text())
    client = anthropic.Anthropic()
    # Server-side fallback: if the request is declined, the API retries it on a fallback model.
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": effort},
        system=SYSTEM,
        messages=[{"role": "user", "content": "백테스트 리포트 JSON입니다. 해설을 써 주세요.\n\n"
                   + json.dumps(data, ensure_ascii=False)[:400_000]}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("the model declined to write commentary")
    return "\n".join(b.text for b in response.content if b.type == "text")
