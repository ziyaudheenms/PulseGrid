from datetime import datetime, timezone

import structlog
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from core.logging import setup_logging
from models.scopes import Scope
from schema.scope import Scope as ScopeSchema

setup_logging()
logger = structlog.get_logger()


class ScopeRepository:
    async def build_to_db(
        self,
        session: AsyncSession,
        scopes: list[ScopeSchema],
    ) -> bool:
        scope_count = len(scopes)
        logger.info(
            "Starting bulk insertion of scopes",
            scope_count=scope_count,
        )

        try:
            if not scopes:
                return True

            now = datetime.now(timezone.utc)
            values = [
                {
                    "name": scope.name,
                    "main_color": scope.main_color,
                    "icon_name": scope.icon_name,
                    "created_at": now,
                    "updated_at": now,
                }
                for scope in scopes
            ]

            stmt = insert(Scope).values(values)
            stmt = stmt.on_conflict_do_update(
                index_elements=[Scope.name],
                set_={
                    "main_color": stmt.excluded.main_color,
                    "icon_name": stmt.excluded.icon_name,
                    "updated_at": now,
                },
            )
            await session.execute(stmt)
            await session.commit()

            logger.info(
                "Successfully inserted scopes",
                scope_count=scope_count,
            )
            return True
        except Exception:
            logger.exception(
                "Failed to insert scopes",
                scope_count=scope_count,
            )
            try:
                await session.rollback()
                logger.warning(
                    "Rolled back scope insertion",
                    scope_count=scope_count,
                )
            except Exception:
                logger.exception(
                    "Failed to roll back scope insertion",
                    scope_count=scope_count,
                )
            return False
