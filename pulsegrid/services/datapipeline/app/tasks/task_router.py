"""
This module is used to handle the routing of the tasks with the datapipeline task manager powered with bullmq


"""
from typing import Any
import os

import structlog
import redis.asyncio as redis_asyncio
from bullmq import Job

from tasks.cleaning import (
    implement_clickbait_handler,
    implement_embedding_handler,
    implement_classification_handler,
    implement_depth_analysis,
    implement_ranking_handler,
    implement_summarization_handler,
)
from core.logging import setup_logging
from core.config import settings
from tasks.data_fetch import implement_crawler_handler, implement_scrapper_handler
from tasks.communication import implement_collection_publish_handler


setup_logging()
logger = structlog.get_logger()

PIPELINE_STATUS_BY_JOB = {
    "implement_crawler": "crawling sources",
    "implement_scrapper": "scraping articles",
    "implement_embedding": "embedding articles",
    "implement_classification": "classification",
    "implement_clickbait": "clickbait genunity analysis",
    "implement_depth_analysis": "depth analysis",
    "implement_ranking": "ranking collections",
    "implement_summarization": "summarizing collections",
    "publish_collection_batches": "publishing collection batches",
}


async def update_deployment_status(status: str) -> None:
    redis_client = None
    try:
        redis_client = redis_asyncio.from_url(
            url=os.getenv("DATAPIPELINE_REDIS_TCP_URL") or "",
            password=os.getenv("DATAPIPELINE_REDIS_REST_TOKEN") or "",
        )
        await redis_client.set(settings.deployment_status_cache_key, status)
    except Exception:
        logger.exception("Failed to update deployment status", status=status)
    finally:
        if redis_client:
            await redis_client.close()


async def route_fetch_task(job:Job, token:str) -> Any:
    """
    Routes to the respected function that is the task which is to be performed by the Worker
    """
    logger.info(f"Got a task, looking for the function suitable to execute this. Job name: {job.name}")

    job_data = job.data if isinstance(job.data, dict) else {}
    status = PIPELINE_STATUS_BY_JOB.get(job.name) or job_data.get("stageLabel")
    if status:
        await update_deployment_status(status)

    if job.name == "implement_crawler":
        logger.info("MATCHED: implement_crawler", job_name=job.name)
        return await implement_crawler_handler(job)
    elif job.name == "implement_scrapper":
        logger.info("MATCHED: implement_scrapper", job_name=job.name)
        return await implement_scrapper_handler(job)
    elif job.name == "implement_embedding":
        logger.info("MATCHED: implement_embedding", job_name=job.name)
        return await implement_embedding_handler(job)
    elif job.name == "implement_classification":
            logger.info("MATCHED: implement_classification", job_name=job.name)
            return await implement_classification_handler(job)
    elif job.name == "implement_clickbait":
        logger.info("MATCHED: implement_clickbait", job_name=job.name)
        return await implement_clickbait_handler(job)
    elif job.name == "implement_depth_analysis":
            logger.info("MATCHED: implement_depth_analysis", job_name=job.name)
            return await implement_depth_analysis(job)
    elif job.name == "implement_ranking":
        logger.info("MATCHED: implement_ranking", job_name=job.name)
        return await implement_ranking_handler(job)
    elif job.name == "implement_summarization":
        logger.info("MATCHED: implement_summarization", job_name=job.name)
        return await implement_summarization_handler(job)
    elif job.name == "publish_collection_batches":
        logger.info("MATCHED: publish_collection_batches", job_name=job.name)
        return await implement_collection_publish_handler(job)