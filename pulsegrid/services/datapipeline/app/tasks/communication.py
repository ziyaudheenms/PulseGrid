import os

import structlog
from bullmq import Job
import redis.asyncio as redis_asyncio

from core.config import settings
from core.database import get_database
from core.logging import setup_logging
from rabbitmq.connection import RabbitMQConnection
from rabbitmq.producer import EventPublisher
from repository.sourceRepository import SourceRepository
from service.communicationService import CommunicationService

setup_logging()
logger = structlog.get_logger()


async def implement_collection_publish_handler(job: Job) -> dict:
    db = await get_database()
    broker = RabbitMQConnection(url=settings.rabbitmq_url)

    try:
        await broker.connect()
        publisher = EventPublisher(
            conn=broker,
            exchange_name=settings.collections_exchange,
        )
        repository = SourceRepository(db)
        communication_service = CommunicationService(repository)

        job_data = job.data if isinstance(job.data, dict) else {}
        routing_key = job_data.get("routing_key", "collection.ready.test")
        delay_seconds = float(job_data.get("delay_seconds", 2.0))

        logger.info(
            "collection_publish_task_started",
            job_id=str(job.id),
            routing_key=routing_key,
        )
        result = await communication_service.publish_collection_batches(
            publisher=publisher,
            routing_key=routing_key,
            delay_seconds=delay_seconds,
        )
        logger.info(
            "collection_publish_task_completed",
            job_id=str(job.id),
            run_id=result["run_id"],
            no_of_batch=result["no_of_batch"],
        )
        redis_client = redis_asyncio.from_url(
            url=os.getenv("DATAPIPELINE_REDIS_TCP_URL") or "",
            password=os.getenv("DATAPIPELINE_REDIS_REST_TOKEN") or "",
        )
        try:
            await redis_client.set(
                settings.deployment_status_cache_key,
                "deployed successfully",
            )
        finally:
            await redis_client.close()
        return result
    except Exception as exc:
        logger.exception(
            "collection_publish_task_failed",
            job_id=str(job.id),
            error_type=type(exc).__name__,
            error=str(exc),
        )
        raise
    finally:
        await broker.close()
