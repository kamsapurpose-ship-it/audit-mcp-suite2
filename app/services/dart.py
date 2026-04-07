from __future__ import annotations
import httpx
from app.config import settings

async def search_dart_filings(company: str, page_count: int = 10, bgn_de: str | None = None, end_de: str | None = None) -> dict:
    if not settings.dart_api_key:
        return {"warning": "DART_API_KEY is not configured.", "items": []}
    params = {"crtfc_key": settings.dart_api_key, "corp_name": company, "page_count": page_count}
    if bgn_de: params["bgn_de"] = bgn_de
    if end_de: params["end_de"] = end_de
    async with httpx.AsyncClient(timeout=settings.dart_timeout_seconds, follow_redirects=True) as client:
        r = await client.get(f"{settings.dart_base_url}/list.json", params=params)
        r.raise_for_status()
        return r.json()

async def search_dart_by_corp_code(corp_code: str, page_count: int = 10, bgn_de: str | None = None, end_de: str | None = None) -> dict:
    if not settings.dart_api_key:
        return {"warning": "DART_API_KEY is not configured.", "items": []}
    params = {"crtfc_key": settings.dart_api_key, "corp_code": corp_code, "page_count": page_count}
    if bgn_de: params["bgn_de"] = bgn_de
    if end_de: params["end_de"] = end_de
    async with httpx.AsyncClient(timeout=settings.dart_timeout_seconds, follow_redirects=True) as client:
        r = await client.get(f"{settings.dart_base_url}/list.json", params=params)
        r.raise_for_status()
        return r.json()
