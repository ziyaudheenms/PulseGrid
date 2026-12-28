from aio_pika import ExchangeType
from aio_pika.abc import AbstractChannel , AbstractExchange



async def declare_collections_exchange(
        channel: AbstractChannel,
        exchange_name: str,
) -> AbstractExchange:
   return await channel.declare_exchange(
        name=exchange_name,  #name of the exchange we are creating
        type=ExchangeType.TOPIC,  #TOPIC is used for routing based on the pattern matching like "sensor.*" or "sensor.#" where * matches one word and # matches zero or more words
        durable=True  #TRUE helps to persist the exchange even after RabbitMQ server restarts
   )
    