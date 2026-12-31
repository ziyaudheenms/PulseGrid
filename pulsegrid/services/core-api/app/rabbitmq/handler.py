"""
This module will act like a router, which that based on the routing key redirects to the method 
that which have to perform the particular task.
"""

import sys
import structlog
from typing import Any
import redis.asyncio as redis_asyncio

from core.logging import setup_logging
from rabbitmq.methods.collection_ready import handle_db_transaction


setup_logging()
logger = structlog.get_logger()

async def handle_collection_event(
    event_id: str,
    routing_key: str,
    payload: dict[str, Any],
    headers: dict[str, Any],
    redis_client: redis_asyncio,
) -> None:
    logger.warning(
        "collection_event_received, Routing it to the respective method implementation",
        event_id=event_id,
        routing_key=routing_key,
        headers=headers,
    )

    if routing_key == "collection.ready.test":
        logger.warning(
            "got the routing key, directing it to the respective handler method.",
            event_id=event_id,
            routing_key=routing_key,
            headers=headers,
        )

        return await handle_db_transaction(
            event_id=event_id,
            routing_key=routing_key,
            redis_client=redis_client,
            payload=payload,
            headers=headers
        )
    
    