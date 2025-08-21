from pydantic_settings import BaseSettings
from typing import Dict, Any, Optional

class Settings(BaseSettings):
    EVENT_REGISTRY_API_KEY: str  # Will be loaded from environment
    
    # Firestore settings
    FIRESTORE_ARTICLE_REDUCTION_BATCH_SIZE: int = 5
    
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
    
    # LangChain General Settings
    LANGCHAIN_DEFAULT_PROVIDER: str = "openai"
    LANGCHAIN_DEFAULT_TEMPERATURE: float = 0.7
    LANGCHAIN_DEFAULT_MAX_TOKENS: int = 2000
    LANGCHAIN_ENABLE_STREAMING: bool = True
    
    class Config:
        env_file = ".env"
    
    def get_llm_provider_config(self) -> Dict[str, Dict[str, Any]]:
        """Get configuration for LLM providers."""
        return {
            "openai": {
                "api_key": self.OPENAI_API_KEY,
                "base_url": self.OPENAI_BASE_URL,
                "default_model": self.OPENAI_DEFAULT_MODEL,
                "default_embedding_model": self.OPENAI_DEFAULT_EMBEDDING_MODEL
            },
            "anthropic": {
                "api_key": self.ANTHROPIC_API_KEY,
                "default_model": self.ANTHROPIC_DEFAULT_MODEL
            },
            "ollama": {
                "base_url": self.OLLAMA_BASE_URL,
                "default_model": self.OLLAMA_DEFAULT_MODEL
            },
            "google": {
                "api_key": self.GOOGLE_API_KEY,
                "default_model": self.GOOGLE_DEFAULT_MODEL
            }
        }

settings = Settings() #type: ignore
# added "type: ignore" because variables are set in the .env file and therefore the type error does not apply
