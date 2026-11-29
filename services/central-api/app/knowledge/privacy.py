"""Scoped body/caching/privacy controls without changing other API routes."""

import asyncio
import logging
import time

from fastapi.responses import JSONResponse

PRIVATE_HEADERS = {"Cache-Control":"private, no-store", "X-Content-Type-Options":"nosniff"}
MAX_BODY_BYTES = 65536  # Existing backoffice proxy bound, also enforced here.


class KnowledgeAccessFilter(logging.Filter):
    def filter(self, record):
        # Malicious URL query parameters must not turn access logs into history.
        args = record.args
        return not (isinstance(args, tuple) and len(args) >= 3 and str(args[2]).split("?")[0] == "/knowledge/query")


class KnowledgePrivacyMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("path") != "/knowledge/query":
            return await self.app(scope,receive,send)
        scope.setdefault("state", {})["knowledge_received_at"] = time.monotonic()
        if scope.get("query_string"):
            return await JSONResponse({"detail":"URL parameters are forbidden"},status_code=422,headers=PRIVATE_HEADERS)(scope,receive,send)
        content = bytearray()
        deadline = time.monotonic() + 9
        try:
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError()
                message = await asyncio.wait_for(receive(),timeout=remaining)
                if message["type"] == "http.disconnect":
                    return
                content.extend(message.get("body",b""))
                if len(content) > MAX_BODY_BYTES:
                    return await JSONResponse({"detail":"Payload too large"},status_code=413,headers=PRIVATE_HEADERS)(scope,receive,send)
                if not message.get("more_body",False):
                    break
        except TimeoutError:
            return await JSONResponse({"detail":"Request body deadline"},status_code=422,headers=PRIVATE_HEADERS)(scope,receive,send)
        consumed = False
        async def replay():
            nonlocal consumed
            if not consumed:
                consumed = True
                return {"type":"http.request","body":bytes(content),"more_body":False}
            return await receive()
        async def private_send(message):
            if message["type"] == "http.response.start":
                headers = [(k,v) for k,v in message.get("headers",[]) if k.lower() not in {b"cache-control",b"x-content-type-options"}]
                headers.extend((k.lower().encode(),v.encode()) for k,v in PRIVATE_HEADERS.items())
                message = {**message,"headers":headers}
            await send(message)
        return await self.app(scope,replay,private_send)
