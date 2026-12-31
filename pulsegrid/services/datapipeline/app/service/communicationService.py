import asyncio
import uuid

import structlog

from repository.sourceRepository import SourceRepository
from schema.source_schema import FinalCollectionDataForBroker
from rabbitmq.producer import EventPublisher
from core.logging import setup_logging

setup_logging()
logger = structlog.get_logger()

class CommunicationService:
    def __init__(self, repository: SourceRepository):
        self.repository = repository

    async def publish_collection_batches(
        self,
        publisher: EventPublisher,
        routing_key: str = "collection.ready.test",
        delay_seconds: float = 2.0,
    ) -> dict:
        run_id = str(uuid.uuid4())
        last_seen_id: str | None = None
        no_of_batch = 0
        data_event_ids: list[str] = []

        logger.info(
            "collection_batch_publish_started",
            run_id=run_id,
            routing_key=routing_key,
            delay_seconds=delay_seconds,
        )

        while True:
            page = await self.repository.get_final_cursor_based_detailed_outings(last_seen_id)
            if not page or not page["data"]:
                logger.info(
                    "collection_batch_page_empty",
                    run_id=run_id,
                    last_seen_id=last_seen_id,
                )
                break

            data: list[dict] = []
            for collection in page["data"]:
                validated_collection = FinalCollectionDataForBroker.model_validate(collection)
                data.append(
                    validated_collection.model_dump(
                        mode="json",
                        by_alias=True,
                        exclude_none=False,
                    )
                )

            batch_id = str(uuid.uuid4())
            next_last_seen_id = page["last_seen_id"]
            payload = {
                "run_id": run_id,
                "type": "data",
                "batch_id": batch_id,
                "last_seen_id": next_last_seen_id,
                "data": data,
            }
            event_id = await publisher.publish_event(
                routing_key=routing_key,
                payload=payload,
                schema_version="1.0",
            )
            data_event_ids.append(event_id)
            no_of_batch += 1
            logger.info(
                "collection_data_batch_published",
                run_id=run_id,
                batch_id=batch_id,
                event_id=event_id,
                batch_number=no_of_batch,
                item_count=len(data),
                last_seen_id=next_last_seen_id,
            )

            if not next_last_seen_id or next_last_seen_id == last_seen_id:
                logger.info(
                    "collection_cursor_complete",
                    run_id=run_id,
                    last_seen_id=next_last_seen_id,
                )
                break

            last_seen_id = next_last_seen_id
            await asyncio.sleep(delay_seconds)

        acknowledgment_payload = {
            "run_id": run_id,
            "type": "acknowledgment",
            "no_of_batch": no_of_batch,
        }
        acknowledgment_event_id = await publisher.publish_event(
            routing_key=routing_key,
            payload=acknowledgment_payload,
            schema_version="1.0",
        )
        logger.info(
            "collection_batch_publish_completed",
            run_id=run_id,
            no_of_batch=no_of_batch,
            acknowledgment_event_id=acknowledgment_event_id,
        )

        return {
            "run_id": run_id,
            "no_of_batch": no_of_batch,
            "data_event_ids": data_event_ids,
            "acknowledgment_event_id": acknowledgment_event_id,
        }

 