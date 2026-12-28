import asyncio
import aio_pika
from aio_pika.abc import AbstractRobustChannel, AbstractRobustConnection


class RabbitMQConnection:
    def __init__(self, url: str) -> None:
        self._url = url
        self._connection: AbstractRobustConnection | None = None
        self._channel: AbstractRobustChannel | None = None
        self._lock = asyncio.Lock()

    async def connect(self) -> None:
        async with self._lock:
            if self._connection is None or self._connection.is_closed:
                self._connection = await aio_pika.connect_robust(self._url)

            if self._channel is None or self._channel.is_closed:
                # publisher_confirms=True ensures broker acks on publish
                self._channel = await self._connection.channel(publisher_confirms=True)

    async def channel(self) -> AbstractRobustChannel:
        if (
            self._connection is None
            or self._connection.is_closed
            or self._channel is None
            or self._channel.is_closed
        ):
            await self.connect()

        if self._channel is None:
            raise RuntimeError("RabbitMQ channel could not be initialized")
        return self._channel

    async def close(self) -> None:
        async with self._lock:
            if self._channel and not self._channel.is_closed:
                await self._channel.close()
            if self._connection and not self._connection.is_closed:
                await self._connection.close()