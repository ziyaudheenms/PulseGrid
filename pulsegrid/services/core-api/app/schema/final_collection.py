from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


class ArticleMetadata(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    category: str
    title: str
    url: str
    genunity_score: float | None = None
    mattr: float | None = None
    ranking_depth_score: float | None = None
    unique_concepts: int = 0
    total_concepts: int = 0
    quantity_count: int = 0
    entity_count: int = 0
    model_config = ConfigDict(populate_by_name=True)


class Dissimilarity(BaseModel):
    difference_topic: str
    how_sources_report_it: str


class FinalCollectionData(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    cluster_id: int
    category: str
    article_no: int
    collection_title: str | None
    final_collection_score: float
    popularity_factor: float
    quality_factor: float
    unified_summary: str
    dissimilarities: list[Dissimilarity] = Field(default_factory=list)
    shared_facts: list[str] = Field(default_factory=list)
    chatPrompt: str
    articles: list[ArticleMetadata] | None = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True)


class FinalCollectionListItem(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    cluster_id: int
    collection_title: str | None = None
    category: str
    article_no: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    final_collection_score: float
    popularity_factor: float
    quality_factor: float
    unified_summary: str

    model_config = ConfigDict(populate_by_name=True)


class ResponseFinalCollection(BaseModel):
    id: int
    cluster_id: int
    category: str
    article_no: int
    created_at: datetime
    updated_at: datetime
    collection_title: str | None = None
    final_collection_score: float
    popularity_factor: float
    quality_factor: float
    unified_summary: str
    dissimilarities: list[Dissimilarity] = Field(default_factory=list)
    shared_facts: list[str] = Field(default_factory=list)
    chat_prompt: str
    articles: list[ArticleMetadata] = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)
