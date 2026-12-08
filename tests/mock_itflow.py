"""A minimal mock ITFlow v1 API server for end-to-end tests.

Implements just enough of the documented response contract
(https://docs.itflow.org/api) to exercise the MCP server:
- the key is read from the X-API-Key header, on reads and writes alike
- a key sent as a query parameter is refused with 401, as ITFlow does
- GET  /api/v1/{module}/{endpoint}    (read.php, and time.php for technicians;
                                       api_key_decrypt_password travels in a JSON
                                       body for the credentials module)
- POST /api/v1/{module}/{endpoint}
- standard {"success", "message", "count", "data"} envelope
"""

from __future__ import annotations

from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

VALID_KEY = "mock-itflow-key"
VALID_PWD = "mock-decrypt-pwd"

_CLIENTS = [
    {"client_id": "1", "client_name": "ACME Corp"},
    {"client_id": "2", "client_name": "Globex"},
]


def _unauthorized() -> JSONResponse:
    return JSONResponse(
        {"success": "False", "message": "Authentication failed. API key is invalid or has expired."},
        status_code=401,
    )


def _header_key(request: Request) -> str:
    return request.headers.get("X-API-Key", "")


async def _read(request: Request) -> JSONResponse:
    if _header_key(request) != VALID_KEY:
        return _unauthorized()
    if "api_key" in request.query_params:
        return _unauthorized()
    module = request.url.path.split("/")[3]
    body = await _json_body(request)
    if module == "credentials" and body.get("api_key_decrypt_password") != VALID_PWD:
        return JSONResponse({"success": "False", "message": "Decrypt password invalid."})
    if module == "clients":
        data = _CLIENTS
        name = request.query_params.get("client_name")
        if name:
            data = [c for c in data if c["client_name"] == name]
        limit = request.query_params.get("limit")
        if limit:
            data = data[: int(limit)]
        return JSONResponse({"success": "True", "message": "Success", "count": len(data), "data": data})
    return JSONResponse({"success": "True", "message": "Success", "count": 0, "data": []})


async def _json_body(request: Request) -> dict[str, Any]:
    """A GET may carry a body (ITFlow reads credentials' decrypt password there)."""
    try:
        return await request.json()
    except (ValueError, AssertionError, RuntimeError):
        return {}


async def _create(request: Request) -> JSONResponse:
    body = await _json_body(request)
    if _header_key(request) != VALID_KEY:
        return _unauthorized()
    module = request.url.path.split("/")[3]
    fn = request.url.path.split("/")[4].replace(".php", "")
    if module == "credentials" and body.get("api_key_decrypt_password") != VALID_PWD:
        return JSONResponse({"success": "False", "message": "Decrypt password invalid."})
    return JSONResponse(
        {"success": "True", "message": f"{module}/{fn} ok", "count": "1", "data": [{"insert_id": 99}]}
    )


async def _post(request: Request) -> JSONResponse:
    # any POST function that is not create (update/delete/resolve/archive)
    return await _create(request)


async def _health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


async def _endpoint(request: Request) -> JSONResponse:
    if request.method == "GET":
        return await _read(request)
    return await _create(request)


routes = [
    Route("/health", _health),
    # One route for every module endpoint, so a read and a write such as
    # tickets/close.php are both served.
    Route("/api/v1/{module}/{fn}.php", _endpoint, methods=["GET", "POST"]),
]

app = Starlette(routes=routes)
