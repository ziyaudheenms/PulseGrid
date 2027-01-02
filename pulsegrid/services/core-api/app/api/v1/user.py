import redis.asyncio as redis_asyncio
import structlog
from fastapi import APIRouter, HTTPException, Request, status

from core.database import AsyncSessionLocal
from core.logging import setup_logging
from repository.userRepository import UserRepository
from schema.common import ApiResponseSchema

setup_logging()
logger = structlog.get_logger()

router = APIRouter(prefix="/user", tags=["user"])


@router.get(
    "/pulseFeed",
    response_model=ApiResponseSchema[str],
)
async def get_pulse_feed(
    request: Request,
) -> ApiResponseSchema[str]:
    logger.info("Resolving pulse feed user", headers=request.headers)
    clerk_id = (
        request.headers.get("x-clerk-user-id")
        or request.headers.get("clerk_id")
        or ""
    )
    username = (
        request.headers.get("x-clerk-username")
        or request.headers.get("username")
        or ""
    )
    email = (
        request.headers.get("x-clerk-email")
        or request.headers.get("email")
        or ""
    )

    if not clerk_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing clerk_id header",
        )

    redis_client: redis_asyncio.Redis = request.app.state.redis
    redis_user_position = await redis_client.lpos("pulseGrid_users_id", clerk_id)

    if redis_user_position is None:
        logger.info(
            "Pulse feed user missing from Redis; checking database",
            clerk_id=clerk_id,
        )
        async with AsyncSessionLocal() as session:
            repository = UserRepository()
            await repository.ensure_user(
                session=session,
                clerk_id=clerk_id,
                username=username,
                email=email,
            )

        await redis_client.rpush("pulseGrid_users_id", clerk_id)
    else:
        logger.info(
            "Pulse feed user found in Redis",
            clerk_id=clerk_id,
        )

    return ApiResponseSchema(
        status_code=200,
        message="Pulse feed user resolved successfully",
        data=clerk_id,
    )