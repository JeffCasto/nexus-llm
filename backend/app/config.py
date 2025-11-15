from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    postgres_url: str = "postgresql://postgres:postgres@localhost:5432/nexus"

    # LLM Endpoints
    vllm_endpoint: str = "http://localhost:8000"
    claude_api_key: str = ""
    openai_api_key: str = ""

    # Routing
    coordinator_model: str = "Qwen3-14B-GGUF"

    # Server
    host: str = "0.0.0.0"
    port: int = 8001
    environment: str = "development"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
