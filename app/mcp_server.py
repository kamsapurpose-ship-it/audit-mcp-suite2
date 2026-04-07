from __future__ import annotations
from app.models import ToolDescriptor, ToolResult
from app.services.dart import search_dart_filings, search_dart_by_corp_code
from app.services.news import search_news
from app.services.market import get_stock_quote, get_market_snapshot, compare_stocks
from app.services.risk import build_audit_brief

TOOLS = [
    ToolDescriptor(name="search_dart_filings", description="회사명으로 OpenDART 공시 목록을 검색합니다.", inputSchema={"type": "object", "required": ["company"], "properties": {"company": {"type": "string"}, "page_count": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100}, "bgn_de": {"type": "string", "description": "YYYYMMDD"}, "end_de": {"type": "string", "description": "YYYYMMDD"}}}),
    ToolDescriptor(name="search_dart_by_corp_code", description="corp_code로 OpenDART 공시 목록을 검색합니다.", inputSchema={"type": "object", "required": ["corp_code"], "properties": {"corp_code": {"type": "string"}, "page_count": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100}, "bgn_de": {"type": "string", "description": "YYYYMMDD"}, "end_de": {"type": "string", "description": "YYYYMMDD"}}}),
    ToolDescriptor(name="search_news", description="회사/주제 관련 뉴스를 검색합니다. Naver API → NewsAPI → Google News RSS 순으로 fallback합니다.", inputSchema={"type": "object", "required": ["query"], "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 30}, "language": {"type": "string", "default": "ko"}}}),
    ToolDescriptor(name="get_stock_quote", description="단일 종목/지수의 현재 시세와 변동률을 반환합니다. 예: 005930.KS, ^KS11", inputSchema={"type": "object", "required": ["ticker"], "properties": {"ticker": {"type": "string"}}}),
    ToolDescriptor(name="get_market_snapshot", description="주요 시장 지수 스냅샷을 반환합니다.", inputSchema={"type": "object", "properties": {}}),
    ToolDescriptor(name="compare_stocks", description="여러 종목/지수의 시세를 나란히 비교합니다.", inputSchema={"type": "object", "required": ["tickers"], "properties": {"tickers": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 10}}}),
    ToolDescriptor(name="build_audit_brief", description="회사 관련 공시/뉴스/시세를 종합해 감사팀용 브리프를 생성합니다.", inputSchema={"type": "object", "required": ["company"], "properties": {"company": {"type": "string"}, "ticker": {"type": "string"}, "keywords": {"type": "array", "items": {"type": "string"}}, "page_count": {"type": "integer", "default": 10, "minimum": 1, "maximum": 50}, "news_limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 30}}}),
    ToolDescriptor(name="health_check", description="서버 상태를 확인합니다.", inputSchema={"type": "object", "properties": {}}),
]

async def handle_tool_call(name: str, arguments: dict) -> ToolResult:
    if name == "search_dart_filings":
        data = await search_dart_filings(company=arguments["company"], page_count=arguments.get("page_count", 10), bgn_de=arguments.get("bgn_de"), end_de=arguments.get("end_de"))
    elif name == "search_dart_by_corp_code":
        data = await search_dart_by_corp_code(corp_code=arguments["corp_code"], page_count=arguments.get("page_count", 10), bgn_de=arguments.get("bgn_de"), end_de=arguments.get("end_de"))
    elif name == "search_news":
        data = await search_news(query=arguments["query"], limit=arguments.get("limit", 10), language=arguments.get("language", "ko"))
    elif name == "get_stock_quote":
        data = await get_stock_quote(ticker=arguments["ticker"])
    elif name == "get_market_snapshot":
        data = await get_market_snapshot()
    elif name == "compare_stocks":
        data = await compare_stocks(tickers=arguments["tickers"])
    elif name == "build_audit_brief":
        data = await build_audit_brief(company=arguments["company"], ticker=arguments.get("ticker"), keywords=arguments.get("keywords"), page_count=arguments.get("page_count", 10), news_limit=arguments.get("news_limit", 10))
    elif name == "health_check":
        data = {"ok": True}
    else:
        return ToolResult(isError=True, content=[{"type": "text", "text": f"Unknown tool: {name}"}])
    return ToolResult(content=[{"type": "text", "text": "ok"}], structuredContent={"data": data}, isError=False)
