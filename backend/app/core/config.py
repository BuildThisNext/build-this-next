from pydantic_settings import BaseSettings
from typing import Dict, Any, Optional

class Settings(BaseSettings):
    EVENT_REGISTRY_API_KEY: str = ""  # Will be loaded from environment
    
    # Firestore settings
    FIRESTORE_ARTICLE_REDUCTION_BATCH_SIZE: int = 5
    
    # LangChain Provider Settings
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_DEFAULT_MODEL: str = "gpt-4"
    OPENAI_DEFAULT_EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_DEFAULT_MODEL: str = "claude-3-sonnet-20240229"
    
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_DEFAULT_MODEL: str = "llama2"
    
    GOOGLE_API_KEY: str = ""
    GOOGLE_DEFAULT_MODEL: str = "gemini-pro"
    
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

settings = Settings()
