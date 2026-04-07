from __future__ import annotations
from app.services.dart import search_dart_filings
from app.services.news import search_news
from app.services.market import get_stock_quote

RISK_KEYWORDS = {"내부통제": 25, "전산장애": 20, "횡령": 30, "배임": 25, "불완전판매": 25, "제재": 20, "기관경고": 30, "소송": 15, "정정": 10}

def _score_text(text: str) -> tuple[int, list[str]]:
    score, matched = 0, []
    for k, w in RISK_KEYWORDS.items():
        if k in text:
            score += w
            matched.append(k)
    return score, matched

async def build_audit_brief(company: str, ticker: str | None = None, keywords: list[str] | None = None, page_count: int = 10, news_limit: int = 10) -> dict:
    keywords = keywords or []
    dart = await search_dart_filings(company=company, page_count=page_count)
    news = await search_news(query=" ".join([company] + keywords), limit=news_limit)
    quote = await get_stock_quote(ticker) if ticker else None
    text = " ".join([company] + keywords + [i.get("report_nm", "") for i in dart.get("list", [])] + [i.get("title", "") for i in news.get("articles", [])])
    score, matched = _score_text(text)
    level = "high" if score >= 60 else "medium" if score >= 30 else "low"
    return {
        "company": company,
        "ticker": ticker,
        "risk_score": score,
        "risk_level": level,
        "matched_risk_tags": matched,
        "dart_filings": dart.get("list", []),
        "news": news.get("articles", []),
        "quote": quote,
        "summary": {
            "headline": f"{company} 감사 브리프",
            "top_findings": [
                f"DART 공시 {len(dart.get('list', []))}건, 뉴스 {len(news.get('articles', []))}건 수집",
                f"탐지된 주요 리스크 태그: {', '.join(matched) if matched else '없음'}",
                f"종합 위험도: {level} ({score}점)",
            ],
            "audit_actions": [
                "최근 공시 제목과 원문을 확인해 감사/정정/소송/내부통제 관련 이벤트를 점검할 것",
                "뉴스에서 반복적으로 등장하는 리스크 키워드를 내부 점검 항목에 반영할 것",
                "위험도 medium 이상이면 감사위원회 브리프 초안을 작성할 것",
            ],
        },
    }
