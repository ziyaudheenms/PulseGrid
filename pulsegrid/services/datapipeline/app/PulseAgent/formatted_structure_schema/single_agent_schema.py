"""Structured response schema for the single-agent summarizer."""

from pydantic import BaseModel, ConfigDict, Field


class DissimilaritySchema(BaseModel):
    """A material difference or factual contradiction between sources."""

    model_config = ConfigDict(extra="forbid")

    difference_topic: str = Field(description="Short label for the comparison topic.")
    how_sources_report_it: str = Field(
        description="State what each source reports; preserve attribution and scope."
    )


class SingleAgentresponseSchema(BaseModel):
    """Source comparison results followed by the final unified summary."""

    model_config = ConfigDict(extra="forbid")

    shared_facts: list[str] = Field(
        description="First-phase analysis: one complete sentence per fact supported by 2+ sources; name sources; [] if none."
    )
    dissimilarities: list[DissimilaritySchema] = Field(
        description="First-phase analysis: material differences or contradictions; silence is not denial; [] if none."
    )
    unified_summary: str = Field(
        description="Final phase, written after both comparison fields: synthesize the key event in 2–4 source-grounded sentences; retain attribution."
    )
