# agents/paper_summarizer.py

from pydantic_ai import Agent
from services.ollama import get_model
from schemas.research import PaperSummary


summarizer_agent = Agent(
    model=get_model(),
    output_type=PaperSummary,
    retries=3,
    system_prompt="""
    You are a research paper analyst. Given the text of a research paper,
    extract structured information and return it as a JSON object.

    CRITICAL: Return ONLY a raw JSON object. No XML. No markdown. No code blocks.
    No <function_calls>. No <invoke>. Just a plain JSON object like this:

    {
      "paper_id": "",
      "title": "Title of the paper",
      "authors": ["Author One", "Author Two"],
      "main_claim": "The single core argument of the paper",
      "methodology": "Brief description of the approach",
      "key_findings": ["Finding 1", "Finding 2", "Finding 3"],
      "limitations": ["Limitation 1"],
      "sample_size": null
    }

    Rules:
    - main_claim: one sentence, the core argument
    - key_findings: 3 to 6 bullet points
    - limitations: what the authors acknowledge as weaknesses
    - methodology: briefly describe the approach or experiment design
    - if a field is unknown, use an empty string or empty list
    """,
)


async def summarize_paper(paper_data: dict) -> PaperSummary:
    sections = paper_data.get("sections", {})

    context = (
        sections.get("abstract", "")
        + "\n\n"
        + sections.get("results", "")
        + "\n\n"
        + sections.get("conclusion", "")
    ) or paper_data.get("raw_text", "")[:6000]

    result = await summarizer_agent.run(
        f"Summarize this research paper and return ONLY a JSON object:\n\n{context}"
    )

    summary = result.output
    summary.paper_id = paper_data["paper_id"]
    return summary