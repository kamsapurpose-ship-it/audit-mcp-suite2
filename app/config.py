from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_name: str = "Audit MCP Suite"
    log_level: str = "INFO"
    mcp_bearer_token: str | None = None
    dart_api_key: str | None = None
    dart_timeout_seconds: int = 20
    dart_base_url: str = "https://opendart.fss.or.kr/api"
    news_api_key: str | None = None
    news_api_base_url: str = "https://newsapi.org/v2"
    news_timeout_seconds: int = 20
    naver_client_id: str | None = None
    naver_client_secret: str | None = None
    naver_news_url: str = "https://openapi.naver.com/v1/search/news.json"
    default_market_indexes: str = "KOSPI:^KS11,KOSDAQ:^KQ11,S&P500:^GSPC,NASDAQ:^IXIC"
    user_agent: str = "Mozilla/5.0 (compatible; AuditMCPSuite/1.0; +https://example.com)"

settings = Settings()
