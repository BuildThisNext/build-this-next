"""LLM provider factory implementation."""
from typing import Dict, Any, Optional, List

from app.domain.entities.llm import ModelProvider
from app.domain.repositories.llm_repository import (
    LLMRepository, 
    EmbeddingRepository, 
    LLMProviderFactory
)
from .openai_provider import OpenAILLMProvider, OpenAIEmbeddingProvider
from .anthropic_provider import AnthropicLLMProvider
from .ollama_provider import OllamaLLMProvider, OllamaEmbeddingProvider


class ConcreteLLMProviderFactory(LLMProviderFactory):
    """Concrete implementation of LLM provider factory."""
    
    def __init__(self, config: Dict[str, Dict[str, Any]]):
        """
        Initialize factory with provider configurations.
        
        Args:
            config: Dictionary with provider configs like:
            {
                "openai": {"api_key": "sk-...", "base_url": "..."},
                "anthropic": {"api_key": "sk-ant-..."}
            }
        """
        self.config = config
    
    def create_llm(self, model_name: str, provider: Optional[ModelProvider] = None, **kwargs) -> LLMRepository:
        """Create an LLM instance."""
        
        # Auto-detect provider from model name if not specified
        if not provider:
            provider = self._detect_provider_from_model(model_name)
        
        provider_config = self.config.get(provider.value, {})
        
        # Filter out config-specific keys that shouldn't be passed to LangChain
        filtered_config = self._filter_provider_config(provider_config)
        merged_config = {**filtered_config, **kwargs}
        
        if provider == ModelProvider.OPENAI:
            return OpenAILLMProvider(model_name=model_name, **merged_config)
        elif provider == ModelProvider.ANTHROPIC:
            return AnthropicLLMProvider(model_name=model_name, **merged_config)
        elif provider == ModelProvider.OLLAMA:
            return OllamaLLMProvider(model_name=model_name, **merged_config)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    def create_embedding(self, model_name: str, provider: Optional[ModelProvider] = None, **kwargs) -> EmbeddingRepository:
        """Create an embedding instance."""
        
        # Auto-detect provider from model name if not specified
        if not provider:
            provider = self._detect_provider_from_model(model_name)
        
        provider_config = self.config.get(provider.value, {})
        
        # Filter out config-specific keys that shouldn't be passed to LangChain
        filtered_config = self._filter_provider_config(provider_config)
        merged_config = {**filtered_config, **kwargs}
        
        if provider == ModelProvider.OPENAI:
            return OpenAIEmbeddingProvider(model_name=model_name, **merged_config)
        elif provider == ModelProvider.OLLAMA:
            return OllamaEmbeddingProvider(model_name=model_name, **merged_config)
        else:
            raise ValueError(f"Unsupported embedding provider: {provider}")
    
    def _filter_provider_config(self, provider_config: Dict[str, Any]) -> Dict[str, Any]:
        """Filter out config-specific keys that shouldn't be passed to LangChain."""
        # Keys that are for our config system, not for LangChain
        config_only_keys = {
            'default_model',
            'default_embedding_model'
        }
        
        return {
            key: value for key, value in provider_config.items()
            if key not in config_only_keys
        }
    
    def _detect_provider_from_model(self, model_name: str) -> ModelProvider:
        """Auto-detect provider from model name."""
        
        model_name_lower = model_name.lower()
        
        # OpenAI models
        if any(prefix in model_name_lower for prefix in ["gpt", "text-embedding", "text-davinci"]):
            return ModelProvider.OPENAI
        
        # Anthropic models
        if any(prefix in model_name_lower for prefix in ["claude"]):
            return ModelProvider.ANTHROPIC
        
        # Ollama models
        if any(prefix in model_name_lower for prefix in ["llama", "mistral", "phi", "qwen"]):
            return ModelProvider.OLLAMA
        
        # Google models
        if any(prefix in model_name_lower for prefix in ["gemini", "palm"]):
            return ModelProvider.GOOGLE
        
        # Default to OpenAI
        return ModelProvider.OPENAI
    
    def get_available_models(self, provider: ModelProvider) -> Dict[str, List[str]]:
        """Get available models for a provider."""
        
        models_map = {
            ModelProvider.OPENAI: {
                "llm": [
                    "gpt-5-mini-2025-08-07",
                    "gpt-5-nano-2025-08-07",
                    "omni-moderation-2024-09-26"
                ],
                "embedding": [
                    "text-embedding-3-small",
                    "text-embedding-3-large",
                    "text-embedding-ada-002"
                ]
            },
            ModelProvider.ANTHROPIC: {
                "llm": [
                    "claude-3-sonnet-20240229",
                    "claude-3-haiku-20240307",
                    "claude-3-opus-20240229"
                ],
                "embedding": []
            },
            ModelProvider.OLLAMA: {
                "llm": [
                    "llama2",
                    "llama2:13b", 
                    "llama2:70b",
                    "mistral",
                    "mistral:7b",
                    "phi",
                    "qwen:4b"
                ],
                "embedding": [
                    "nomic-embed-text"
                ]
            }
        }
        
        return models_map.get(provider, {"llm": [], "embedding": []})
