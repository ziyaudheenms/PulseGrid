import structlog
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.logging import setup_logging
from models.users import User

setup_logging()
logger = structlog.get_logger()


class UserRepository:
    async def ensure_user(
        self,
        session: AsyncSession,
        clerk_id: str,
        username: str,
        email: str,
    ) -> bool:
        logger.info(
            "Ensuring pulse feed user",
            clerk_id=clerk_id,
            username=username,
        )

        try:
            user = await session.get(User, clerk_id)
            is_new = user is None

            if is_new:
                user = User(
                    clerk_id=clerk_id,
                    username=username,
                    email=email,
                )
                session.add(user)
            else:
                user.username = username
                user.email = email

            await session.commit()
            await session.refresh(user)

            logger.info(
                "Pulse feed user ensured",
                clerk_id=clerk_id,
                is_new=is_new,
            )
            return is_new
        except Exception:
            await session.rollback()
            logger.exception(
                "Failed to ensure pulse feed user",
                clerk_id=clerk_id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to ensure pulse feed user",
            )
