from typing import Any, Literal
from pydantic import BaseModel, Field

class JsonRpcRequest(BaseModel):
    jsonrpc: Literal["2.0"] = "2.0"
    id: int | str | None = None
    method: str
    params: dict[str, Any] | None = None

class JsonRpcError(BaseModel):
    code: int
    message: str
    data: Any | None = None

class JsonRpcResponse(BaseModel):
    jsonrpc: Literal["2.0"] = "2.0"
    id: int | str | None = None
    result: Any | None = None
    error: JsonRpcError | None = None

class ToolDescriptor(BaseModel):
    name: str
    description: str
    inputSchema: dict[str, Any]

class ToolResult(BaseModel):
    content: list[dict[str, Any]] = Field(default_factory=list)
    structuredContent: dict[str, Any] | None = None
    isError: bool = False
