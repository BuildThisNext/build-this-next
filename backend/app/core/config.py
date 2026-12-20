from pydantic_settings import BaseSettings
from typing import Dict, Any, List, Optional
from app.domain.entities.llm import ModelProvider

class Settings(BaseSettings):
    EVENT_REGISTRY_API_KEY: str  
    
    # CORS settings
    CORS_ALLOWED_ORIGINS: str
    CORS_ALLOWED_METHODS: str
    CORS_ALLOWED_HEADERS: str
    CORS_ALLOW_CREDENTIALS: bool
    CORS_MAX_AGE: int
    
    # Firestore settings
    FIRESTORE_ARTICLE_REDUCTION_BATCH_SIZE: int = 5
    
    # Work hours limit settings
    MAX_WORK_HOURS_LIMIT: int = 8736  # 24*7*52 = 8736 hours (1 year of continuous work)
    MATCH_RELEVANCE_THRESHOLD: float = 0.3
    
    # LangChain Provider Settings (Will be loaded from environment)
    OPENAI_API_KEY: str
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_DEFAULT_MODEL: str
    OPENAI_DEFAULT_EMBEDDING_MODEL: str
    
    ANTHROPIC_API_KEY: str
    ANTHROPIC_DEFAULT_MODEL: str
    
    OLLAMA_BASE_URL: str
    OLLAMA_DEFAULT_MODEL: str
    
    GOOGLE_API_KEY: str
    GOOGLE_DEFAULT_MODEL: str
    
    # LangChain General Settings - only these can have defaults
    LANGCHAIN_DEFAULT_PROVIDER: str = "openai"
    LANGCHAIN_DEFAULT_TEMPERATURE: float = 1
    LANGCHAIN_DEFAULT_MAX_TOKENS: int = 2000
    LANGCHAIN_ENABLE_STREAMING: bool = True
    LANGCHAIN_LOG_MODEL_OVERRIDES: List[str] = ["gpt-5-mini-2025-08-07"]
    
    # Embedding settings
    EMBEDDING_PROVIDER: str = "openai"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    class Config:
        env_file = ".env"
    
    def get_llm_provider_config(self) -> Dict[str, Dict[str, Any]]:
        """Get configuration for LLM providers - only basic params."""
        return {
            "openai": {
                "api_key": self.OPENAI_API_KEY,
                "base_url": self.OPENAI_BASE_URL,
            },
            "anthropic": {
                "api_key": self.ANTHROPIC_API_KEY,
            },
            "ollama": {
                "base_url": self.OLLAMA_BASE_URL,
            },
            "google": {
                "api_key": self.GOOGLE_API_KEY,
            }
        }
    
    def get_embedding_model(self) -> str:
        """Get the embedding model name."""
        return self.EMBEDDING_MODEL
    
    def get_embedding_provider(self) -> Optional[ModelProvider]:
        """Get the embedding provider enum."""
        if not self.EMBEDDING_PROVIDER:
            return None
        try:
            return ModelProvider(self.EMBEDDING_PROVIDER)
        except ValueError:
            return None
    
    def get_cors_config(self) -> Dict[str, Any]:
        """Get CORS configuration."""
        # Parse comma-separated strings into lists
        origins = [origin.strip() for origin in self.CORS_ALLOWED_ORIGINS.split(",")]
        methods = [method.strip() for method in self.CORS_ALLOWED_METHODS.split(",")]
        headers = [header.strip() for header in self.CORS_ALLOWED_HEADERS.split(",")] if self.CORS_ALLOWED_HEADERS != "*" else ["*"]
        
        return {
            "allow_origins": origins,
            "allow_methods": methods,
            "allow_headers": headers,
            "allow_credentials": self.CORS_ALLOW_CREDENTIALS,
            "max_age": self.CORS_MAX_AGE,
        }

settings = Settings() #type: ignore
# added "type: ignore" because variables are set in the .env file and therefore the type error does not apply
