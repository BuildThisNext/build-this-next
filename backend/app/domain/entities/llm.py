"""LLM domain entities."""
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum


class ModelProvider(Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    OLLAMA = "ollama"


class MessageRole(Enum):
    """Chat message roles."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class ChatMessage:
    """Chat message entity."""
    role: MessageRole
    content: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class GenerationConfig:
    """Configuration for text generation."""
    temperature: float = 1
    max_tokens: Optional[int] = None
    top_p: float = 1.0
    top_k: Optional[int] = None
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    stop_sequences: Optional[List[str]] = None


@dataclass
class LLMResponse:
    """Response from LLM generation."""
    content: str
    provider: ModelProvider
    model_name: str
    usage_metadata: Optional[Dict[str, Any]] = None
    finish_reason: Optional[str] = None
    raw_response: Optional[Any] = None


@dataclass
class EmbeddingResponse:
    """Response from embedding generation."""
    embeddings: List[List[float]]
    provider: ModelProvider
    model_name: str
    usage_metadata: Optional[Dict[str, Any]] = None


@dataclass
class PromptTemplate:
    """Template for prompts with variables."""
    template: str
    variables: List[str]
    
    def format(self, **kwargs) -> str:
        """Format the template with provided variables."""
        return self.template.format(**kwargs)
