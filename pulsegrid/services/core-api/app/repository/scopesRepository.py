from datetime import datetime, timezone

import structlog
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select, exists
from sqlalchemy.ext.asyncio import AsyncSession

from core.logging import setup_logging
from models.scopes import Scope
from models.final_collections import FinalCollection
from schema.scope import Scope as ScopeSchema

setup_logging()
logger = structlog.get_logger()


class ScopeRepository:
    async def get_all_scope_names(
        self,
        session: AsyncSession,
    ) -> list[str]:
        logger.info("Starting scope table lookup")

        try:
            stmt = select(Scope.name).order_by(Scope.name)
            result = await session.scalars(stmt)
            scope_names = list(result.all())

            logger.info(
                "Successfully retrieved scopes",
                scope_count=len(scope_names),
            )
            return scope_names
        except Exception:
            logger.exception("Failed to retrieve scopes")
            try:
                await session.rollback()
                logger.warning("Rolled back scope table lookup")
            except Exception:
                logger.exception("Failed to roll back scope table lookup")
            return []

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
                logger.info("No scopes provided for bulk insertion")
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


    async def get_collections_based_on_scope(
            self,
            session: AsyncSession,
            scope_name: str,
            limit: int = 20,  # Default limit to 20 collections
    ) -> list[FinalCollection] | None:
        logger.info(
            "Starting collection lookup by scope",
            scope_name=scope_name,
            limit=limit,
        )

        try:
            #first we have to check whether the scope exists or not
            scope_exists_query = select(exists().where(Scope.name == scope_name))
            result = await session.scalar(scope_exists_query)
            scope_exists = bool(result)

            if not scope_exists:
                logger.warning(
                    "Scope does not exist",
                    scope_name=scope_name,
                )
                return None

            #now we need to get the N no of collections based on the given scope name.
            #preparing the statment
            stmt = (
                select(FinalCollection)
                .where(FinalCollection.category == scope_name)
                .order_by(FinalCollection.popularity_factor.desc())
                .limit(limit)  # Adjust the limit as needed
            )

            result = await session.scalars(stmt) #scalar is used, which will internally use the execute command and gives the list of single tupled records, which scalar will unpack into list we need
            collections = list(result.all()) #.all() pulls the records out and list() converts it into python FinalCollection type

            logger.info(
                "Successfully retrieved collections by scope",
                scope_name=scope_name,
                limit=limit,
                collection_count=len(collections),
            )
            return collections
        except Exception:
            logger.exception(
                "Failed to retrieve collections by scope",
                scope_name=scope_name,
                limit=limit,
            )
            try:
                await session.rollback()
                logger.warning(
                    "Rolled back collection lookup by scope",
                    scope_name=scope_name,
                )
            except Exception:
                logger.exception(
                    "Failed to roll back collection lookup by scope",
                    scope_name=scope_name,
                )
            return None



        
        
