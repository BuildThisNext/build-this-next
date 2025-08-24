"""LLM repository interfaces."""
from abc import ABC, abstractmethod
from typing import List, Optional, AsyncGenerator, Any
from app.domain.entities.llm import (
    ChatMessage, 
    GenerationConfig, 
    LLMResponse, 
    EmbeddingResponse,
    PromptTemplate
)


class LLMRepository(ABC):
    """Abstract interface for Language Model operations."""
    
    @abstractmethod
    async def generate_text(
        self, 
        prompt: str, 
        config: Optional[GenerationConfig] = None
    ) -> LLMResponse:
        """Generate text from a prompt."""
        ...
    
    @abstractmethod
    async def chat(
        self, 
        messages: List[ChatMessage], 
        config: Optional[GenerationConfig] = None
    ) -> LLMResponse:
        """Generate response from chat messages."""
        ...
    
    @abstractmethod
    async def chat_with_parser(
        self, 
        messages: List[ChatMessage], 
        config: Optional[GenerationConfig],
        parser: Any  # Using Any to avoid tight coupling with langchain specifics
    ) -> Any:
        """Generate a response and parse it into a structured object."""
        ...
    
    @abstractmethod
    def stream_chat(
        self, 
        messages: List[ChatMessage], 
        config: Optional[GenerationConfig] = None
    ) -> AsyncGenerator[str, None]:
        """Stream chat response."""
        ...


class EmbeddingRepository(ABC):
    """Abstract interface for embedding operations."""
    
    @abstractmethod
    async def embed_documents(self, texts: List[str]) -> EmbeddingResponse:
        """Generate embeddings for multiple documents."""
        ...

    @abstractmethod
    async def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a single query."""
        ...


class PromptRepository(ABC):
    """Abstract interface for prompt management."""
    
    @abstractmethod
    async def get_template(self, template_id: str) -> Optional[PromptTemplate]:
        """Get a prompt template by ID."""
        ...
    
    @abstractmethod
    async def save_template(self, template_id: str, template: PromptTemplate) -> None:
        """Save a prompt template."""
        ...
    
    @abstractmethod
    async def list_templates(self) -> List[str]:
        """List all template IDs."""
        ...


class LLMProviderFactory(ABC):
    """Abstract factory for creating LLM providers."""
    
    @abstractmethod
    def create_llm(self, model_name: str, **kwargs) -> LLMRepository:
        """Create an LLM instance."""
        ...
    
    @abstractmethod
    def create_embedding(self, model_name: str, **kwargs) -> EmbeddingRepository:
        """Create an embedding instance."""
        ...
