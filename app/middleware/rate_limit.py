from collections import defaultdict
import time

from fastapi import Request
from fastapi.responses import JSONResponse

from app.config import get_settings

settings = get_settings()
request_counts = defaultdict(int)


async def rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith(("/docs", "/openapi", "/redoc")):
        return await call_next(request)

    client_host = request.client.host if request.client else "local"
    bucket = int(time.time() // 60)
    key = (client_host, bucket)

    request_counts[key] += 1
    if request_counts[key] > settings.rate_limit_per_minute:
        return JSONResponse(status_code=429, content={"detail": "Too many requests"})

    return await call_next(request)