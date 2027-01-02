from clerk_backend_api import RequestState
import httpx
from fastapi import Request, HTTPException, Response, status

from authentication.headerAuth import generate_libsodium_signature_headers


#proxy_reuest is our function that performs a proxy request to the service and gets back the results
# we can implement the api auditing here of the time taken to process the request, most requested microservice etc.

async def proxy_request(url: str, request:Request, service: str, clerkObject: RequestState | None = None) -> Response:
    body = await request.body()
    libsodium_signature_credentials = generate_libsodium_signature_headers(method=request.method , path=url)

    #stripping away the host and content-length headers host-> URL of the gateway , content-length-> length of the body
    incoming_headers = {
        key: value for key, value in request.headers.items()
        if key.lower() not in ("host", "content-length")
    }

    sec_headers = generate_libsodium_signature_headers(method=request.method, path=url)


    #Merge everything together: incoming client headers + content type + security headers
    headers = {
        **incoming_headers,
        "Content-Type": "application/json",
        **sec_headers
    }

    if clerkObject: 
        print("clerkObject.payload:", clerkObject.payload)
        headers["X-Clerk-User-Id"] = clerkObject.payload.get("sub", "")
        headers["X-Clerk-Username"] = clerkObject.payload.get("username", "")
        headers["X-Clerk-Email"] = clerkObject.payload.get("email", "")

    print(headers)
    print(request)
    #we have to perform the async requesting
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                params=request.query_params,
                content=body,
                timeout=30,
            )
            print(url)
            return Response(
                content=response.content, #this content contains our actually return
                status_code=response.status_code, #status code to acknowlegde the browser
                headers=response.headers, #headers to send back to the browser
            )

        #error handlings......
        except httpx.ConnectError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Target microservice :- {service} is currently unreachable."
            )
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Target microservice :- {service} request timed out."
            )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gateway proxy error: {str(exc)}"
            )
