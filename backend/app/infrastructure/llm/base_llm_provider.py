"""Base LLM provider infrastructure."""
from typing import Dict, Any, Optional
from abc import ABC

from app.domain.entities.llm import ModelProvider, GenerationConfig


class BaseLLMProvider(ABC):
    """Base class for LLM provider implementations."""
    
    def __init__(
        self, 
        provider: ModelProvider,
        model_name: str,
        api_key: str,
        base_url: Optional[str] = None,
        **kwargs
    ):
        self.provider = provider
        self.model_name = model_name
        self.api_key = api_key
        self.base_url = base_url
        self.config = kwargs
    
    def _build_generation_params(self, config: Optional[GenerationConfig] = None) -> Dict[str, Any]:
        """Build generation parameters from config."""
        if not config:
            return {}
        
        params = {}
        
        # Common parameters
        if config.temperature is not None:
            params["temperature"] = config.temperature
        if config.max_tokens is not None:
            params["max_tokens"] = config.max_tokens
        if config.top_p is not None:
            params["top_p"] = config.top_p
        if config.stop_sequences:
            params["stop"] = config.stop_sequences
        
        # Provider-specific parameters
        if self.provider == ModelProvider.OPENAI:
            if config.frequency_penalty is not None:
                params["frequency_penalty"] = config.frequency_penalty
            if config.presence_penalty is not None:
                params["presence_penalty"] = config.presence_penalty
        
        elif self.provider == ModelProvider.ANTHROPIC:
            if config.top_k is not None:
                params["top_k"] = config.top_k
        
        return params
    
    def _extract_usage_metadata(self, response: Any) -> Dict[str, Any]:
        """Extract usage metadata from provider response."""
        metadata = {}
        
        # Try to extract common usage information
        if hasattr(response, 'usage'):
            usage = response.usage
            if hasattr(usage, 'prompt_tokens'):
                metadata['prompt_tokens'] = usage.prompt_tokens
            if hasattr(usage, 'completion_tokens'):
                metadata['completion_tokens'] = usage.completion_tokens
            if hasattr(usage, 'total_tokens'):
                metadata['total_tokens'] = usage.total_tokens
        
        return metadata
