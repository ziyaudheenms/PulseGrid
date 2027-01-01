from bullmq import Job
import structlog

from core.logging import setup_logging

setup_logging()
logger = structlog.get_logger()


async def route_scope_task(job: Job, token: str) -> dict:
    from tasks.scope_tasks import implement_scope_upsert

    if job.name == "upsert_scopes":
        return await implement_scope_upsert(job)

    logger.error(
        "Unknown scope queue task",
        job_id=job.id,
        job_name=job.name,
    )
    return {
        "processed": False,
        "reason": "unknown_queue_task",
    }
