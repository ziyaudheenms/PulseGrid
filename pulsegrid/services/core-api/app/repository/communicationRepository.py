import structlog
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.final_collections import FinalCollection
from schema.final_collection import FinalCollectionData
from core.logging import setup_logging

setup_logging()
logger = structlog.get_logger()

class CommunicationRepository:
    def __init__(self) -> None:
        pass

    async def build_to_db(
        self,
        session: AsyncSession,
        python_batch_list: list[FinalCollectionData],
    ) -> bool:
        #we have to convert the python validated list back to the raw form
        collection_count = len(python_batch_list)
        logger.info(
            "Starting bulk insertion of final collections",
            collection_count=collection_count,
        )

        try:
            collections = []
            for col in python_batch_list:
                col_dict = {
                    "cluster_id": col.cluster_id,
                    "category": col.category,
                    "article_no": col.article_no,
                    "collection_title": col.collection_title,
                    "final_collection_score": col.final_collection_score,
                    "popularity_factor": col.popularity_factor,
                    "quality_factor": col.quality_factor,
                    "unified_summary": col.unified_summary,
                    "dissimilarities": col.dissimilarities,
                    "shared_facts": col.shared_facts,
                    "chatPrompt": col.chatPrompt,
                    "articles": col.articles,
                }
                collections.append(col_dict)

            #now we have to perform the insertion with bulk
            stmt = insert(FinalCollection).values(collections)
            stmt = stmt.on_conflict_do_nothing(
                index_elements=[FinalCollection.id] #we have to pass as list here because there can be multiple indexes being considered.
                ) #this command is used to through away if any duplicate entry comes in

            await session.execute(stmt) #we are trying to execute the function
            await session.commit() #commit is used to implement the db operation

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
                await session.rollback()  #if any error happens in btw we can rollback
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

