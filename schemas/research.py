# schemas/research.py

from pydantic import BaseModel, Field, model_validator
from typing import Optional


class PaperSummary(BaseModel):
    paper_id: str = ""
    title: str = ""
    authors: list[str] = []
    main_claim: str = ""
    methodology: str = ""
    key_findings: list[str] = []
    limitations: list[str] = []
    sample_size: Optional[str] = None


class Contradiction(BaseModel):
    topic: str = ""
    paper_a_id: str = ""
    paper_b_id: str = ""
    position_a: str = ""
    position_b: str = ""
    severity: str = "LOW"


class KnowledgeGap(BaseModel):
    model_config = {"populate_by_name": True}

    topic: str = ""
    # accept both 'explanation' and 'description' from the LLM
    explanation: Optional[str] = Field(default=None)
    description: Optional[str] = Field(default=None)
    suggested_future_research: str = Field(default="")

    @model_validator(mode="after")
    def merge_description(self):
        # if LLM returned 'description' instead of 'explanation', copy it over
        if not self.explanation and self.description:
            self.explanation = self.description
        if not self.explanation:
            self.explanation = ""
        return self


class SynthesisReport(BaseModel):
    research_question: Optional[str] = None
    paper_summaries: list[PaperSummary] = []
    agreements: list[str] = []
    contradictions: list[Contradiction] = []
    knowledge_gaps: list[KnowledgeGap] = []
    overall_conclusion: str = ""