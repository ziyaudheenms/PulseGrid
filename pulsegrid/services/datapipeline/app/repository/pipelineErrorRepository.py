from pymongo.asynchronous.database import AsyncDatabase
from bson import ObjectId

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

    async def list_errors(
        self,
        last_seen_id: str | None = None,
        limit: int = 25,
    ) -> dict:
        query = {}
        if last_seen_id:
            try:
                query["_id"] = {"$gt": ObjectId(last_seen_id)}
            except Exception as exc:
                raise ValueError("Invalid pipeline error cursor") from exc

        cursor = self.collection.find(query).sort("_id", 1).limit(limit)
        documents = await cursor.to_list(length=limit)

        for document in documents:
            document["_id"] = str(document["_id"])
            if document.get("object_id") is not None:
                document["object_id"] = str(document["object_id"])

        next_cursor = documents[-1]["_id"] if len(documents) == limit else None
        return {"data": documents, "last_cursor": next_cursor}
