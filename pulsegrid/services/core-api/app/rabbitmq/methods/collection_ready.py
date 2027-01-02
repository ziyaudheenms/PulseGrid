import structlog
import redis.asyncio as redis_asyncio
from typing import Any
from fastapi import HTTPException, status
from pydantic import TypeAdapter, ValidationError

from core.logging import setup_logging
from core.database import AsyncSessionLocal
from schema.final_collection import FinalCollectionData
from repository.communicationRepository import CommunicationRepository
from rabbitmq.helper.redis_script import check_and_maybe_trigger
from rabbitmq.helper.feed_warmup import FeedWarmUp

setup_logging()
logger = structlog.get_logger()

async def handle_db_transaction(
    event_id: str,
    routing_key: str,
    payload: dict[str, Any],
    headers: dict[str, Any],
    redis_client: redis_asyncio,
) -> None:
    logger.info(
        "Received collection_ready event",
        event_id=event_id,
        routing_key=routing_key,
        headers=headers,
    )


    db_collection_adapter = TypeAdapter(list[FinalCollectionData])
    # we have two kind of payloads to handle , one is of the data batches and other will the
    # final acknowledgement about the completion of batching process

    repo = CommunicationRepository()
    type_of_payload = payload.get("type")

    run_id = payload.get("run_id")
    batch_id = payload.get("batch_id")

    run_id = str(run_id)
    batch_id = str(batch_id)
    
    logger.info(
        "Processing collection_ready payload",
        event_id=event_id,
        payload_type=type_of_payload,
        run_id=run_id,
        batch_id=batch_id,
    )

    if type_of_payload == "data":

        #here we have to implement the addition of the payload data into the DB 
        if run_id is None or batch_id is None:
            logger.warning(
                "Collection data payload missing required fields",
                event_id=event_id,
                run_id=run_id,
                batch_id=batch_id,
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="run_id and batch_id are required for data payloads",
            )

        raw_db_data = payload.get("data")
        try:
            validated_final_collection_data : list [FinalCollectionData] = db_collection_adapter.validate_python(raw_db_data)
        except ValidationError as vr:
            logger.warning(
                "Validation failed for collection data",
                event_id=event_id,
                run_id=run_id,
                batch_id=batch_id,
                validation_error=str(vr),
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"some validation error with the collections"
            )

        logger.info(
            "Collection data validated successfully",
            event_id=event_id,
            run_id=run_id,
            batch_id=batch_id,
            collection_count=len(validated_final_collection_data),
        )

        try:
            async with AsyncSessionLocal() as session:
                result_status: bool = await repo.build_to_db(
                    session=session,
                    python_batch_list=validated_final_collection_data
                )
        except Exception:
            logger.exception(
                "Failed to open or use the database session",
                event_id=event_id,
                run_id=run_id,
                batch_id=batch_id,
                collection_count=len(validated_final_collection_data),
            )
            raise

        # if the result_status comes true , we have to perform the atomic redis operations

        if result_status:
            logger.info(
                "Collection data inserted successfully",
                event_id=event_id,
                run_id=run_id,
                batch_id=batch_id,
                collection_count=len(validated_final_collection_data),
            )
            #since the DB write has been successed, we can give the mod = 'ack' here
            try:
                should_trigger = await check_and_maybe_trigger(
                    redis=redis_client, run_id=run_id, mode="ack", value=batch_id
                )
            except Exception:
                logger.exception(
                    "Failed to update Redis acknowledgement barrier",
                    event_id=event_id,
                    run_id=run_id,
                    batch_id=batch_id,
                )
                raise

            #if the final triggger havent made and all our conditions are satified , we get should_trigger as TRUE
            if should_trigger:
                logger.info(
                    "Collection batch barrier triggered follow-ups",
                    event_id=event_id,
                    run_id=run_id,
                    batch_id=batch_id,
                )
                await FeedWarmUp(run_id=run_id, redis_client=redis_client)
            else:
                logger.info(
                    "Collection batch acknowledged; follow-ups not triggered yet",
                    event_id=event_id,
                    run_id=run_id,
                    batch_id=batch_id,
                )
        else:
            logger.error(
                "Failed to insert collection data",
                event_id=event_id,
                run_id=run_id,
                batch_id=batch_id,
                collection_count=len(validated_final_collection_data),
            )
    elif type_of_payload == 'acknowledgment':
        #this payload doesnt gets up any data but gives us that all the packs are delivered successfully.
        if run_id is None:
            logger.warning(
                "Collection acknowledgment payload missing run_id",
                event_id=event_id,
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="run_id is required for acknowledgment payloads",
            )

        try:
            no_of_batch = int(payload["no_of_batch"])
        except (KeyError, TypeError, ValueError):
            logger.warning(
                "Invalid batch acknowledgment payload",
                event_id=event_id,
                run_id=run_id,
                no_of_batch=payload.get("no_of_batch"),
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="no_of_batch must be a valid integer",
            )

        logger.info(
            "Processing collection acknowledgment",
            event_id=event_id,
            run_id=run_id,
            no_of_batch=no_of_batch,
        )
        try:
            should_trigger = await check_and_maybe_trigger(
                redis=redis_client, run_id=run_id, mode="total", value=no_of_batch
            )
        except Exception:
            logger.exception(
                "Failed to update Redis total batch barrier",
                event_id=event_id,
                run_id=run_id,
                no_of_batch=no_of_batch,
            )
            raise

        if should_trigger:
            logger.info(
                "Collection acknowledgment barrier triggered follow-ups",
                event_id=event_id,
                run_id=run_id,
                no_of_batch=no_of_batch,
            )
            await FeedWarmUp(run_id=run_id, redis_client=redis_client)
        else:
            logger.info(
                "Collection acknowledgment recorded; follow-ups not triggered yet",
                event_id=event_id,
                run_id=run_id,
                no_of_batch=no_of_batch,
            )
    else:
        logger.warning(
            "Unsupported collection_ready payload type",
            event_id=event_id,
            routing_key=routing_key,
            payload_type=type_of_payload,
            run_id=run_id,
        )

