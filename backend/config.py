from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    NVIDIA_API_KEY: str = "nvapi-xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_MODEL: str = "meta/llama-3.1-405b-instruct"
    NVIDIA_FALLBACK_MODEL: str = "mistralai/mixtral-8x22b-instruct"

    NEWSAPI_KEY: str = ""
    ACLED_API_KEY: str = ""
    ACLED_EMAIL: str = ""
    METALS_API_KEY: str = ""

    DATABASE_URL: str = "postgresql+asyncpg://wartrader:password@localhost:5432/wartrade"
    REDIS_URL: str = "redis://localhost:6379"

    BACKEND_PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:3000"
    INGESTION_INTERVAL_SECONDS: int = 300
    SCORE_UPDATE_INTERVAL_SECONDS: int = 120
    MAX_WS_CONNECTIONS: int = 500
    API_KEY_SECRET: str = "your_admin_api_key_for_protected_routes"

    class Config:
        env_file = ".env"

settings = Settings()
