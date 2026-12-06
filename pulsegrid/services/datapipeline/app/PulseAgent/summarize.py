"""
PulseAgent Summarization Module


Here we are using the pulseAgent inorder to summarize the collections we have in the database.
We have to summarize what the collections are talking about 
"""
import random
import asyncio
from typing import Any
from bson import ObjectId

import structlog
from pymongo import UpdateOne
from google.genai import types
from google.genai.errors import APIError
from pymongo.errors import BulkWriteError
from pymongo.asynchronous.database import AsyncDatabase

from core.logging import setup_logging
from .system_prompts.summarizer import pulse_summarize_agent_prompt
from .task_prompts.single_agent_summarizer import single_agent_summarizer_task_spec_prompt
from .user_prompts.single_agent_prompt import single_agent_user_prompt
from .llm_engines.summarizer import AgentEngine, single_agent_engine
from .formatted_structure_schema.single_agent_schema import SingleAgentresponseSchema

setup_logging()
logger = structlog.get_logger()

DEFAULT_BATCH_SIZE = 50
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
class PulseSummarizer:
    def __init__(
            self, 
            db: AsyncDatabase,
            concurrency_limit: int,
            max_retries: int,
            batch_size: int = DEFAULT_BATCH_SIZE
        ):
        self.concurrency_limit = concurrency_limit
        self.max_retries = max_retries
        self.batch_size = batch_size
        self.semaphore = asyncio.Semaphore(1)
        self.collection = db["articleCollection"]
        self.article_collection = db["articleMetaData"]


    async def sync_to_db(self, records: list[dict[str, Any]], batch_id: str) -> bool:
        """
            we will be using the bulk insertion process to update all in the db.       
            we will be shooting by the bulk insertion process to update all in the db.
        """
        
        if not records:
            logger.info("No records to update in the database.", batch_id=batch_id)
            return False

        bulk_operations = [
            UpdateOne(
                {"_id": record["_id"]},
                {"$set": {
                    "shared_facts": record.get("shared_facts", []),
                    "dissimilarities": record.get("dissimilarities", []),
                    "unified_summary": record.get("unified_summary", "")
                }}
            )
            for record in records
        ]
        record_count = len(bulk_operations)
        try:
            # 1. Execute bulk write and capture the acknowledgment result object
            result = await self.collection.bulk_write(bulk_operations, ordered=False)
            
            # 2. Extract acknowledgment metrics from the result object
            matched = result.matched_count
            modified = result.modified_count  # if the coming data is already the value , mongodb will not perform the updatioin function
            
            logger.info(
                "saved the summary analyssis to the db",
                record_count=record_count,
                batch_id=batch_id,
                matched_count=matched,
                modified_count=modified,
            )

            #modified sometimes comes less becase may be if the updating value exists, the modified doesnt counts
            return matched == record_count

        except BulkWriteError as bwe:
            # 3. Handle partial failures if `ordered=False` encounters specific document errors
            details = bwe.details
            matched_count = details.get("nMatched", 0)
            write_errors = details.get("writeErrors", [])
            write_concern_errors = details.get("writeConcernErrors", [])
            logger.warning(
                "Bulk write completed with errors",
                record_count=record_count,
                batch_id=batch_id,
                matched_count=matched_count,
                write_error_count=len(write_errors),
                write_concern_error_count=len(write_concern_errors),
            )
            return matched_count == record_count

        except Exception as e:
            # 4. Handle catastrophic network or connection drops
            logger.error(
                "Unexpected database error during bulk write",
                record_count=record_count,
                batch_id=batch_id,
                error=str(e),
                exc_info=True,
            )
            return False



        
    async def summarizer_engine(self, collection: dict[str, Any], batch_id: str):
        """
        with the help of semaphore and based on the no of articles a collection have,
        we will decide whether to use the single agent or multi agent summarizer.
        """
        async with self.semaphore:
            category_details: str = f"Category: {collection.get('category')}"

            article_sections = []
            for article_number, article in enumerate(collection.get("articles", []), start=1):
                title = article.get("title") or "(untitled)"
                body = article.get("body") or "(no body provided)"
                article_sections.append(
                    f"--- ARTICLE {article_number} ---\n"
                    f"Title: {title}\n"
                    f"Body:\n{body}"
                )

            articles_to_refer = "\n\n".join(article_sections)

            user_promt: str | None = None

            for attempt in range(self.max_retries):

                try:
                    user_promt = single_agent_user_prompt(category_details, articles_to_refer)

                    #taking up the llm engine
                    llm_engine: AgentEngine = single_agent_engine
                    
                    #aio.models is used in order to make it combactable with the asyncio environment
                    responce = await llm_engine.client.aio.models.generate_content(
                        model=llm_engine.model,
                        contents=user_promt,
                        config=types.GenerateContentConfig(
                            system_instruction= pulse_summarize_agent_prompt(single_agent_summarizer_task_spec_prompt()),
                            temperature=llm_engine.temperature,
                            response_mime_type="application/json",
                            response_schema= SingleAgentresponseSchema,
                            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
                        ),
                    )

                    structured_response: SingleAgentresponseSchema | None = responce.parsed

                    #in case if the responce.parsed is None we have to manually update the structured_response with the help of the responce.text
                    if structured_response is None and responce.text:
                        structured_response = SingleAgentresponseSchema.model_validate_json(responce.text)

                
                    responce_dict : dict[str, Any] = {
                        "_id" : collection.get("_id"),
                        "shared_facts": structured_response.shared_facts,
                        "dissimilarities": structured_response.dissimilarities,
                        "unified_summary": structured_response.unified_summary,
                    }

                    return responce_dict

                except APIError as ae:
                    status = getattr(ae, "code", None)
                    msg = str(ae)

                    # Daily quota exhaustion will not recover within short backoff windows
                    if status == 429 and "PerDay" in msg:
                        logger.error(
                            "Daily quota exhausted, cannot recover within short backoff windows",
                            batch_id=batch_id,
                            collection_id=str(collection.get("_id")),
                            error=msg,
                        )

                    if status in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                        logger.info(
                            "Retrying due to APIError",
                            batch_id=batch_id,
                            collection_id=str(collection.get("_id")),
                            attempt=attempt + 1,
                            status=status,
                            error=msg,
                        )
                        # sleep_for = 2 * (2 ** attempt) + random.uniform(0.1, 0.8)
                        # await asyncio.sleep(sleep_for)
                        await asyncio.sleep(60)
                        continue

                    logger.error(
                        "APIError encountered during summarization",
                        batch_id=batch_id,
                        collection_id=str(collection.get("_id")),
                        error=msg,
                    )
                    return None

                except Exception as e:
                    logger.error(
                        "Unexpected error during summarization",
                        batch_id=batch_id,
                        collection_id=str(collection.get("_id")),
                        error=str(e),
                    )

                    if attempt < self.max_retries:
                        logger.info(
                            "Retrying due to unexpected error",
                            batch_id=batch_id,
                            collection_id=str(collection.get("_id")),
                            attempt=attempt + 1,
                        )
                        # sleep_for = 2 * (2 ** attempt) + random.uniform(0.1, 0.8)
                        # await asyncio.sleep(sleep_for)
                        await asyncio.sleep(60)
                        continue

                    logger.error(
                        "Some Unexpecetd Errors , All the reties are over.",
                        batch_id=batch_id,
                        collection_id=str(collection.get("_id")),
                        error=msg,
                    )
                    return None

    async def _initiate_the_collection(self, collection: list[dict[str, Any]], batch_id: str):
        """
            used to fire up the collections with the asyncioio.gather operation        
        """

        logger.info(
            f"Intitiating the summarization for the batch",
            batch_id = batch_id,
            collection_size = len(collection)
        )

        tasks = [self.summarizer_engine(collection_document, batch_id) for collection_document in collection]
        results: list[dict[str, Any] | Any] = await asyncio.gather(*tasks, return_exceptions=True)

        reports: list[dict[str, Any]] = []
        failed_collections = False

        #filtering out the error returned task responce and only adding the succedded ones to the reports list
        #used to filter off the accidentally failures of the asyncio.gather operation and only adding the succedded ones to the reports list
        for result in results:
            if isinstance(result, BaseException):
                failed_collections = True
                logger.error(
                    "Failed to summarize collection due to an exception",
                    batch_id=batch_id,
                    error=str(result),
                )
            elif result is not None:
                reports.append(result)
            else:
                failed_collections = True

        logger.info(
            "completed the summarization for the batch",
            batch_id=batch_id,
            num_collections=len(collection),
            analysed_collections=len(reports),
            failed_collections=failed_collections,
        )

        batch_success = await self.sync_to_db(records=reports, batch_id=batch_id)

        logger.info(
            "Completed summarization and database update for the batch",
            batch_id=batch_id,
            num_collections=len(collection),
            update_success=batch_success,
        )

        return batch_success

 
    async def start_the_summarizer(self):

        """
            we are implementing the cursor based approch to fetch the db records batch by batch.            
        """

        last_seen_id = None
        batch_final_processing_result = []
        while True:
            query = {}
            if last_seen_id:
                query["_id"] = {"$gt" : last_seen_id}

            pipeline = [
                {
                    "$match" : query
                },
                {
                    "$sort" : {"_id" : 1}
                },
                {
                    "$limit" : self.batch_size
                },
                {
                    "$lookup": {
                        "from": self.article_collection.name,
                        "localField": "article_ids",
                        "foreignField": "_id",
                        #we dont need all the field of the dcument , so we would implement the project inside pipeline
                        "pipeline" : [
                            {
                                "$project": {
                                    "title": 1,
                                    "body" : 1,
                                }
                            }
                        ],
                    "as": "articles", # the left joined collection will be stored in this document field
                    }
                },
            ]

            cursor = await self.collection.aggregate(pipeline)
            batch_collections : list[dict[str, Any]] = []

            async for collection_document in cursor:
                collection_dict = {
                    "_id" : collection_document.get("_id"),
                    "category" : collection_document.get("category"),
                    "article_ids" : collection_document.get("article_ids"),
                    "articles" : collection_document.get("articles"),
                }

                batch_collections.append(collection_dict)

            #base condition for escaping from this while loop.
            if not batch_collections:
                logger.info("No more collections to process. Exiting.")
                break

            
            last_seen_id = ObjectId(batch_collections[-1]["_id"])
            #now we have to offload the batch to the ranking process
            batch_id = str(last_seen_id) if last_seen_id else "Initial Batch"  # Using the last seen ID as the batch ID

            bool_responce = await self._initiate_the_collection(batch_collections, batch_id)
            logger.info(
                "Batch processing completed",
                batch_id=batch_id,
                update_success=bool_responce
            )
            batch_final_processing_result.append(bool_responce)
            await asyncio.sleep(0.5)

        
        if not all(batch_final_processing_result):
            logger.info(
                "All batches havent completely processed summary Analysis",
                results = batch_final_processing_result
            )
        else:
            logger.info(
                "All batches successfully passed summary Analysis",
                results = batch_final_processing_result
            )
            
        return all(batch_final_processing_result)
