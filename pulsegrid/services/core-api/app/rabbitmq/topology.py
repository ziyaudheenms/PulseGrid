from aio_pika import ExchangeType
from aio_pika.abc import AbstractExchange, AbstractQueue, AbstractChannel
from core.config import settings


COLLECTION_EXCHANGE = settings.collection_exchange
CORE_API_QUEUE = settings.core_api_queue
CORE_API_BINDING_KEY = settings.core_api_binding_key
CORE_API_DLX = settings.core_api_dlx
CORE_API_DLQ = settings.core_api_dlq


async def declare_core_api_topology(
        channel: AbstractChannel
) -> tuple[AbstractExchange, AbstractQueue]:

    #declaring the exchange
    exchange = await channel.declare_exchange(
        name=COLLECTION_EXCHANGE,
        type=ExchangeType.TOPIC,
        durable=True
    )

    #configuration for dead letter exchange and dead letter queue
    dlx = await channel.declare_exchange(
        name=CORE_API_DLX,
        type=ExchangeType.DIRECT,
        durable=True,
    )

    dlq = await channel.declare_queue(name=CORE_API_DLQ, durable=True)
    await dlq.bind(dlx, routing_key=CORE_API_QUEUE)

    #here in the queue, the arguments tells where to hand off the msgs if it gets failed in the main queue , instead of  dropping them we here pass them to the dead queue
    queue = await channel.declare_queue(
        name=CORE_API_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": CORE_API_DLX,  #the exchange for the dead queue
            "x-dead-letter-routing-key": CORE_API_QUEUE, #the routing keyy
        },
    )
    await queue.bind(exchange, routing_key=CORE_API_BINDING_KEY)
    return exchange, queue