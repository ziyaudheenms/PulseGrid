from fastapi import APIRouter, HTTPException, status
import structlog

from bullmq import Queue
from core.queue import get_queue
from core.logging import setup_logging
from schema.scope import ScopeCreate
from schema.common import ApiResponseSchema

setup_logging()
logger = structlog.get_logger()

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post(
    "/scopes",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=ApiResponseSchema[str],
)
async def add_scopes(payload: ScopeCreate) -> ApiResponseSchema[str]:
    if not payload.scopes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one scope is required",
        )

    logger.info(
        "Scope queue task triggered by admin API",
        scope_count=len(payload.scopes),
    )

    queue: Queue = get_queue("core_api")
    job = await queue.add(
        "upsert_scopes",
        {
            "scopes": [
                scope.model_dump()
                for scope in payload.scopes
            ],
        },
    )

    return ApiResponseSchema(
        status_code=status.HTTP_202_ACCEPTED,
        message="Scope update queued successfully",
        data=str(job.id),
    )