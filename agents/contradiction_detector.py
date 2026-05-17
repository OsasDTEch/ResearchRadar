# agents/contradiction_detector.py

from pydantic_ai import Agent
from services.ollama import get_model
from schemas.research import Contradiction, KnowledgeGap
from pydantic import BaseModel


class ContradictionResult(BaseModel):
    contradictions: list[Contradiction] = []
    knowledge_gaps: list[KnowledgeGap] = []
    agreements: list[str] = []


contradiction_agent = Agent(
    model=get_model(),
    output_type=ContradictionResult,
    retries=3,
    system_prompt="""
    You are a research synthesis expert. Analyze the paper summaries provided
    and return ONLY a raw JSON object. No XML. No markdown. No code blocks.
    No <function_calls>. No <invoke>. Just plain JSON like this:

    {
      "contradictions": [
        {
          "topic": "Topic name",
          "paper_a_id": "id1",
          "paper_b_id": "id2",
          "position_a": "What paper A claims",
          "position_b": "What paper B claims",
          "severity": "HIGH"
        }
      ],
      "agreements": [
        "Both papers agree that..."
      ],
      "knowledge_gaps": [
        {
          "topic": "Gap topic",
          "explanation": "Why this is a gap",
          "suggested_future_research": "What future work could address this"
        }
      ]
    }

    severity must be HIGH, MEDIUM, or LOW.
    If there are no contradictions, return an empty list.
    Keep all fields short and precise.
    """,
)


async def detect_contradictions(summaries) -> ContradictionResult:
    summaries_text = "\n\n".join(
        f"Paper ID: {s.paper_id}\n"
        f"Title: {s.title}\n"
        f"Main Claim: {s.main_claim}\n"
        f"Key Findings:\n" + "\n".join(f"  - {f}" for f in s.key_findings)
        for s in summaries
    )

    result = await contradiction_agent.run(
        f"Analyze these {len(summaries)} papers and return ONLY a JSON object:\n\n{summaries_text}"
    )
    return result.output