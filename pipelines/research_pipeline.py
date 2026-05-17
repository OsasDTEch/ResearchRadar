# pipelines/research_pipeline.py

import uuid
import logging
from helpers.pdf_extractor import process_pdf
from workflow.research_graph import research_graph
from schemas.research import SynthesisReport

logger = logging.getLogger("researchradar.pipeline")


async def run_research_pipeline(
    file_paths: list[str],
    research_question: str | None = None,
    email_to: str | None = None,
    session_id: str | None = None,
) -> SynthesisReport:
    sid = session_id or str(uuid.uuid4())[:8]

    logger.info(f"[{sid}] ── Pipeline starting ──────────────────────────")
    logger.info(f"[{sid}] Research question: {research_question or 'None provided'}")
    logger.info(f"[{sid}] Papers to process: {len(file_paths)}")

    papers = []
    for i, path in enumerate(file_paths, 1):
        paper_id = str(uuid.uuid4())[:8]
        logger.info(f"[{sid}] [{i}/{len(file_paths)}] Extracting PDF → {path}")
        paper_data = process_pdf(path, paper_id)
        sections_found = list(paper_data["sections"].keys())
        logger.info(f"[{sid}] [{i}/{len(file_paths)}] Sections detected: {sections_found}")
        logger.info(f"[{sid}] [{i}/{len(file_paths)}] Chunks created: {len(paper_data['chunks'])}")
        papers.append(paper_data)

    logger.info(f"[{sid}] All PDFs extracted — handing off to LangGraph workflow")

    initial_state = {
        "papers": papers,
        "research_question": research_question,
        "summaries": [],
        "synthesis": None,
        "email_to": email_to,
    }

    logger.info(f"[{sid}] LangGraph: fanning out {len(papers)} parallel summarizer(s)...")
    final_state = await research_graph.ainvoke(initial_state)

    report = final_state["synthesis"]
    logger.info(f"[{sid}] ── Pipeline complete ──────────────────────────")
    logger.info(f"[{sid}] Papers summarized : {len(report.paper_summaries)}")
    logger.info(f"[{sid}] Agreements found  : {len(report.agreements)}")
    logger.info(f"[{sid}] Contradictions    : {len(report.contradictions)}")
    logger.info(f"[{sid}] Knowledge gaps    : {len(report.knowledge_gaps)}")
    logger.info(f"[{sid}] Conclusion        : {report.overall_conclusion}")

    return report