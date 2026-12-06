"""
PulseAgent Summarization Module

Summarizes collection articles locally using sumy (LexRank) without external LLM calls,
cleans newsletter/roundup noise, deduplicates near-identical sentences, caps summaries
at up to 4 sentences, and persists results to MongoDB in cursor-paginated batches.
"""

import asyncio
import random
import re
import threading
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
_NLTK_LOCK = threading.Lock()
_NOISE_PHRASES = (
    "want this newsletter delivered to your inbox",
    "also in the letter:",
    "subscribe to our newsletter",
    "sign up for",
)


#this is used so that all the threads will look up to the same object
def _ensure_nltk_tokenizers_sync() -> None:
    with _NLTK_LOCK: #when all the threads are trying to access the same object , this will make sure that only one thread is accessing the object at a time. we have this lokck for that
        for pkg in ("punkt", "punkt_tab"):
            try:
                nltk.data.find(f"tokenizers/{pkg}")
            except LookupError:
                nltk.download(pkg, quiet=True)


def _clean_text_block(raw: str) -> str:
    """Cleans newsletter boilerplate, bullet roundups, and breadcrumb noise."""
    if not raw:
        return ""

    cleaned_lines: list[str] = []
    for line in raw.splitlines():
        s = re.sub(r"\s+", " ", line).strip()
        if not s:
            continue

        lower_s = s.lower()
        if any(phrase in lower_s for phrase in _NOISE_PHRASES):
            continue

        # Skip breadcrumb bars like "Business News›Tech›Newsletters›Morning Dispatch"
        if "›" in s and len(s.split("›")) >= 3:
            continue

        # Skip short bulleted roundup lines like "■ Oracle cancels $7bn Tencent AI deal..."
        if re.match(r"^[■▪•▸►]\s+", s) and len(s.split()) <= 18:
            continue

        s = re.sub(r"^[■▪•▸►]\s*", "", s).strip()
        if not s:
            continue

        if s[-1] not in ".!?":
            s = f"{s}."

        cleaned_lines.append(s)

    return " ".join(cleaned_lines).strip()


def _normalized_tokens(sentence: str) -> set[str]:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", sentence.lower())
    return {tok for tok in cleaned.split() if len(tok) > 1}


def _is_too_similar(candidate: str, selected_list: list[str], threshold: float = 0.72) -> bool:
    cand_tokens = _normalized_tokens(candidate)
    if not cand_tokens:
        return True


    #calculations for finding out the dupliacted using the math relation
    for existing in selected_list:
        exist_tokens = _normalized_tokens(existing)
        if not exist_tokens:
            continue
        union = cand_tokens | exist_tokens
        if not union:
            continue
        jaccard = len(cand_tokens & exist_tokens) / len(union)  ## ---> common words in both / total worlds in both ====> sives the similarity performance
        if jaccard >= threshold:
            return True

    return False


def _extract_unified_summary_sync(
    articles: list[dict[str, Any]],
    sentence_count: int = DEFAULT_SUMMARY_SENTENCES,
) -> str:
    """Extracts a deduplicated, noise-cleaned summary capped at sentence_count."""
    _ensure_nltk_tokenizers_sync()

    max_sentences = max(1, sentence_count)
    valid_articles = articles or []
    parts: list[str] = []

    for article in valid_articles:
        raw_title = (article.get("title") or "").strip()
        raw_body = (article.get("body") or "").strip()

        title = "" if raw_title == "(untitled)" else _clean_text_block(raw_title)
        body = "" if raw_body == "(no body provided)" else _clean_text_block(raw_body)

        if title and body:
            parts.append(f"{title} {body}".strip())
        elif title:
            parts.append(title)
        elif body:
            parts.append(body)

    corpus = "\n\n".join(parts).strip()
    if not corpus:
        return ""

    parser = PlaintextParser.from_string(corpus, Tokenizer("english"))
    total_sents = len(parser.document.sentences)
    if total_sents == 0:
        return ""

    candidate_pool_size = min(total_sents, max(max_sentences * 2, max_sentences + 2))

    stemmer = Stemmer("english")
    summarizer = LexRankSummarizer(stemmer)
    summarizer.stop_words = get_stop_words("english")

    ranked_candidates = [
        str(s).strip()
        for s in summarizer(parser.document, candidate_pool_size)
        if str(s).strip()
    ]

    deduped: list[str] = []
    for sent in ranked_candidates:
        if not _is_too_similar(sent, deduped):
            deduped.append(sent)
        if len(deduped) >= max_sentences:
            break

    #callback for the case where the lexrank summarizer fails to find any sentences, we will be using the first few sentences of the article as a fallback.
    if not deduped:
        for s in parser.document.sentences[:max_sentences]:  #since the LexRank failed here , the normal sentences will be used.
            txt = str(s).strip()
            if txt and not _is_too_similar(txt, deduped):
                deduped.append(txt)

    return " ".join(deduped).strip()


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