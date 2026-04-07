# Audit MCP Suite (No Auth)

인증 없이 바로 ChatGPT Apps custom MCP endpoint로 연결할 수 있는 버전입니다.

## ChatGPT Apps 연결값
- Name: `audit-mcp-suite`
- Endpoint: `https://<your-domain>/mcp`
- Authentication: `없음`

## 주요 도구
- search_dart_filings
- search_dart_by_corp_code
- search_news
- get_stock_quote
- get_market_snapshot
- compare_stocks
- build_audit_brief
- health_check

## 필수 환경변수
- DART_API_KEY

## 선택 환경변수
- NEWS_API_KEY
- NAVER_CLIENT_ID
- NAVER_CLIENT_SECRET

## 참고
이 버전은 `/mcp` 엔드포인트에 인증이 없습니다.
공개 배포 시 URL을 아는 사람이 호출할 수 있으므로 테스트/내부용에 적합합니다.
