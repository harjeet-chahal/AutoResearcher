from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AutoResearcher API"
    API_V1_STR: str = "/api/v1"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # LLM
    OPENAI_API_KEY: Optional[str] = None
    
    # Search
    TAVILY_API_KEY: Optional[str] = None
    
    # Vector DB
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENV: str = "gcp-starter"
    PINECONE_INDEX: str = "autoresearcher"

    class Config:
        env_file = ".env"

settings = Settings()
