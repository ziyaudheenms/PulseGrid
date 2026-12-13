import os
from contextlib import asynccontextmanager


import structlog
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import redis.asyncio as redis_asyncio


from core.queue import close_queues, init_queues
from core.database import connect_to_mongo, disconnect_from_mongo
from core.logging import setup_logging
from api.v1.admin import admin

setup_logging()
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):  #lifespan is used to do any setup or initialization tasks that need to be done before the application starts serving requests, and to do any cleanup or shutdown tasks that need to be done after the application stops serving requests

    await connect_to_mongo()
    logger.info("trying to connect with redis")

    app.state.redis = redis_asyncio.from_url(url=os.getenv("DATAPIPELINE_REDIS_TCP_URL") or '', password=os.getenv("DATAPIPELINE_REDIS_REST_TOKEN") or '')
    logger.info("successfully connected with redis.......")

    logger.info("Trying to connect with the queues in the system")
    init_queues()
    logger.info("successfully intergrated the queue")

    yield

    await app.state.redis.close()
    logger.info("Detected that App has been closed, closing the initialized redis.........")
    await close_queues()
    logger.info("Detected that App has been closed, closing the initialized queues.........")

    await disconnect_from_mongo()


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
