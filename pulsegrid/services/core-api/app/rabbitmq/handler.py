import sys
import structlog
from typing import Any
from core.logging import setup_logging

setup_logging()
logger = structlog.get_logger()

async def handle_collection_event(
    event_id: str,
    routing_key: str,
    payload: dict[str, Any],
    headers: dict[str, Any],
) -> None:
    logger.warning(
        "collection_event_received",
        event_id=event_id,
        routing_key=routing_key,
        payload=payload,
        headers=headers,
    )
    sys.stderr.write(f"[HANDLE] {event_id} {routing_key} {payload}\n")
    sys.stderr.flush()