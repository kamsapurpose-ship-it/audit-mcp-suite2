from __future__ import annotations
from urllib.parse import quote_plus
import re, html as html_lib, httpx, feedparser
from app.config import settings

def _strip_html(text: str) -> str:
    return html_lib.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()

async def _search_news_naver(query: str, limit: int = 10, sort: str = "date") -> dict:
    if not (settings.naver_client_id and settings.naver_client_secret):
        return {"available": False, "provider": "naver", "articles": []}
    headers = {"X-Naver-Client-Id": settings.naver_client_id, "X-Naver-Client-Secret": settings.naver_client_secret}
    params = {"query": query, "display": max(1, min(limit, 100)), "sort": sort}
    async with httpx.AsyncClient(timeout=settings.news_timeout_seconds, headers=headers, follow_redirects=True) as client:
        r = await client.get(settings.naver_news_url, params=params)
        r.raise_for_status()
        data = r.json()
    items = [{"title": _strip_html(i.get("title")), "description": _strip_html(i.get("description")), "url": i.get("originallink") or i.get("link"), "published_at": i.get("pubDate"), "source": "Naver News Search"} for i in data.get("items", [])]
    return {"available": True, "provider": "naver", "articles": items}

async def _search_news_newsapi(query: str, limit: int = 10, language: str = "ko") -> dict:
    if not settings.news_api_key:
        return {"available": False, "provider": "newsapi", "articles": []}
    headers = {"X-Api-Key": settings.news_api_key}
    params = {"q": query, "pageSize": max(1, min(limit, 100)), "language": language, "sortBy": "publishedAt"}
    async with httpx.AsyncClient(timeout=settings.news_timeout_seconds, headers=headers, follow_redirects=True) as client:
        r = await client.get(f"{settings.news_api_base_url}/everything", params=params)
        r.raise_for_status()
        data = r.json()
    items = [{"title": i.get("title"), "description": i.get("description"), "url": i.get("url"), "published_at": i.get("publishedAt"), "source": (i.get("source") or {}).get("name")} for i in data.get("articles", [])]
    return {"available": True, "provider": "newsapi", "articles": items}

async def _search_google_news_rss(query: str, limit: int = 10, hl: str = "ko", gl: str = "KR", ceid: str = "KR:ko") -> dict:
    url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl={hl}&gl={gl}&ceid={ceid}"
    async with httpx.AsyncClient(timeout=settings.news_timeout_seconds, follow_redirects=True, headers={"User-Agent": settings.user_agent}) as client:
        r = await client.get(url)
        r.raise_for_status()
        feed = feedparser.parse(r.text)
    items = [{"title": e.get("title"), "description": e.get("summary"), "url": e.get("link"), "published_at": e.get("published"), "source": "Google News RSS"} for e in feed.entries[:limit]]
    return {"available": True, "provider": "google_news_rss", "articles": items}

async def search_news(query: str, limit: int = 10, language: str = "ko") -> dict:
    n = await _search_news_naver(query=query, limit=limit, sort="date")
    if n.get("available") and n.get("articles"):
        return n
    a = await _search_news_newsapi(query=query, limit=limit, language=language)
    if a.get("available") and a.get("articles"):
        return a
    return await _search_google_news_rss(query=query, limit=limit)
