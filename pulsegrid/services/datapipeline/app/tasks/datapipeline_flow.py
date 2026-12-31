import asyncio
import os
from bullmq import FlowProducer
import structlog

logger = structlog.get_logger()


async def _close_producer(flow_producer: FlowProducer) -> None:
    close_fn = getattr(flow_producer, "close", None)
    if callable(close_fn):
        res = close_fn()
        if asyncio.iscoroutine(res):
            await res


def _extract_root_job_id(flow: object) -> str | None:
    if isinstance(flow, dict):
        job_obj = flow.get("job")
        if isinstance(job_obj, dict):
            job_id = job_obj.get("id")
        else:
            job_id = getattr(job_obj, "id", None) or flow.get("id")
    else:
        job_id = getattr(flow, "id", None) or getattr(getattr(flow, "job", None), "id", None)

    return str(job_id) if job_id is not None else None


async def enqueue_datapipeline_flow() -> str | None:
    host = os.getenv("UPSTASH_REDIS_HOST")
    port = int(os.getenv("UPSTASH_REDIS_PORT", "6379"))
    password = os.getenv("UPSTASH_REDIS_PASSWORD")

    logger.info("flow.init.start", host=host, port=port, has_password=bool(password))

    flow_producer = FlowProducer(
        redisOpts={
            "host": host,
            "port": port,
            "password": password,
            "ssl": True,
        }
    )

    tree = {
        "name": "publish_collection_batches",
        "queueName": "data_pipeline",
        "data": {
            "stageLabel": "publishing collection batches",
            "routing_key": "collection.ready.test",
            "delay_seconds": 2.0,
        },
        "children": [
            {
                "name": "implement_summarization",
                "queueName": "data_pipeline",
                "data": {"stageLabel": "summarizing collections"},
                "children": [
                    {
                        "name": "implement_ranking",
                        "queueName": "data_pipeline",
                        "data": {"stageLabel": "ranking collections"},
                        "children": [
                            {
                                "name": "implement_depth_analysis",
                                "queueName": "data_pipeline",
                                "data": {"stageLabel": "depth analysis"},
                                "children": [
                                    {
                                        "name": "implement_clickbait",
                                        "queueName": "data_pipeline",
                                        "data": {"stageLabel": "clickbait genunity analysis"},
                                        "children": [
                                            {
                                                "name": "implement_classification",
                                                "queueName": "data_pipeline",
                                                "data": {"stageLabel": "classification"},
                                                "children": [
                                                    {
                                                        "name": "implement_embedding",
                                                        "queueName": "data_pipeline",
                                                        "data": {"stageLabel": "embedding articles"},
                                                        "children": [
                                                            {
                                                                "name": "implement_scrapper",
                                                                "queueName": "data_pipeline",
                                                                "data": {"stageLabel": "scraping articles"},
                                                                "children": [
                                                                    {
                                                                        "name": "implement_crawler",
                                                                        "queueName": "data_pipeline",
                                                                        "data": {"stageLabel": "crawling sources"},
                                                                    },
                                                                ],
                                                            },
                                                        ],
                                                    },
                                                ],
                                            },
                                        ],
                                    },
                                ],
                            },
                        ],
                    },
                ],
            },
        ],
    }

    try:
        logger.info("flow.add.start", queue="data_pipeline")
        flow = await asyncio.wait_for(flow_producer.add(tree), timeout=5.0)
        logger.info("flow.add.success")
    except asyncio.TimeoutError:
        logger.error("flow.add.timeout", timeout_seconds=5.0)
        raise RuntimeError("Timed out after 5s while adding flow to Redis") from None
    except Exception as exc:
        logger.exception("flow.add.error", error_type=type(exc).__name__, error=str(exc))
        raise
    finally:
        logger.info("flow.close.start")
        await _close_producer(flow_producer)
        logger.info("flow.close.done")

    root_job_id = _extract_root_job_id(flow)
    logger.info("flow.root_job_id.extracted", root_job_id=root_job_id)
    return root_job_id