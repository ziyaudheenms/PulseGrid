import os
import structlog
from bullmq import Job
import redis.asyncio as redis_asyncio

from core.database import get_database
from core.logging import setup_logging
from pulseClean.embedEngine import PulseCleanEmbedd
from pulseClean.pulseClassify import PulseClassify
from pulseRanking.clickBait import PulseBaitAnalysis
from pulseRanking.depthAnalysis import PulseGridDepthScorer
from pulseRanking.pulseRank import PulseRank
from schema.source_schema import SourceScope

setup_logging()
logger = structlog.get_logger()


async def implement_embedding_handler(job: Job):
    logger.info(f"Got a task, looking for the function suitable to execute this. Job name: {job.name}")
    db = await get_database()

    # Initializing our embedd bot for initializing the embedding
    pulseclean = PulseCleanEmbedd(
        db=db,
        concurrency_limit=5,
        max_retries=3,
        transformer_model="sentence-transformers/all-mpnet-base-v2",
    )

    # All batching, async execution, and concurrency limits are handled inside PulseCleanEmbedd
    logger.info("Starting the embedding process for the articles in the database")
    await pulseclean.fetch_article_batch(batch_size=50)


async def implement_classification_handler(job: Job):
    db = await get_database()

    pulseclean = PulseClassify(
        db=db,
        threshold=0.6,
    )

    # Iterate over enum members, then use their database value rather than the enum name.
    for category in SourceScope:
        category_name = category.value
        embeddings, article_ids = await pulseclean.get_article_embeddings(category=category_name)

        if not embeddings or not article_ids:
            logger.info("No articles available for classification", category=category_name)
            continue

        clusters_map: dict[str, list[str]] = await pulseclean.classify_articles(
            embeddings=embeddings,
            article_ids=article_ids,
        )
        if not clusters_map:
            continue

        await pulseclean.add_to_db(clusters_map=clusters_map, category=category_name)


async def implement_clickbait_handler(job: Job):
    logger.info("Starting clickbait analysis", job_name=job.name)
    db = await get_database()

    analyzer = PulseBaitAnalysis(
        db=db,
        concurrency_limit=3,
        max_retries=3,
        transformer_model="sentence-transformers/all-mpnet-base-v2",
    )
    await analyzer.initiate_analysis()


async def implement_depth_analysis(job: Job):
    logger.info("Starting mattr analysis scoring", job_name=job.name)
    db = await get_database()

    depth_analyzer = PulseGridDepthScorer(
        db=db,
    )
    await depth_analyzer.run_pipeline()


async def implement_ranking_handler(job: Job):
    logger.info("Starting collection ranking", job_name=job.name)
    db = await get_database()

    ranker = PulseRank(
        db=db,
        concurrency_limit=5,
        max_retries=3,
    )

    await ranker.rank_collections()


async def implement_summarization_handler(job: Job):
    redis_client = redis_asyncio.from_url(
            url=os.getenv("DATAPIPELINE_REDIS_TCP_URL") or "",
            password=os.getenv("DATAPIPELINE_REDIS_REST_TOKEN") or "",
    )
    logger.info("Starting collection summarization", job_name=job.name)
    db = await get_database()

    from PulseAgent.summarize import PulseSummarizer

    summarizer = PulseSummarizer(
        db=db,
        concurrency_limit=5,
        max_retries=3,
        redis=redis_client
    )
    return await summarizer.start_the_summarizer()