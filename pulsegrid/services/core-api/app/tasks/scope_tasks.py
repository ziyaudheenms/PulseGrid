from bullmq import Job
import structlog

from core.database import AsyncSessionLocal
from core.logging import setup_logging
from repository.scopesRepository import ScopeRepository
from schema.scope import ScopeCreate

setup_logging()
logger = structlog.get_logger()


async def implement_scope_upsert(job: Job) -> dict:
    payload = ScopeCreate.model_validate(job.data)
    scopes = payload.scopes
    if not scopes:
        logger.error(
            "Scope queue payload contains no scopes",
            job_id=job.id,
        )
        return {"total": 0, "persisted": False}

    async with AsyncSessionLocal() as session:
        repository = ScopeRepository()
        inserted = await repository.build_to_db(
            session=session,
            scopes=scopes,
        )

    if not inserted:
        logger.error(
            "Failed to persist scopes",
            job_id=job.id,
            scope_count=len(scopes),
        )
        return {"total": len(scopes), "persisted": False}

    return {"total": len(scopes), "persisted": True}
