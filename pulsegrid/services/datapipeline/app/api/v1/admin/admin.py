import os
import structlog
from fastapi import APIRouter, Depends, HTTPException, status, Response
import redis.asyncio as redis_asyncio
# from pymongo.asynchronous.database import AsyncDatabase


from core.queue import get_queue
from tasks.datapipeline_flow import enqueue_datapipeline_flow
from schema.source_schema import SourceIds, SourceSchema, SourceCollection, FinalOut
from service.sourceService import SourceService
from api.deps import get_redis_client, get_source_service
from core.logging import setup_logging
from schema.common import ApiResponseSchema

setup_logging()
logger = structlog.get_logger()

router = APIRouter(prefix="/admin", tags=["admin"])

#loading all the required cache keys.
cache_key = os.getenv("cache_key")
crawler_cache_key = os.getenv("crawler_cache_key")
final_data_cache_key = os.getenv("final_data_cache_key")

@router.post("/source", status_code=status.HTTP_201_CREATED,response_model=ApiResponseSchema[SourceIds])
async def create_source(
    source: list[SourceSchema] , # the frontend sends a list of sources
    service: SourceService = Depends(get_source_service),
    redis_client: redis_asyncio.Redis | None = Depends(get_redis_client)
):
    """Create a new source in the database used for data ingestion."""

    newly_created_source = await service.register_new_source(source) #the return of this service will be of like {"inserted-ids": [....,.....,....]}

    await redis_client.delete(cache_key)  #invalidatting the cache since new item has been added into the sources list
    logger.info("made the cache for sources:all expired. since new source has been added into it",)


    return ApiResponseSchema(
        status_code=201,
        message=f"Successfully Created the sources",
        data=newly_created_source
    )


@router.get("/source", response_model=ApiResponseSchema[SourceCollection])
async def get_source(
    service: SourceService = Depends(get_source_service),
    redis_client: redis_asyncio.Redis | None = Depends(get_redis_client)
):
    """Get all sources from the database."""

    
    cached_sources = await redis_client.get(cache_key) if redis_client else None

    if cached_sources:
        logger.info("successfully retrieved the data from cache")
        return Response(content=cached_sources, media_type="application/json")   #Response object uses the starlette's inbuild to directly process the stringified json object (pydantic serialized) into the return format


    sources = await service.get_all_sources()

    serialised_responce = ApiResponseSchema(
        status_code=200,
        message="Successfully retrieved all sources",
        data=SourceCollection(sources=sources)       #SourceCollection expects like ---->    {"sources": [source1, source2, ...]} but  what we get is just a list kike  [source1, source2, ...] therefore wrap the sources with SourceCollection(sources=sources)
    )

    await redis_client.set(cache_key, serialised_responce.model_dump_json()) #.model_dump_json() is used to convert the pydantic serialized responce into stringified json responce so that to save into redis.
    logger.info("successfully set the cached responce")

    return serialised_responce



@router.get("/start-engine", response_model=ApiResponseSchema[str])
async def start_pipeline_engine():

    # Offload task to BullMQ queue
    queue = get_queue('data_pipeline')
    ## ALL the datapipeline Process that which we have to dooo, sequentially each step will be executeddddd

    #the job id of the parent , the outermost task that which gets executed at the end
    job_id = await enqueue_datapipeline_flow() #this will start the stepped background process

    return ApiResponseSchema(
        status_code=200,
        message="Started the data pipeline engine.",
        data=f"Job ID: {job_id}"
    )

@router.get("/crawl", response_model=ApiResponseSchema[str])
async def implement_crawler():

    # Offload task to BullMQ queue
    queue = get_queue('data_pipeline')
    
    job = await queue.add("implement_crawler", {})

    return ApiResponseSchema(
        status_code=200,
        message="Crawler task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )


@router.get("/scrap", response_model=ApiResponseSchema[str])
async def implement_scrapper():

    # Offload task to BullMQ queue
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_scrapper", {})

    return ApiResponseSchema(
        status_code=200,
        message="Scrapper task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

@router.get("/embedd", response_model=ApiResponseSchema[str])
async def implement_embedding():

    # Offload task to BullMQ queue
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_embedding", {})

    return ApiResponseSchema(
        status_code=200,
        message="Embedding task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

@router.get("/classify", response_model=ApiResponseSchema[str])
async def implement_classification():

    # Offload task to BullMQ queue
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_classification", {})

    return ApiResponseSchema(
        status_code=200,
        message="Classification task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

@router.post("/clickbait", response_model=ApiResponseSchema[str])
async def implement_clickbait_analysis():
    """Enqueue clickbait analysis for all articles in each category."""
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_clickbait", {})

    return ApiResponseSchema(
        status_code=200,
        message="Clickbait analysis task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

@router.post("/depth-analysis", response_model=ApiResponseSchema[str])
async def implement_depth_analysis():
    """Enqueue clickbait analysis for all articles in each category."""
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_depth_analysis", {})

    return ApiResponseSchema(
        status_code=200,
        message="depth analysis task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

@router.post("/ranking", response_model=ApiResponseSchema[str])
async def implement_ranking():
    """Enqueue ranking for all article collections."""
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_ranking", {})

    return ApiResponseSchema(
        status_code=200,
        message="Ranking task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

@router.post("/summarize", response_model=ApiResponseSchema[str])
async def implement_summarization():
    """Enqueue summarization for all article collections."""
    queue = get_queue('data_pipeline')
    job = await queue.add("implement_summarization", {})

    return ApiResponseSchema(
        status_code=200,
        message="Summarization task successfully enqueued.",
        data=f"Job ID: {job.id}"
    )

#this endpoint is used to view all the data that which has bee processed by the datapipeline.
async def _load_final_report(
    last_seen_id: str | None,
    service: SourceService,
    redis_client: redis_asyncio.Redis | None,
):
    page_cache_key = (
        f"{final_data_cache_key}:{last_seen_id or 'first'}"
        if final_data_cache_key
        else None
    )
    cached_sources = (
        await redis_client.get(page_cache_key)
        if redis_client and page_cache_key
        else None
    )

    if cached_sources:
        logger.info("successfully retrieved the data from cache")
        return Response(content=cached_sources, media_type="application/json")

    final_out_data: dict | None = await service.get_final_outs(last_seen_id)

    if not final_out_data:
        raise HTTPException(
            status_code=status.HTTP_204_NO_CONTENT,
            detail="Cant load the final_out_data",
        )

    serialised_responce = ApiResponseSchema(
        status_code=200,
        message="Successfully retrieved all finalied data",
        data=FinalOut(
            final_out_data=final_out_data["data"],
            last_cursor=final_out_data["last_seen_id"],
        ),
    )

    if redis_client and page_cache_key:
        await redis_client.set(page_cache_key, serialised_responce.model_dump_json())
        logger.info("successfully set the cached response for final collection page")

    return serialised_responce


@router.get("/data", response_model=ApiResponseSchema[FinalOut])
@router.get("/data/", response_model=ApiResponseSchema[FinalOut], include_in_schema=False)
async def view_initial_final_report(
    service: SourceService = Depends(get_source_service),
    redis_client: redis_asyncio.Redis | None = Depends(get_redis_client),
):
    return await _load_final_report(None, service, redis_client)


@router.get("/data/{last_seen_id}", response_model=ApiResponseSchema[FinalOut])
async def view_final_report(
    last_seen_id: str,
    service: SourceService = Depends(get_source_service),
    redis_client: redis_asyncio.Redis | None = Depends(get_redis_client),
):
    return await _load_final_report(last_seen_id, service, redis_client)

## /status for getting the live time updates about the datapipeline