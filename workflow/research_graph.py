# workflow/research_graph.py

import asyncio
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.types import Send
from schemas.research import PaperSummary, SynthesisReport
from agents.paper_summarizer import summarize_paper
from agents.contradiction_detector import detect_contradictions
import operator


# ── State definitions ──────────────────────────────────────────────────────────

class OverallState(TypedDict):
    papers: list[dict]                              # raw processed PDFs
    research_question: str | None
    summaries: Annotated[list[PaperSummary], operator.add]  # fan-in collects here
    synthesis: SynthesisReport | None
    email_to: str | None


class PaperState(TypedDict):
    paper: dict
    summary: PaperSummary | None


# ── Nodes ─────────────────────────────────────────────────────────────────────

async def summarize_single_paper(state: PaperState) -> dict:
    """Fan-out worker: summarizes one paper and returns it."""
    summary = await summarize_paper(state["paper"])
    return {"summaries": [summary]}


def fan_out_papers(state: OverallState) -> list[Send]:
    """Fans out to a summarize node for each uploaded paper in parallel."""
    return [
        Send("summarize_paper", {"paper": paper})
        for paper in state["papers"]
    ]


async def synthesize(state: OverallState) -> dict:
    """After all summaries are collected, run contradiction + gap detection."""
    summaries = state["summaries"]
    result = await detect_contradictions(summaries)

    report = SynthesisReport(
        research_question=state.get("research_question"),
        paper_summaries=summaries,
        agreements=result.agreements,
        contradictions=result.contradictions,
        knowledge_gaps=result.knowledge_gaps,
        overall_conclusion=(
            f"Analyzed {len(summaries)} papers. "
            f"Found {len(result.contradictions)} contradiction(s) and "
            f"{len(result.knowledge_gaps)} knowledge gap(s)."
        ),
    )
    return {"synthesis": report}


async def send_email_node(state: OverallState) -> dict:
    """Optionally emails the synthesis report. Never crashes the pipeline."""
    if not state.get("email_to"):
        return {}
    try:
        from services.email import send_report_email
        report = state["synthesis"]
        contradictions_html = "".join(
            f"<p><b>{c.topic}</b>: {c.paper_a_id} vs {c.paper_b_id}</p>"
            for c in report.contradictions
        )
        gaps_html = "".join(
            f"<p>{g.topic}: {g.explanation}</p>"
            for g in report.knowledge_gaps
        )
        body = (
            "<h2>ResearchRadar Synthesis Report</h2>"
            f"<p><b>Research Question:</b> {report.research_question or 'N/A'}</p>"
            f"<h3>Contradictions Found: {len(report.contradictions)}</h3>"
            + contradictions_html +
            f"<h3>Knowledge Gaps: {len(report.knowledge_gaps)}</h3>"
            + gaps_html +
            f"<h3>Overall Conclusion</h3><p>{report.overall_conclusion}</p>"
        )
        send_report_email(state["email_to"], "ResearchRadar: Your Synthesis Report", body)
    except Exception as e:
        import logging
        logging.getLogger("researchradar.email").error(f"Email node failed — {e}")
    return {}


# ── Build Graph ────────────────────────────────────────────────────────────────

def build_research_graph():
    graph = StateGraph(OverallState)

    graph.add_node("summarize_paper", summarize_single_paper)
    graph.add_node("synthesize", synthesize)
    graph.add_node("send_email", send_email_node)

    # Fan-out: each paper goes to summarize_paper in parallel via Send()
    graph.add_conditional_edges("__start__", fan_out_papers, ["summarize_paper"])

    # Fan-in: once all summaries collected, move to synthesis
    graph.add_edge("summarize_paper", "synthesize")
    graph.add_edge("synthesize", "send_email")
    graph.add_edge("send_email", END)

    return graph.compile()


research_graph = build_research_graph()