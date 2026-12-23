from contextlib import asynccontextmanager
import hmac
import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool
from ..config import Config
from ..database.main import DatabaseMain
from ..sec.main import SecMain
from ..auth.main import AuthMain
from ..api_endpoint.main import EndpointMain
from ..api_endpoint.helper import ContentRequest
from ..errors import BackendError

MAX_BODY = 16 * 1024
log = logging.getLogger("portal")

def create_app(config_loader=Config.load, database_factory=DatabaseMain):
    @asynccontextmanager
    async def lifespan(app):
        config = config_loader()
        database = database_factory(config)
        sec = SecMain(database, config.wrapping_key)
        sec.check()  # Fail closed if the vault cannot be unlocked.
        auth = AuthMain(database)
        endpoint = EndpointMain(database, auth)
        endpoint.load_routes()
        app.state.config = config
        app.state.endpoint = endpoint
        app.state.sec = sec
        yield

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        return response

    @app.exception_handler(BackendError)
    async def backend_error(request, exc):
        return JSONResponse({"success": False, "error": {"code": exc.code}}, status_code=exc.status)

    @app.get("/healthz")
    async def health():
        return {"status": "ready"}  # Startup readiness; not a continuous DB probe.

    @app.post("/api/content/{content_path}")
    async def content(content_path: str, request: Request):
        # Server-to-server only. Never put this credential in browser JS.
        supplied = request.headers.get("authorization", "")
        expected = "Bearer " + app.state.config.service_token
        if not hmac.compare_digest(supplied.encode(), expected.encode()):
            raise BackendError("UNAUTHORIZED_SERVICE", 401)
        if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
            raise BackendError("INVALID_CONTENT_TYPE", 415)
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw) + len(chunk) > MAX_BODY:
                raise BackendError("PAYLOAD_TOO_LARGE", 413)
            raw.extend(chunk)
        try:
            payload = ContentRequest.model_validate_json(bytes(raw))
        except ValidationError:
            raise BackendError("INVALID_PAYLOAD", 400) from None
        if content_path != payload.content_path:
            raise BackendError("INVALID_PATH", 400)
        try:
            data = await run_in_threadpool(app.state.endpoint.dispatch, payload, request.headers.get("sessionid"))
        except BackendError:
            raise
        except Exception:
            # Never expose DB connection strings, passwords, tokens or request contents.
            log.error("ContentLoader dispatch failed")
            raise BackendError("UNAVAILABLE", 503) from None
        return JSONResponse({"success": True, "data": jsonable_encoder(data)})

    return app

app = create_app()
