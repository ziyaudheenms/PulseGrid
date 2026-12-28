from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class FinalCollection(Base):
    __tablename__ = "final_collections"

    id: Mapped[str] = mapped_column(String(24), primary_key=True)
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
    best_article_id: Mapped[str | None] = mapped_column(String(24), nullable=True)
    final_collection_score: Mapped[float] = mapped_column(Float, nullable=False)
    popularity_factor: Mapped[float] = mapped_column(Float, nullable=False)
    quality_factor: Mapped[float] = mapped_column(Float, nullable=False)
    unified_summary: Mapped[str] = mapped_column(Text, nullable=False)
    article_ids: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    dissimilarities: Mapped[list[dict[str, str]]] = mapped_column(
        JSONB, default=list, nullable=False
    )
    shared_facts: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    chat_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    articles: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
