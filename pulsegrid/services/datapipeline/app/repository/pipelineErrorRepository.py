from pymongo.asynchronous.database import AsyncDatabase

from schema.source_schema import PipeLineError


class PipelineErrorRepository:
    def __init__(self, db: AsyncDatabase):
        self.collection = db["PipeLineError"]

    async def record_error(
        self,
        *,
        current_step: str,
        pipeline_error: str,
        source_url: str | None = None,
        object_id: str | None = None,
        article_title: str | None = None,
        is_collection_error: bool = False,
    ) -> None:
        error = PipeLineError(
            current_step=current_step,
            pipeline_error=pipeline_error,
            source_url=source_url,
            object_id=object_id,
            article_title=article_title,
            is_collection_error=is_collection_error,
        )
        await self.collection.insert_one(
            error.model_dump(by_alias=True, exclude={"id"}, exclude_none=True)
        )
