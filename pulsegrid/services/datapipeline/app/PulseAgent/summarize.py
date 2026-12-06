"""
PulseAgent Summarization Module

Summarizes collection articles locally using sumy (LexRank) without external LLM calls
and persists results to MongoDB in cursor-paginated batches.
"""

import asyncio
import random
from typing import Any

import nltk
import structlog
from bson import ObjectId
from pymongo import UpdateOne
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import BulkWriteError
from sumy.nlp.stemmers import Stemmer
from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.lex_rank import LexRankSummarizer
from sumy.utils import get_stop_words

from core.logging import setup_logging

setup_logging()
logger = structlog.get_logger()

DEFAULT_BATCH_SIZE = 50
DEFAULT_SUMMARY_SENTENCES = 4


def _ensure_nltk_tokenizers_sync() -> None:
    for pkg in ("punkt", "punkt_tab"):
        try:
            nltk.data.find(f"tokenizers/{pkg}")
        except LookupError:
            nltk.download(pkg, quiet=True)


def _extract_unified_summary_sync(
    articles: list[dict[str, Any]],
    sentence_count: int = DEFAULT_SUMMARY_SENTENCES,
) -> str:
    """Extracts a clean local summary across all articles in a collection without an LLM."""
    _ensure_nltk_tokenizers_sync()

    parts: list[str] = []
    for article in articles or []:
        title = (article.get("title") or "").strip()
        body = (article.get("body") or "").strip()

        has_title = bool(title) and title != "(untitled)"
        has_body = bool(body) and body != "(no body provided)"

        if has_title and has_body:
            parts.append(f"{title}. {body}")
        elif has_title:
            parts.append(title)
        elif has_body:
            parts.append(body)

    corpus = "\n\n".join(parts).strip()
    if not corpus:
        return ""

    parser = PlaintextParser.from_string(corpus, Tokenizer("english"))
    stemmer = Stemmer("english")
    summarizer = LexRankSummarizer(stemmer)
    summarizer.stop_words = get_stop_words("english")

    selected = summarizer(parser.document, sentence_count)
    summary = " ".join(str(sentence).strip() for sentence in selected).strip()

    if not summary:
        fallback_sents = [str(s).strip() for s in parser.document.sentences[:sentence_count]]
        summary = " ".join(fallback_sents).strip()

    return summary


class PulseSummarizer:
    def __init__(
        self,
        db: AsyncDatabase,
        concurrency_limit: int,
        max_retries: int,
        batch_size: int = DEFAULT_BATCH_SIZE,
    ):
        self.concurrency_limit = concurrency_limit
        self.max_retries = max_retries
        self.batch_size = batch_size
        self.semaphore = asyncio.Semaphore(max(1, concurrency_limit))
        self.collection = db["articleCollection"]
        self.article_collection = db["articleMetaData"]

    async def sync_to_db(self, records: list[dict[str, Any]], batch_id: str) -> bool:
        """Uses bulk_write to update summarized collection documents in MongoDB."""
        if not records:
            logger.info("No records to update in the database.", batch_id=batch_id)
            return False

        bulk_operations = [
            UpdateOne(
                {"_id": record["_id"]},
                {
                    "$set": {
                        "shared_facts": record.get("shared_facts", []),
                        "dissimilarities": record.get("dissimilarities", []),
                        "unified_summary": record.get("unified_summary", ""),
                    }
                },
            )
            for record in records
        ]
        record_count = len(bulk_operations)

        try:
            result = await self.collection.bulk_write(bulk_operations, ordered=False)
            matched = result.matched_count
            modified = result.modified_count

            logger.info(
                "saved the summary analysis to the db",
                record_count=record_count,
                batch_id=batch_id,
                matched_count=matched,
                modified_count=modified,
            )

            return matched == record_count

        except BulkWriteError as bwe:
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
            logger.error(
                "Unexpected database error during bulk write",
                record_count=record_count,
                batch_id=batch_id,
                error=str(e),
                exc_info=True,
            )
            return False

    async def summarizer_engine(self, collection: dict[str, Any], batch_id: str) -> dict[str, Any] | None:
        """Summarizes a collection locally using sumy (LexRank) without external LLM calls."""
        async with self.semaphore:
            collection_id = collection.get("_id")
            articles = collection.get("articles") or []

            for attempt in range(self.max_retries + 1):
                try:
                    unified_summary = await asyncio.to_thread(
                        _extract_unified_summary_sync,
                        articles,
                        DEFAULT_SUMMARY_SENTENCES,
                    )

                    response_dict: dict[str, Any] = {
                        "_id": collection_id,
                        "shared_facts": [],
                        "dissimilarities": [],
                        "unified_summary": unified_summary,
                    }

                    logger.info(
                        "successfully summarized the collection locally",
                        batch_id=batch_id,
                        collection_id=str(collection_id),
                        response=response_dict,
                    )
                    return response_dict

                except Exception as e:
                    err_msg = str(e)
                    logger.error(
                        "Unexpected error during local summarization",
                        batch_id=batch_id,
                        collection_id=str(collection_id),
                        attempt=attempt + 1,
                        error=err_msg,
                    )

                    if attempt < self.max_retries:
                        sleep_for = 2 * (2 ** attempt) + random.uniform(0.1, 0.8)
                        await asyncio.sleep(sleep_for)
                        continue

                    logger.error(
                        "Some unexpected errors, all retries are over.",
                        batch_id=batch_id,
                        collection_id=str(collection_id),
                        error=err_msg,
                    )
                    return None

            return None

    async def _initiate_the_collection(self, collection: list[dict[str, Any]], batch_id: str) -> bool:
        """Fires up collection summarization tasks with asyncio.gather."""
        logger.info(
            "Initiating the summarization for the batch",
            batch_id=batch_id,
            collection_size=len(collection),
        )

        tasks = [
            self.summarizer_engine(collection_document, batch_id)
            for collection_document in collection
        ]
        results: list[dict[str, Any] | Any] = await asyncio.gather(*tasks, return_exceptions=True)

        reports: list[dict[str, Any]] = []
        failed_collections = False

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

    async def start_the_summarizer(self) -> bool:
        """Fetches collection records batch by batch using cursor pagination."""
        last_seen_id: ObjectId | None = None
        batch_final_processing_result: list[bool] = []

        while True:
            query: dict[str, Any] = {}
            if last_seen_id:
                query["_id"] = {"$gt": last_seen_id}

            pipeline = [
                {"$match": query},
                {"$sort": {"_id": 1}},
                {"$limit": self.batch_size},
                {
                    "$lookup": {
                        "from": self.article_collection.name,
                        "localField": "article_ids",
                        "foreignField": "_id",
                        "pipeline": [
                            {
                                "$project": {
                                    "title": 1,
                                    "body": 1,
                                }
                            }
                        ],
                        "as": "articles",
                    }
                },
            ]

            cursor = await self.collection.aggregate(pipeline)
            batch_collections: list[dict[str, Any]] = []

            async for collection_document in cursor:
                collection_dict = {
                    "_id": collection_document.get("_id"),
                    "category": collection_document.get("category"),
                    "article_ids": collection_document.get("article_ids"),
                    "articles": collection_document.get("articles"),
                }
                batch_collections.append(collection_dict)

            if not batch_collections:
                logger.info("No more collections to process. Exiting.")
                break

            last_seen_id = ObjectId(batch_collections[-1]["_id"])
            batch_id = str(last_seen_id)

            bool_response = await self._initiate_the_collection(batch_collections, batch_id)
            logger.info(
                "Batch processing completed",
                batch_id=batch_id,
                update_success=bool_response,
            )
            batch_final_processing_result.append(bool_response)
            await asyncio.sleep(0.5)

        if not batch_final_processing_result or not all(batch_final_processing_result):
            logger.info(
                "All batches havent completely processed summary Analysis",
                results=batch_final_processing_result,
            )
            return False

        logger.info(
            "All batches successfully passed summary Analysis",
            results=batch_final_processing_result,
        )
        return True