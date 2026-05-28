from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    finnhub_api_key: str = ""
    anthropic_api_key: str = ""
    supabase_url: str = ""
    supabase_key: str = ""
    redis_url: str = ""
    redis_token: str = ""
    environment: str = "development"
    allowed_origins: str = "http://localhost:3000"

    class Config:
        env_file = ".env"


settings = Settings()
