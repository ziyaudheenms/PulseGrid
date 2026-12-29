import asyncio
import json
import logging
import structlog
from collections.abc import Awaitable, Callable
from typing import Any
import aio_pika
from aio_pika.abc import AbstractIncomingMessage, AbstractExchange, AbstractChannel
from core.logging import setup_logging
from core.config import settings
from rabbitmq.connections import RabbitMQConnection
from rabbitmq.topology import declare_core_api_topology
import redis.asyncio as redis_asyncio
# Type alias for the async callback that receives (event_id, routing_key, payload, headers)
CollectionHandler = Callable[[str, str, dict[str, Any], dict[str, Any]], Awaitable[None]]
# Module-scoped logger so log lines show this file's module path

setup_logging()
logger = structlog.get_logger()

class CoreApiCollectionConsumer:
    MAX_HANDLER_RETRIES = 3
    def __init__(
        self,
        conn: RabbitMQConnection,
        handler: CollectionHandler,
        redis_client: redis_asyncio,
        prefetch_count: int = 10,
        max_retries: int = MAX_HANDLER_RETRIES,
        claim_ttl_seconds: int = 60,
        seen_ttl_seconds: int = 60 * 60 * 24 * 7,
        max_concurrency: int = 5
    ) -> None:
        self._conn = conn  # Shared RabbitMQ connection wrapper
        self._handler = handler  # Domain callback invoked after guards pass
        self._redis = redis_client  # Async Redis client for seen/claim keys
        # Max unacked messages held on this channel at once; ack/nack frees one slot
        self._prefetch_count = prefetch_count
        self._max_retries = max_retries
        self._claim_ttl = claim_ttl_seconds  # Auto-expiry (seconds) if a worker dies mid-flight
        self._seen_ttl = seen_ttl_seconds  # Retention window (seconds) for completed event IDs
        self._stop_event = asyncio.Event()  # One-way shutdown flag checked by run()
        self._retry_exchange: AbstractExchange | None = None  # Initialized in run() per channel
        self._max_concurrency = max_concurrency
        self._inflight_tasks: set[asyncio.Task[None]] = set()  # is used to track the tasks that are in midway.(tasks that areactually performing)

    @staticmethod
    def _retry_count(headers: dict[str, Any]) -> int:
        raw = headers.get("x-retry-count", 0)
        try:
            return max(0, int(raw))
        except (TypeError, ValueError):
            return 0

    async def run(self) -> None:
        sem = asyncio.Semaphore(self._max_concurrency)

        #the function that is used to run the task with semaphore
        async def _run_one(message: AbstractIncomingMessage) -> None:
            async with sem:
                await self._handle_message(message)
        try:

            while not self._stop_event.is_set():  # Reconnect loop until stop() is called
                channel: AbstractChannel | None = None
                try:
                    channel = await self._conn.channel()  # Open a fresh AMQP channel
                    await channel.set_qos(prefetch_count=self._prefetch_count)  # Apply prefetch cap

                    _, queue, retry_exchange = await declare_core_api_topology(channel)  # Ensure queue/DLX/bindings exist
                    self._retry_exchange = retry_exchange

                    #queue.iterator will register this conusmer with the rabbitmq so that , the broker can send msgs to this consumer as required.
                    async with queue.iterator() as queue_iter:  # Pull deliveries from the queue
                        async for message in queue_iter:
                            if self._stop_event.is_set():  # Exit promptly if shutdown started mid-stream  like if the connection.close() called amy midways
                                break
                            task = asyncio.create_task(_run_one(message))   #this will create a background task and hadles to the semaphore
                            self._inflight_tasks.add(task)  #adding the task to the current flying tasks
                            task.add_done_callback(self._inflight_tasks.discard) #once it completes removing it cleanly from thr inflight storage

                except asyncio.CancelledError:  # Task cancelled (e.g., lifespan shutdown) -> exit cleanly
                    break
                except Exception:  # Broker/channel error -> log, wait, and retry loop
                    logger.exception("Consumer loop failed; retrying in 2s")
                    await asyncio.sleep(2)
                finally:
                    #closing the current opened channel before jumping into the next iteration which created new channel 
                    if channel is not None and not channel.is_closed:
                        try:
                            await channel.close()
                        except Exception:
                            logger.exception("Failed to close AMQP channel cleanly")
        finally:
            await self._drain_inflight_tasks()

    #helpher function that which is used to complete all the inflight tasks before killing the server
    async def _drain_inflight_tasks(self, timeout: float = 15.0) -> None:
        if not self._inflight_tasks:
            return
        pending = list(self._inflight_tasks)
        try:
            await asyncio.wait_for(
                asyncio.gather(*pending, return_exceptions=True),
                timeout=timeout,   #used for waiting for a particular time period for completing the tasks before stopping
            )
        except asyncio.CancelledError:
            pass
        except TimeoutError:
            logger.warning("Timed out waiting for %d in-flight consumer tasks", len(pending))

    async def stop(self, timeout: float | None = None) -> None:
        self._stop_event.set()
        await self._drain_inflight_tasks() # Trip the stop flag; do not reuse this instance after stopping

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

             #here we have to check for the max_retry limit, if it is less than the max retries the msg will be routed to the retry queue
            retries = self._retry_count(headers)

            if retries >= self._max_retries:
                logger.exception(
                    "Handler exhausted %d retries for event_id=%s; sending to DLQ",
                    retries,
                    event_id,
                )
                await message.nack(requeue=False) #the max_retries has exceeded, so that we are dumping this msg into the dead queue
                return

            #if the retry exchange is not been set
            if self._retry_exchange is None:
                logger.error(
                    "Retry exchange not initialized for event_id=%s; sending to DLQ",
                    event_id,
                )
                await message.nack(requeue=False)
                return

            #updating the retry and appending it back to the queue
            next_retry = retries + 1
            retry_headers = {**headers, "x-retry-count": next_retry} 
            #preparing the retry message

            retry_message = aio_pika.Message(
                body=message.body,
                message_id=event_id,
                content_type=message.content_type or "application/json",
                headers=retry_headers,
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            )

            try:
                await self._retry_exchange.publish(
                    retry_message,
                    routing_key=settings.core_api_queue,
                )
            except Exception:
                logger.exception(
                    "Failed to publish retry %d for event_id=%s; requeueing original",
                    next_retry,
                    event_id,
                )
                await message.nack(requeue=True)
                return

            logger.warning(
                "Scheduled retry %d/%d for event_id=%s",
                next_retry,
                self._max_retries,
                event_id,
            )
            await message.ack()
        else:  # Handler succeeded -> record seen, release claim, then ack
            await self._redis.set(seen_key, "1", ex=self._seen_ttl)
            await self._redis.delete(claim_key)
            await message.ack()