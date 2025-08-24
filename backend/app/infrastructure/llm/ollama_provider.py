"""Ollama LangChain provider implementation."""
from typing import List, Optional, AsyncGenerator, Any
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.messages import HumanMessage as ClientMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate

from app.domain.entities.llm import (
    ChatMessage, 
    MessageRole, 
    GenerationConfig, 
    LLMResponse, 
    EmbeddingResponse,
    ModelProvider
)
from app.domain.repositories.llm_repository import LLMRepository, EmbeddingRepository
from .base_llm_provider import BaseLLMProvider


class OllamaLLMProvider(BaseLLMProvider, LLMRepository):
    """Ollama LLM implementation using LangChain."""
    
    def __init__(
        self, 
        model_name: str = "llama2", 
        base_url: str = "http://localhost:11434",
        **kwargs
    ):
        super().__init__(
            provider=ModelProvider.OLLAMA,
            model_name=model_name,
            api_key="",  # Ollama doesn't need API key
            base_url=base_url,
            **kwargs
        )
        
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            **kwargs
        )
    
    async def generate_text(
        self, 
        prompt: str, 
        config: Optional[GenerationConfig] = None
    ) -> LLMResponse:
        """Generate text from a prompt."""
        
        # Update LLM parameters
        params = self._build_generation_params(config)
        self.llm = self.llm.bind(**params)
        
        # Generate response
        response = await self.llm.ainvoke([ClientMessage(content=prompt)])
        
        return LLMResponse(
            content=str(response.content),
            provider=self.provider,
            model_name=self.model_name,
            usage_metadata=self._extract_usage_metadata(response),
            finish_reason=getattr(response, 'finish_reason', 'completed')
        )
    
    async def chat(
        self, 
        messages: List[ChatMessage], 
        config: Optional[GenerationConfig] = None
    ) -> LLMResponse:
        """Generate response from chat messages."""
        
        # Convert to LangChain messages
        lc_messages = self._convert_to_langchain_messages(messages)
        
        # Update LLM parameters
        params = self._build_generation_params(config)
        self.llm = self.llm.bind(**params)
        
        # Generate response
        response = await self.llm.ainvoke(lc_messages)
        
        return LLMResponse(
            content=str(response.content),
            provider=self.provider,
            model_name=self.model_name,
            usage_metadata=self._extract_usage_metadata(response),
            finish_reason=getattr(response, 'finish_reason', 'completed')
        )

    async def chat_with_parser(
        self, 
        messages: List[ChatMessage], 
        config: Optional[GenerationConfig],
        parser: Any
    ) -> Any:
        """Generate a response and parse it into a structured object."""
        # Convert to LangChain messages
        lc_messages = self._convert_to_langchain_messages(messages)
        prompt = ChatPromptTemplate.from_messages(lc_messages)
        
        # Update LLM parameters
        params = self._build_generation_params(config)
        bound_llm = self.llm.bind(**params)

        chain = prompt | bound_llm | parser
        
        # Generate and parse response
        parsed_response = await chain.ainvoke({})
        return parsed_response
    
    async def stream_chat(
        self, 
        messages: List[ChatMessage], 
        config: Optional[GenerationConfig] = None
    ) -> AsyncGenerator[str, None]:
        """Stream chat response."""
        
        # Convert to LangChain messages
        lc_messages = self._convert_to_langchain_messages(messages)
        
        # Update LLM parameters
        params = self._build_generation_params(config)
        self.llm = self.llm.bind(**params)
        
        # Stream response
        async for chunk in self.llm.astream(lc_messages):
            if chunk.content:
                yield str(chunk.content)
    
    def _convert_to_langchain_messages(self, messages: List[ChatMessage]):
        """Convert domain messages to LangChain messages."""
        lc_messages = []
        
        for message in messages:
            if message.role == MessageRole.SYSTEM:
                lc_messages.append(SystemMessage(content=message.content))
            elif message.role == MessageRole.USER:
                lc_messages.append(ClientMessage(content=message.content))
            elif message.role == MessageRole.ASSISTANT:
                lc_messages.append(AIMessage(content=message.content))
        
        return lc_messages


class OllamaEmbeddingProvider(BaseLLMProvider, EmbeddingRepository):
    """Ollama Embedding implementation using LangChain."""
    
    def __init__(
        self, 
        model_name: str = "nomic-embed-text", 
        base_url: str = "http://localhost:11434",
        **kwargs
    ):
        super().__init__(
            provider=ModelProvider.OLLAMA,
            model_name=model_name,
            api_key="",  # Ollama doesn't need API key
            base_url=base_url,
            **kwargs
        )
        
        self.embeddings = OllamaEmbeddings(
            model=model_name,
            base_url=base_url,
            **kwargs
        )
    
    async def embed_documents(self, texts: List[str]) -> EmbeddingResponse:
        """Generate embeddings for multiple documents."""
        
        embeddings = await self.embeddings.aembed_documents(texts)
        
        return EmbeddingResponse(
            embeddings=embeddings,
            provider=self.provider,
            model_name=self.model_name,
            usage_metadata={"num_documents": len(texts)}
        )
    
    async def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a single query."""
        
        return await self.embeddings.aembed_query(text)



