# tools/paper_tools.py

# tools/paper_tools.py

from schemas.research import PaperSummary


def get_paper_section_tool(papers_store: dict[str, dict]):
    """
    Returns a plain function that PydanticAI will wrap as a tool.
    papers_store: { paper_id: { "abstract": ..., "methods": ..., etc } }
    """

    def get_paper_section(paper_id: str, section: str) -> str:
        """
        Retrieve a specific section (abstract, introduction, methods,
        results, conclusion) from a paper by its ID.
        """
        paper = papers_store.get(paper_id)
        if not paper:
            return f"Paper '{paper_id}' not found."
        return paper.get(section, f"Section '{section}' not available for this paper.")

    return get_paper_section


def compare_findings_tool(summaries: list[PaperSummary]):
    """
    Returns a plain function that PydanticAI will wrap as a tool.
    """

    def compare_findings(paper_a_id: str, paper_b_id: str) -> str:
        """
        Compare key findings between two papers by their IDs and return
        a plain-text comparison to help detect contradictions.
        """
        summary_a = next((s for s in summaries if s.paper_id == paper_a_id), None)
        summary_b = next((s for s in summaries if s.paper_id == paper_b_id), None)

        if not summary_a or not summary_b:
            return "One or both papers not found."

        return (
            f"Paper A ({summary_a.title}):\n"
            + "\n".join(f"- {f}" for f in summary_a.key_findings)
            + f"\n\nPaper B ({summary_b.title}):\n"
            + "\n".join(f"- {f}" for f in summary_b.key_findings)
        )

    return compare_findings