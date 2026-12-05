from typing import Any

from pydantic import BaseModel, Field


class RedactionTypeSummary(BaseModel):
    entity_type: str
    count: int
    unique_placeholders: int
    avg_confidence: float


class RedactionReport(BaseModel):
    entity_types: list[RedactionTypeSummary]
    total_entities: int
    note: str = "Original sensitive values are never included in this report."


class ProcessResponse(BaseModel):
    filename: str
    language: str = Field(
        description="Language tag: en, sn, nd, or und"
    )
    text: str = Field(description="Cleaned redacted text with typed placeholders")
    content_type: str | None = None
    redaction_report: RedactionReport
    record: dict[str, Any] = Field(
        description="AI-ready structured record for download/RAG use"
    )


class SampleInfo(BaseModel):
    id: str
    filename: str
    description: str
