import asyncio
import json
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aio_pika.abc import AbstractIncomingMessage

from rabbitmq.connections import RabbitMQConnection
from rabbitmq.topology import declare_core_api_topology

# Type alias for the async callback that receives (event_id, routing_key, payload, headers)
CollectionHandler = Callable[[str, str, dict[str, Any], dict[str, Any]], Awaitable[None]]
# Module-scoped logger so log lines show this file's module path
logger = logging.getLogger(__name__)


class CoreApiCollectionConsumer:
    def __init__(
        self,
        conn: RabbitMQConnection,
        handler: CollectionHandler,
        redis_client,
        prefetch_count: int = 10,
        claim_ttl_seconds: int = 60,
        seen_ttl_seconds: int = 60 * 60 * 24 * 7,
    ) -> None:
        self._conn = conn  # Shared RabbitMQ connection wrapper
        self._handler = handler  # Domain callback invoked after guards pass
        self._redis = redis_client  # Async Redis client for seen/claim keys
        # Max unacked messages held on this channel at once; ack/nack frees one slot
        self._prefetch_count = prefetch_count
        self._claim_ttl = claim_ttl_seconds  # Auto-expiry (seconds) if a worker dies mid-flight
        self._seen_ttl = seen_ttl_seconds  # Retention window (seconds) for completed event IDs
        self._stop_event = asyncio.Event()  # One-way shutdown flag checked by run()

    async def run(self) -> None:
        while not self._stop_event.is_set():  # Reconnect loop until stop() is called
            try:
                channel = await self._conn.channel()  # Open a fresh AMQP channel
                await channel.set_qos(prefetch_count=self._prefetch_count)  # Apply prefetch cap
                _, queue = await declare_core_api_topology(channel)  # Ensure queue/DLX/bindings exist

                async with queue.iterator() as queue_iter:  # Pull deliveries from the queue
                    async for message in queue_iter:
                        if self._stop_event.is_set():  # Exit promptly if shutdown started mid-stream  like if the connection.close() called amy midways
                            break
                        await self._handle_message(message)
            except asyncio.CancelledError:  # Task cancelled (e.g., lifespan shutdown) -> exit cleanly
                break
            except Exception:  # Broker/channel error -> log, wait, and retry loop
                logger.exception("Consumer loop failed; retrying in 2s")
                await asyncio.sleep(2)

    async def stop(self) -> None:
        self._stop_event.set()  # Trip the stop flag; do not reuse this instance after stopping

    async def _handle_message(self, message: AbstractIncomingMessage) -> None:
        event_id = message.message_id  # Idempotency key supplied by the publisher
        routing_key = message.routing_key or ""  # Topic key (e.g., collection.ready.*)

        if not event_id:  # Cannot deduplicate without an ID -> route to DLQ
            logger.error("Missing message_id; sending to DLQ")
            await message.nack(requeue=False)  # requeue=False sends to DLX/DLQ instead of main queue
            return

        seen_key = f"rmq:seen:{event_id}"
        if await self._redis.exists(seen_key):  # Fast path: already completed earlier
            logger.info("Duplicate event_id=%s already seen; acking", event_id)
            await message.ack()  # Tell RabbitMQ to drop this duplicate delivery
            return

        claim_key = f"rmq:claim:{event_id}"
        # Atomic lock: only one worker wins NX; EX prevents permanent lock on crash
        claimed = await self._redis.set(claim_key, "1", nx=True, ex=self._claim_ttl)  #nx=True is used to implement the atomic behaviour so that to avoid more than one worker trying to manipulate them at a same time.
        if not claimed:  # Another worker holds the claim (or just finished)
            if await self._redis.exists(seen_key):  # Double-check in case winner finished right before
                await message.ack() #since already one has taken it , we can ack and go with the next msg
            else:  # Still in flight -> requeue so it retries later
                logger.info("In-flight event_id=%s; requeueing", event_id)
                await message.nack(requeue=True)
            return

        try:
            payload = json.loads(message.body.decode("utf-8"))  # Decode UTF-8 bytes into JSON
            if not isinstance(payload, dict):  # Enforce object root so handler gets a dict
                raise ValueError("Payload must be a JSON object")
            headers = dict(message.headers or {})  # Copy AMQP headers into a plain dict
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):  # Poison message -> DLQ
            logger.exception("Invalid payload for event_id=%s; sending to DLQ", event_id)
            await self._redis.delete(claim_key)  # Release lock before nacking
            await message.nack(requeue=False)
            return

        try:
            await self._handler(event_id, routing_key, payload, headers)  # Process the event
        except Exception:  # Transient failure -> release claim and retry later
            logger.exception("Handler failed for event_id=%s; releasing claim and requeueing", event_id)
            await self._redis.delete(claim_key)
            await message.nack(requeue=True)
        else:  # Handler succeeded -> record seen, release claim, then ack
            await self._redis.set(seen_key, "1", ex=self._seen_ttl)
            await self._redis.delete(claim_key)
            await message.ack()