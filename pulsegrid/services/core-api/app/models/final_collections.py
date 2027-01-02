from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, Float, Integer, String, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class FinalCollection(Base):
    __tablename__ = "final_collections"


    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    cluster_id: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    article_no: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    collection_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    final_collection_score: Mapped[float] = mapped_column(Float, nullable=False)
    popularity_factor: Mapped[float] = mapped_column(Float, nullable=False)
    quality_factor: Mapped[float] = mapped_column(Float, nullable=False)
    unified_summary: Mapped[str] = mapped_column(Text, nullable=False)
    dissimilarities: Mapped[list[dict[str, str]] | None] = mapped_column(
        JSONB, default=list, nullable=True
    )
    shared_facts: Mapped[list[str] | None] = mapped_column(
        JSONB, default=list, nullable=True
    )
    chat_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    articles: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, default=list, nullable=False
    )


    #since we need to get a list of collections based on the given scope and we need the top N rows based on the popularity score, we here binding them togethet such that we can get the top N rows based on the popularity score for a given scope in an optimized way. what happens is that the index scope given will conatin the collections arranged in the descending ordeer of popularity, so that we can take them directlty.
    __table_args__ = (
        Index(
            "ix_final_collections_category_popularity_desc",
            "category",
            popularity_factor.desc(),
        ),
    ) 