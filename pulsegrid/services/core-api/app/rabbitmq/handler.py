from typing import Any

async def handle_collection_event(
    event_id: str,
    routing_key: str,
    payload: dict[str, Any],
    headers: dict[str, Any],
) -> None:
    # Replace with your domain handler logic.
   print(event_id)
   print(routing_key)
   print(payload)
   print(headers)