from fastapi import HTTPException, status
from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase
from schema.source_schema import SourceSchema

class SourceRepository:
    def __init__(self, db: AsyncDatabase):
        self.collection = db["source"]  #Collection inside the database where these documents are stored
        self.article_collection = db["articleCollection"]

    async def create_source(self, source_data: list[dict]) -> dict:
        result = await self.collection.insert_many(source_data)
        return {"inserted_ids": [str(id) for id in result.inserted_ids]}

    async def get_by_name(self, name: str) -> dict | None:
        document =  await self.collection.find_one({"source_name": name})
        return document

    async def get_by_name_of_array(self, names: list[str]) -> list | None:
        documents =  await self.collection.find({"source_name": {"$in": names}}).to_list(length=None)  # $in operator is used to match any of the names in the list
        return documents

    async def get_all_sources(self) -> list:
        return await self.collection.find().to_list(length=None)

    async def get_final_cursor_based_outings(self, last_seen_id: str | None = None) -> dict | None:
        query = {}
        if last_seen_id is not None:
            query["_id"] = {"$gt": ObjectId(last_seen_id)}
        print(query)
        pipeline = [
            {"$match": query},
            {"$sort": {"_id": 1}},
            {"$limit": 25},
            {
                "$lookup": {
                    "from": "articleMetaData",
                    "localField": "best_article_id",
                    "foreignField": "_id",
                    "as": "best_article",
                }
            },
            {
                "$unwind": {
                    "path": "$best_article",
                    "preserveNullAndEmptyArrays": True,
                }
            },
            {
                "$project": {
                    "_id": 1,
                    "cluster_id": 1,
                    "collection_title": "$best_article.title",
                    "category": 1,
                    "article_no": 1,
                    "created_at": 1,
                    "final_collection_score": 1,
                    "popularity_factor": 1,
                    "quality_factor": 1,
                    "unified_summary": 1,
                }
            },
        ]
        cursor = await self.article_collection.aggregate(pipeline)
        documents = await cursor.to_list(length=25)

        next_last_seen_id = str(documents[-1]["_id"]) if documents else last_seen_id
        return {"data": documents, "last_seen_id": next_last_seen_id}

    async def get_the_final_detailed_collection_report(self, collection_id: str) -> dict | None:

        pipeline = [
            {"$match": {"_id": ObjectId(collection_id)}},
            {
                "$lookup": {
                    "from": "articleMetaData",
                    "localField": "best_article_id",
                    "foreignField": "_id",
                    "as": "best_article",
                }
            },
            ## lookup property always return as an array for even a single item, since we need the best article as a single object we need to unwind it to get the first element of the array.
            {
                "$unwind": {
                    "path": "$best_article",
                    "preserveNullAndEmptyArrays": True,  ##is used to allow the unwind to return null if there is no best article instead of removing the document from the result set.
                }
            },
            {
                "$lookup": {
                    "from": "articleMetaData",
                    "localField": "article_ids",
                    "foreignField": "_id",
                    "as": "articles",
                    "pipeline": [
                        {"$unset": "embedding"},
                    ],
                }
            },
            {
                "$project": {
                    "_id": 1,
                    "cluster_id": 1,
                    "collection_title": "$best_article.title",
                    "category": 1,
                    "article_no": 1,
                    "created_at": 1,
                    "final_collection_score": 1,
                    "popularity_factor": 1,
                    "quality_factor": 1,
                    "unified_summary": 1,
                    "articles": 1,
                    "chatPrompt": 1,
                    "dissimilarities": 1,
                    "shared_facts": 1,
                }
            },
        ]

        cursor = await self.article_collection.aggregate(pipeline)
        document = await cursor.to_list(length=1)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection with ID '{collection_id}' not found."
            )
        return document[0]



    async def get_final_cursor_based_detailed_outings(
        self,
        last_seen_id: str | None = None,
    ) -> dict | None:
        query = {}
        if last_seen_id is not None:
            query["_id"] = {"$gt": ObjectId(last_seen_id)}

        pipeline = [
            {"$match": query},
            {"$sort": {"final_collection_score": -1, "_id": 1}},
            {"$limit": 25},
            {
                "$lookup": {
                    "from": "articleMetaData",
                    "localField": "best_article_id",
                    "foreignField": "_id",
                    "as": "best_article",
                }
            },
            {
                "$unwind": {
                    "path": "$best_article",
                    "preserveNullAndEmptyArrays": True,
                }
            },
            {
                "$lookup": {
                    "from": "articleMetaData",
                    "localField": "article_ids",
                    "foreignField": "_id",
                    "as": "articles",
                    "pipeline": [
                        {
                            "$unset": [
                                "body",
                                "crawl_object_id",
                                "created_at",
                                "updated_at",
                                "embedding",
                                "status",
                            ]
                        },
                    ],
                }
            },
            {
                "$project": {
                    "_id": 1,
                    "cluster_id": 1,
                    "collection_title": "$best_article.title",
                    "category": 1,
                    "article_no": 1,
                    "final_collection_score": 1,
                    "popularity_factor": 1,
                    "quality_factor": 1,
                    "unified_summary": 1,
                    "articles": 1,
                    "chatPrompt": 1,
                    "dissimilarities": 1,
                    "shared_facts": 1,
                }
            },
        ]

        cursor = await self.article_collection.aggregate(pipeline)
        documents = await cursor.to_list(length=25)

        next_last_seen_id = str(documents[-1]["_id"]) if documents else last_seen_id
        return {"data": documents, "last_seen_id": next_last_seen_id}