#this is the gateway router that matches the incoming routes for the core-api service
import os
from typing import Annotated

from clerk_backend_api.security.types import RequestState
from fastapi import APIRouter, Depends, Request
from authentication.auth import require_auth
from core.config import settings
from core.proxy import proxy_request
from authentication.role import require_system_role

router = APIRouter(
    prefix="/core-api",
    tags=["core-api-Gateway"],
)

#we want to match the incoming routes for the core-api service and redirect them to the core-api service with its internal URL
#the url of the core-api service is available in the settings ==> settings.CORE_API_SERVICE_URL


# localhost:8000/core-api/source/ (POST) -> settings.CORE_API_SERVICE_URL + "/source/" (POST)  call the request using httpx async and return the response
# Core-api service is the core engine, therefore for all the endpoints here need admin role authentication for accessing.


#admin protected, only admins can access this endpoint
@router.api_route("/protected/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"]) #calling the api_route decorator and telling that the request can be of any GET, POST, PUT, DELETE, PATCH, OPTIONS, or HEAD method
async def core_api_route(
    request: Request,
    path: str,
    user_state: Annotated[RequestState, Depends(require_system_role("admin"))],  #this checks for whether the user requesting has this particular role or not
):
    print("entered into the router api.......(CORE-API)", path)

    url = f"{os.getenv('CORE_API_SERVICE_URL')}/api/{os.getenv('CORE_API_VERSION')}/{path}"
    
    print(url)
    #redirect the request to the core-api service through the proxy request function.
    response = await proxy_request(url, request, "core-api", user_state)
    return response



#this endpoints are available for the authenticated users (not necessarily admin role) to access the core-api service
@router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"]) #calling the api_route decorator and telling that the request can be of any GET, POST, PUT, DELETE, PATCH, OPTIONS, or HEAD method
async def core_api_route(
    request: Request,
    path: str,
    is_authenticated: Annotated[RequestState, Depends(require_auth)],  #this checks for whether the user requesting is authenticated.
):
    print("entered into the router api.......(CORE-API)", path)

    url = f"{os.getenv('CORE_API_SERVICE_URL')}/api/{os.getenv('CORE_API_VERSION')}/{path}"
    # url = f"{os.getenv('CORE_API_SERVICE_URL')}/{path}"
    
    print(url)
    #redirect the request to the core-api service through the proxy request function.
    response = await proxy_request(url, request, "core-api", is_authenticated)
    return response
