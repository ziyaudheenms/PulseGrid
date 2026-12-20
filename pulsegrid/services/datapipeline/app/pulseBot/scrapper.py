import asyncio
import datetime
import hashlib
import json
import random

import structlog
import trafilatura
import redis.asyncio as redis_asyncio
from typing import Any
from bson import ObjectId
from newspaper import Article
from curl_cffi.requests import AsyncSession, Response
from curl_cffi.requests.errors import RequestsError
from pymongo.asynchronous.database import AsyncDatabase

from pulseBot.pulse_profiles import PROFILES
from schema.source_schema import CrawlObjectSchema
from core.logging import setup_logging
from repository.pipelineErrorRepository import PipelineErrorRepository

setup_logging()
logger = structlog.get_logger()

class PulseBotScrapper:
    def __init__(
        self,
        db: AsyncDatabase,
        concurrency_limit: int,
        redis: redis_asyncio.Redis | None,
        max_retries: int = 3,
    ) -> None:
        self.db = db
        self.pipeline_errors = PipelineErrorRepository(db)
        self.redis = redis
        self.max_retries = max_retries 
        self.profiles = PROFILES 
        self.semaphore = asyncio.Semaphore(concurrency_limit)
        self.cache_key = 'pulsegrid:sources:article_meta_data:all'
        self.processed_urls_cache_key = 'pulsegrid:sources:scraper:processed_urls'
        self.collection = db["ArticleURL"]

    def _processed_url_identity(self, crawl_object_id: str | ObjectId, url: str) -> str:
        return hashlib.sha256(f"{crawl_object_id}:{url}".encode()).hexdigest()

    async def _process_single_url(self, session: AsyncSession, url: str, crawl_object: CrawlObjectSchema) -> bool:
        """Helper method to handle scraping and saving a single URL with retries."""
        """
        Semaphore is used to control the cuncorrent network request, like cuncorrent is to be used with http request or any form of network request
        """
        async with self.semaphore:
            crawl_object_id = None
            if isinstance(crawl_object.id, ObjectId):
                crawl_object_id = crawl_object.id
            elif crawl_object.id and ObjectId.is_valid(str(crawl_object.id)):
                crawl_object_id = ObjectId(str(crawl_object.id))
            crawl_object_id = crawl_object_id or crawl_object.source_id
            processed_url_identity = self._processed_url_identity(crawl_object_id, url)

            if self.redis is not None and await self.redis.sismember(
                self.processed_urls_cache_key,
                processed_url_identity,
            ):
                logger.info(
                    "Skipping URL found in processed cache",
                    url=url,
                    source_id=crawl_object.source_id,
                )
                return True

            browser_profile = random.choice(self.profiles)
            last_error = "Scraping failed without a successful attempt"
            
            for attempt in range(1, self.max_retries + 1):
                try:
                    response: Response = await session.get(
                        url=url, 
                        impersonate=browser_profile.impersonate,  
                        timeout=30, 
                        allow_redirects=True
                    )
                    
                    if response.status_code == 200:
                        logger.info("Successfully extracted the html data", url=url, source_id=crawl_object.source_id)

                        # Create a fresh Article instance per request to avoid race conditions
                        article = Article("")
                        article.download(input_html=response.text)
                        article.parse()

                        title_of_the_article = article.title
                        body_of_the_article = trafilatura.extract(response.text)
                        if not title_of_the_article or not body_of_the_article:
                            last_error = "Article extraction returned no title or body"
                            logger.warning(
                                last_error,
                                url=url,
                                source_id=crawl_object.source_id,
                                attempt=attempt,
                            )
                            if attempt < self.max_retries:
                                backoff = (2 ** attempt) + random.uniform(0.1, 0.5)
                                await asyncio.sleep(backoff)
                            continue

                        article_metadata = {
                            "crawl_object_id": crawl_object_id or crawl_object.source_id,
                            "category": crawl_object.category,
                            "title": title_of_the_article,  
                            "body": body_of_the_article,
                            "url" : url,
                            "created_at": datetime.datetime.now(datetime.timezone.utc),
                            "updated_at": datetime.datetime.now(datetime.timezone.utc),
                        }
                        
                        collection = self.db["articleMetaData"]
                        result = await collection.update_one(
                            {
                                "crawl_object_id": crawl_object_id or crawl_object.source_id,
                                "url": url,
                            },
                            {"$set": article_metadata},
                            upsert=True,
                        )

                        if result.acknowledged:
                            if self.redis is not None:
                                await self.redis.sadd(
                                    self.processed_urls_cache_key,
                                    processed_url_identity,
                                )

                            if result.upserted_id is None:
                                logger.info(
                                    "Article already existed; refreshed metadata",
                                    url=url,
                                    source_id=crawl_object.source_id,
                                )
                            else:
                                logger.info(
                                    f"Added article metadata into DB (attempt {attempt})",
                                    url=url,
                                    source_id=crawl_object.source_id,
                                )

                            if result.upserted_id is not None and self.redis is not None:
                                # Convert ObjectId or datetimes gracefully for Redis caching
                                cache_data = {**article_metadata, "_id": str(result.upserted_id)}
                                await self.redis.rpush(
                                    self.cache_key,
                                    json.dumps(cache_data, default=str),
                                )
                                logger.info(f"Successfully cached article (attempt {attempt})", url=url, source_id=crawl_object.source_id)
                            
                            return True

                        logger.warning(f"Failed to write article metadata to DB (attempt {attempt})", url=url, source_id=crawl_object.source_id)
                        last_error = "Failed to save article metadata to the database"

                    else:
                        last_error = f"HTTP {response.status_code} while scraping article"
                        logger.warning(f"HTTP status {response.status_code} received", url=url, source_id=crawl_object.source_id)

                except RequestsError as req_err:
                    last_error = f"Network error while scraping article: {req_err}"
                    logger.error(f"Network error on attempt {attempt}: {req_err}", url=url, source_id=crawl_object.source_id)
                except Exception as e:
                    last_error = f"Unexpected error while scraping article: {e}"
                    logger.error(f"Unexpected error on attempt {attempt}: {e}", url=url, source_id=crawl_object.source_id)

                # Exponential backoff delay before retrying
                if attempt < self.max_retries:
                    backoff = (2 ** attempt) + random.uniform(0.1, 0.5)
                    logger.info(f"Retrying URL in {backoff:.2f}s...", url=url, source_id=crawl_object.source_id)
                    await asyncio.sleep(backoff)

            logger.error("Failed to scrape URL after max retries", url=url, source_id=crawl_object.source_id)
            await self.pipeline_errors.record_error(
                current_step="scraping",
                pipeline_error=last_error,
                source_url=url,
            )
            return False

    async def scrap_the_URL(self, session: AsyncSession, crawl_object: CrawlObjectSchema) -> bool:
        urls_to_scrape = crawl_object.article_urls
        result_tracker: list[bool] = []
        unique_urls = list(dict.fromkeys(urls_to_scrape))

        for url in unique_urls:
            success = await self._process_single_url(session, url, crawl_object)
            result_tracker.append(success)
            
            # Brief human pause between scraping individual URLs within the same source
            await asyncio.sleep(random.uniform(1.0, 2.5))

        return all(result_tracker) if result_tracker else False

    async def load_the_collection(self, crawlObjects: list[CrawlObjectSchema]):
        if self.redis is not None:
            await self.redis.delete(
                self.cache_key,
                self.processed_urls_cache_key,
            )
            logger.info(
                "Reset scraper caches before starting scraping run",
                crawl_object_count=len(crawlObjects),
            )

        async with AsyncSession() as session:
            tasks = [
                self.scrap_the_URL(session=session, crawl_object=crawl_source)
                for crawl_source in crawlObjects
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            logger.info("Completed scraping all sources", result=results)
            return results
