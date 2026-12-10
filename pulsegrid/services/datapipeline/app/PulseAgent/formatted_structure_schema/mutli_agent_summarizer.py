"""Structured output schemas for the multi-agent summarizer."""

from pydantic import BaseModel, Field, RootModel


class SimilaritiesResponseSchema(BaseModel):
    similarities: list[str] = Field(
        description="One complete sentence per fact supported by 2+ sources; [] if none."
    )


class DissimilaritySchema(BaseModel):
    difference_topic: str = Field(description="Short label for the comparison topic.")
    how_sources_report_it: str = Field(
        description="State what each source reports; preserve attribution and scope."
    )


class DissimilaritiesResponseSchema(BaseModel):
    dissimilarities: list[DissimilaritySchema] = Field(
        description="Material differences or contradictions; silence is not denial; [] if none."
    )


class ArticleDetailsSchema(BaseModel):
    primary_angle: str = Field(description="The article's main sector, subject, or angle.")
    heading_framing: str = Field(description="How the headline frames the article's subject.")
    target_audience: str = Field(description="The audience the article appears intended to serve.")
    unique_contributions: list[str] = Field(
        description="Important details this article uniquely contributes; [] if none."
    )
    notable_omissions: list[str] = Field(
        description="Important collection details absent from this article; [] if none."
    )
    tone: str = Field(description="The article's reporting tone, described neutrally.")
    best_for: str = Field(description="What this article is most useful for understanding.")


class ArticleDetailsItemSchema(BaseModel):
    title: str = Field(description="The article title exactly as supplied.")
    details: ArticleDetailsSchema


class ArticleDetailsResponseSchema(BaseModel):
    articles: list[ArticleDetailsItemSchema] = Field(
        description="One specification object for each supplied article, in input order."
    )


class UltimateSummarySchema(RootModel[str]):
    root: str = Field(
        description="Final phase after similarity and dissimilarity analysis: concise source-grounded summary in plain text; verify findings against articles and preserve attribution and scope."
    )