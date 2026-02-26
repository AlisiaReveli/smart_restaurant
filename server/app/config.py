from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    REDIS_URL: str = "redis://redis:6379/0"
    POSTGRES_URL: str = "postgresql://user:pass@postgres:5432/restaurant"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "user"
    POSTGRES_PASSWORD: str = "pass"
    POSTGRES_DB: str = "restaurant"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    FRONTEND_URL: str = "http://localhost:3000"
    RESTAURANT_NAME: str = "Charls"

    WORKING_MEMORY_TTL: int = 3600  # 60 minutes
    WORKING_MEMORY_MAX_TURNS: int = 10
    SIMILARITY_THRESHOLD: float = 0.6


settings = Settings()
