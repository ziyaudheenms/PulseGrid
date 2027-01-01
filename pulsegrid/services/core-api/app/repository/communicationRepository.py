from datetime import datetime, timezone
import hashlib
import structlog
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from core.logging import setup_logging
from models.final_collections import FinalCollection
from schema.final_collection import FinalCollectionData

setup_logging()
logger = structlog.get_logger()


def _build_collection_id(col: FinalCollectionData) -> str:
    explicit_id = getattr(col, "id", None)
    if explicit_id:
        return str(explicit_id)[:24]

    article_ids = ",".join(
        str(getattr(art, "id", None) or (art.get("id") if isinstance(art, dict) else ""))
        for art in col.articles
    )
    seed = f"{col.cluster_id}:{col.category}:{col.article_no}:{article_ids}".encode("utf-8")
    return hashlib.sha256(seed).hexdigest()[:24]


class CommunicationRepository:
    def __init__(self) -> None:
        pass

    async def build_to_db(
        self,
        session: AsyncSession,
        python_batch_list: list[FinalCollectionData],
    ) -> bool:
        collection_count = len(python_batch_list)
        logger.info(
            "Starting bulk insertion of final collections",
            collection_count=collection_count,
        )

        try:
            now = datetime.now(timezone.utc)
            collections = []
            for col in python_batch_list:
                dumped = col.model_dump(mode="json")
                col_dict = {
                    "cluster_id": dumped["cluster_id"],
                    "category": dumped["category"],
                    "article_no": dumped["article_no"],
                    "created_at": now,
                    "updated_at": now,
                    "collection_title": dumped["collection_title"],
                    "final_collection_score": dumped["final_collection_score"],
                    "popularity_factor": dumped["popularity_factor"],
                    "quality_factor": dumped["quality_factor"],
                    "unified_summary": dumped["unified_summary"],
                    "dissimilarities": dumped.get("dissimilarities") or [],
                    "shared_facts": dumped.get("shared_facts") or [],
                    "chat_prompt": dumped["chatPrompt"],
                    "articles": dumped.get("articles") or [],
                }
                collections.append(col_dict)
            if not collections:
                return True

            stmt = insert(FinalCollection).values(collections)
            await session.execute(stmt)
            await session.commit()

            logger.info(
                "Successfully inserted final collections",
                collection_count=collection_count,
            )
            return True
        except Exception:
            logger.exception(
                "Failed to insert final collections",
                collection_count=collection_count,
            )
            try:
                await session.rollback()
                logger.warning(
                    "Rolled back final collection insertion",
                    collection_count=collection_count,
                )
            except Exception:
                logger.exception(
                    "Failed to roll back final collection insertion",
                    collection_count=collection_count,
                )
            return False