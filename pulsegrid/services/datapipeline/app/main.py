from logging import info
import os
from contextlib import asynccontextmanager


import structlog
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import redis.asyncio as redis_asyncio

from core.config import settings
from core.queue import close_queues, init_queues
from core.database import connect_to_mongo, disconnect_from_mongo
from core.logging import setup_logging
from api.v1.admin import admin
from rabbitmq.connection import RabbitMQConnection
from rabbitmq.producer import EventPublisher

setup_logging()
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()

    logger.info("Trying to connect with Redis")
    redis_url = os.getenv("DATAPIPELINE_REDIS_TCP_URL") or ""
    redis_password = os.getenv("DATAPIPELINE_REDIS_REST_TOKEN") or None
    app.state.redis = redis_asyncio.from_url(url=redis_url, password=redis_password)
    logger.info("Successfully connected with Redis")

    logger.info("Trying to connect with the queues in the system")
    init_queues()
    logger.info("Successfully integrated the queues")

    logger.info("Trying to connect with the RabbitMQ server")
    rabbitmq_url = os.getenv("RABBITMQ_CONNECTION_STRING") or settings.rabbitmq_url
    if not rabbitmq_url:
        raise RuntimeError("RABBITMQ_CONNECTION_STRING is not set")
    rabbitmq_broker = RabbitMQConnection(url=rabbitmq_url)
    await rabbitmq_broker.connect()
    app.state.rabbitmq_broker = rabbitmq_broker
    app.state.event_publisher = EventPublisher(
        conn=rabbitmq_broker,
        exchange_name=settings.collections_exchange,
    )
    logger.info("Successfully connected with the RabbitMQ server")

    try:
        yield
    finally:
        await rabbitmq_broker.close()
        logger.info("Closed RabbitMQ connection")

        await close_queues()
        logger.info("Closed queues")

        await app.state.redis.close()
        logger.info("Closed Redis connection")

        await disconnect_from_mongo()
        logger.info("Disconnected from MongoDB")

app = FastAPI(title='PulseGrid',description="Your one-stop solution to stay updated in a fast-pacing world—giving you a clear picture of what's happening, every 8 hours",version="1.00",lifespan=lifespan) #initializes the FastAPI application with the lifespan context manager that connects to and disconnects from the MongoDB database asynchronously

#this block is used to handle the validation erros 
@app.exception_handler(RequestValidationError)
async def custom_validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status_code": 422,
            "message": "Validation Error",
            "data": exc.errors()  # Contains the list of validation errors
        }
    )

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):

    origin = request.headers.get("origin")

    response = JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "message": exc.detail,
            "data": None
        }
    )

    # Manually re-attach headers so the browser doesn't block the error message
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"

    return response


app.include_router(admin.router, prefix="/api/v1")


@app.get('/health-check')
def start():
    logger.info("The server is running strong: Datapipe Line")

def main():
    print("Hello from bookmyvenue!")

if __name__ == "__main__":
    main()
