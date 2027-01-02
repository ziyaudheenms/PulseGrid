import os
import asyncio
import structlog

from contextlib import asynccontextmanager
from fastapi import FastAPI
import redis.asyncio as redis_asyncio
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from core.logging import setup_logging
from core.config import settings
from core.queue import close_queues, init_queues
from bullmq import Worker
from tasks.scope_task_router import route_scope_task
from rabbitmq.connections import RabbitMQConnection
from rabbitmq.consumer import CoreApiCollectionConsumer
from rabbitmq.handler import handle_collection_event
from api.v1.admin import router as admin_router
from api.v1.user import router as user_router

setup_logging()
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Trying to connect with Redis")
    redis_url = os.getenv("CORE_API_REDIS_TCP_URL") or ""
    redis_password = os.getenv("CORE_API_REDIS_REST_TOKEN") or None
    redis_client = redis_asyncio.from_url(url=redis_url, password=redis_password)
    logger.info("Successfully connected with Redis")


    logger.info("Trying to connect with the RabbitMQ server")
    rabbitmq_url = os.getenv("RABBITMQ_CONNECTION_STRING") or settings.rabbitmq_url
    if not rabbitmq_url:
        raise RuntimeError("RABBITMQ_CONNECTION_STRING is not set")
    rabbitmq_broker = RabbitMQConnection(url=rabbitmq_url)
    await rabbitmq_broker.connect()
    
  
    logger.info("Successfully connected with the RabbitMQ server")

    logger.info("trying to connect with consumer object")
    consumer = CoreApiCollectionConsumer(
        conn=rabbitmq_broker,
        handler=handle_collection_event,
        redis_client= redis_client
    )
    #since our consumer has a while loop that searches for the msgs, we  cant await .start() since it will run all through the lifetime , so we are packing it in the background
    consumer_task = asyncio.create_task(
        consumer.run(),
        name="core-api-collection-consumer",
    )

    logger.info("setting all the properties in the app.state")
    app.state.redis = redis_client
    app.state.rabbitmq_broker = rabbitmq_broker
    app.state.consumer = consumer
    app.state.consumer_task = consumer_task

    logger.info("Trying to connect with the queues in the system")
    init_queues()
    app.state.scope_worker = Worker(
        "core_api",
        route_scope_task,
        {
            "connection": settings.CORE_API_TASK_REDIS_TCP_URL,
            "concurrency": 1,
        },
    )
    logger.info("Successfully integrated the queues")

    try:
        yield
  
    finally:
        await app.state.scope_worker.close()
        await close_queues()

        await consumer.stop()

        # 2. Cancel the run() loop if still active and wait for it to unwind.
        if not consumer_task.done():
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass

        # 3. Close broker and Redis clients only after in-flight handlers finish.
        try:
            await rabbitmq_broker.close()
        finally:
            await app.state.redis.close()


app = FastAPI(title='PulseGrid', description="Your one-stop solution to stay updated in a fast-pacing world—giving you a clear picture of what's happening, every 8 hours", version="1.00", lifespan=lifespan)
app.include_router(admin_router, prefix="/api/v1")
app.include_router(user_router, prefix="/api/v1")

#CORS settings
origins = [
    "http://localhost:3001",
    "http://127.0.0.1:3001",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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




@app.get('/health-check')
def start():
    return {"message": "The server is running strong: Core API"}

def main():
    print("Hello from core-api!")


if __name__ == "__main__":
    main()
