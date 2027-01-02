"""
    Once the DB writes completes, we will be running this module in order to 
    warm up the feed cache and implementing such a way where we will be using the DB in minimal but in a 
    optmistic way which that is possible.
"""
import redis.asyncio as redis_asyncio
import structlog

from core.database import AsyncSessionLocal
from core.logging import setup_logging
from repository.scopesRepository import ScopeRepository
from schema.final_collection import ResponseFinalCollection

setup_logging()
logger = structlog.get_logger()


async def FeedWarmUp(
        run_id: str,
        redis_client: redis_asyncio.Redis,
):
    logger.info(
        "Starting pulse feed warmup",
        run_id=run_id,
    )

    repository = ScopeRepository()
    scope_names: list[str] = []

    async with AsyncSessionLocal() as session:
        try:
            scope_names = await repository.get_all_scope_names(session=session)

            for scope_name in scope_names:
                cache_key = f"pulseFeed_{scope_name}_top20"
                collections = await repository.get_collections_based_on_scope(
                    session=session,
                    scope_name=scope_name,
                    limit=20,
                )

                pipeline = redis_client.pipeline(transaction=True)
                pipeline.delete(cache_key)
                if collections:
                    serialized_collections = [
                        ResponseFinalCollection.model_validate(collection).model_dump_json()
                        for collection in collections
                    ]
                    pipeline.rpush(cache_key, *serialized_collections)
                await pipeline.execute()

                logger.info(
                    "Warmed pulse feed scope cache",
                    run_id=run_id,
                    scope_name=scope_name,
                    cache_key=cache_key,
                    collection_count=len(collections) if collections else 0,
                )
        except Exception:
            logger.exception(
                "Failed to warm pulse feed cache",
                run_id=run_id,
            )
            raise

    logger.info(
        "Completed pulse feed warmup",
        run_id=run_id,
        scope_count=len(scope_names),
    )

