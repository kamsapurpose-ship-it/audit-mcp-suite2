from __future__ import annotations
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
from app.config import settings
from app.models import JsonRpcRequest, JsonRpcResponse, JsonRpcError
from app.mcp_server import TOOLS, handle_tool_call

app = FastAPI(title=settings.app_name)

def _check_auth(authorization: str | None) -> None:
    return

@app.get("/")
async def index():
    return {
        "name": settings.app_name,
        "transport": "jsonrpc-over-http",
        "mcp_endpoint": "/mcp",
        "health": "/healthz",
        "tool_count": len(TOOLS),
        "auth": "none",
    }

@app.get("/healthz")
async def healthz():
    return {"ok": True, "app": settings.app_name, "auth": "none"}

@app.post("/mcp")
async def mcp(request: JsonRpcRequest, authorization: str | None = Header(default=None)):
    _check_auth(authorization)
    try:
        if request.method == "initialize":
            return JsonRpcResponse(
                id=request.id,
                result={
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {
                        "name": settings.app_name,
                        "version": "0.2.2-noauth"
                    },
                    "capabilities": {
                        "tools": {}
                    }
                },
            )
        if request.method == "tools/list":
            return JsonRpcResponse(
                id=request.id,
                result={"tools": [tool.model_dump() for tool in TOOLS]},
            )
        if request.method == "tools/call":
            params = request.params or {}
            name = params.get("name")
            arguments = params.get("arguments", {})
            if not name:
                return JsonRpcResponse(
                    id=request.id,
                    error=JsonRpcError(code=-32602, message="Missing tool name"),
                )
            result = await handle_tool_call(name, arguments)
            return JsonRpcResponse(id=request.id, result=result.model_dump())

        return JsonRpcResponse(
            id=request.id,
            error=JsonRpcError(code=-32601, message=f"Method not found: {request.method}"),
        )
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content=JsonRpcResponse(
                id=request.id,
                error=JsonRpcError(code=-32000, message="Server error", data=str(exc)),
            ).model_dump(),
        )
