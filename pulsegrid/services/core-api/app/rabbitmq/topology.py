from aio_pika import ExchangeType
from aio_pika.abc import AbstractExchange, AbstractQueue, AbstractChannel
from core.config import settings


COLLECTION_EXCHANGE = settings.collection_exchange
CORE_API_QUEUE = settings.core_api_queue
CORE_API_BINDING_KEY = settings.core_api_binding_key
CORE_API_DLX = settings.core_api_dlx
CORE_API_DLQ = settings.core_api_dlq

RETRY_EXCHANGE = f"{CORE_API_QUEUE}.retry.ex"
RETRY_QUEUE = f"{CORE_API_QUEUE}.retry.5s"
RETRY_DLX = f"{CORE_API_QUEUE}.retry.dlx"
RETRY_TTL_MS = 5000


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

    retry_dlx = await channel.declare_exchange(
        name=RETRY_DLX,
        type=ExchangeType.DIRECT,
        durable=True,
    )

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
    await queue.bind(retry_dlx, routing_key=CORE_API_QUEUE)   #"any message arriving at retry_dlx with routing key CORE_API_QUEUE should be delivered to our main queue."


    #this is the retry queue where the consumer doesnt listen too, but the msgs receiving here stays for 5000ms and since our main queue is binded with retry dlx it will get requeued into main queue
    retry_exchange = await channel.declare_exchange(name=RETRY_EXCHANGE, type=ExchangeType.DIRECT, durable=True)
    retry_queue = await channel.declare_queue(
        name=RETRY_QUEUE,
        durable=True,
        arguments={
            "x-message-ttl": RETRY_TTL_MS,  #this handles the msg in this queue for respective time delay
            "x-dead-letter-exchange": RETRY_DLX,  #mentions the exchange where to drop when the msgs gets timed out
            "x-dead-letter-routing-key": CORE_API_QUEUE, #the binding key to be used when the msg gets timed out
        },
    )
    await retry_queue.bind(retry_exchange, routing_key=CORE_API_QUEUE)

    return exchange, queue, retry_exchange