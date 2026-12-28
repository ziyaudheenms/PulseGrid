import json
import uuid
from typing import Any, Dict

from aio_pika import DeliveryMode, Message
from rabbitmq.connection import RabbitMQConnection
from rabbitmq.topology import declare_collections_exchange

class EventPublisher:
    def __init__(self, conn: RabbitMQConnection, exchange_name: str) -> None:
        self._conn = conn
        self._exchange_name = exchange_name
        self._declared_channel_id: int | None = None
        self._exchange = None

    async def _get_exchange(self):
        channel = await self._conn.channel()  #used to get the channel from the RabbitMQConnection class connection 
        channel_id = id(channel)

        #updating the exchange only if the channel has changed or if the exchange has not been declared yet
        if self._exchange is None or self._declared_channel_id != channel_id:
            self._exchange = await declare_collections_exchange(
                channel=channel,
                exchange_name=self._exchange_name
            )

            self._declared_channel_id = channel_id #adding the channel id so that for same channel we can avoid the re-declaration of the exchange and reuse the existing one   

        return self._exchange


    async def publish_event(
        self,
        payload: Dict[str, Any],
        routing_key: str,
        event_id: str | None = None,
        schema_version: str = "1.0",
    ) -> None:
        msg_id = event_id or str(uuid.uuid4())  #generating a unique id for the message if not provided
        exchange = await self._get_exchange()  #getting the exchange from the _get_exchange method

        msg_body = body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        message = Message(
            body=msg_body,
            content_type="application/json",
            delivery_mode=DeliveryMode.PERSISTENT,  #ensures that the message is persisted to disk and not lost in case of RabbitMQ server restarts
            message_id=msg_id,
            headers={"schema_version": schema_version},
        )

        await exchange.publish(message, routing_key=routing_key)  #publishing the message to the exchange with the provided routing key
        return msg_id  #returning the message id for reference