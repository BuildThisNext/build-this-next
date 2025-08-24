"""OpenAI LangChain provider implementation."""
import logging
from typing import List, Optional, AsyncGenerator, Any
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import HumanMessage as ClientMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import SecretStr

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

logger = logging.getLogger(__name__)


class OpenAILLMProvider(BaseLLMProvider, LLMRepository):
    """OpenAI LLM implementation using LangChain."""
    
    def __init__(
        self, 
        model_name: str = "gpt-4", 
        api_key: str = "",
        base_url: Optional[str] = None,
        **kwargs
    ):
        super().__init__(
            provider=ModelProvider.OPENAI,
            model_name=model_name,
            api_key=api_key,
            base_url=base_url,
            **kwargs
        )
        
        self.llm = ChatOpenAI(
            model=model_name,
            api_key=SecretStr(api_key) if api_key else None,
            base_url=base_url,
            max_completion_tokens=1500,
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
        bound_llm = self.llm.bind(**params)
        
        # Debug logging for request params
        request_log = {
            "model": self.model_name,
            "temperature": params.get("temperature"),
            "max_tokens": params.get("max_tokens"),
            "response_format": params.get("response_format"),
            "tool_choice": params.get("tool_choice"),
            "tools_defined": "tools" in params
        }
        logger.info(f"OpenAI API call request params: {request_log}")
        
        # Generate response
        response = await bound_llm.ainvoke([ClientMessage(content=prompt)])
        
        return LLMResponse(
            content=str(response.content),
            provider=self.provider,
            model_name=self.model_name,
            usage_metadata=self._extract_usage_metadata(response),
            finish_reason=response.response_metadata.get('finish_reason'),
            raw_response=response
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
        bound_llm = self.llm.bind(**params)

        # Debug logging for request params
        request_log = {
            "model": self.model_name,
            "temperature": params.get("temperature"),
            "max_tokens": params.get("max_tokens"),
            "response_format": params.get("response_format"),
            "tool_choice": params.get("tool_choice"),
            "tools_defined": "tools" in params
        }
        logger.info(f"OpenAI API call request params: {request_log}")
        
        # Generate response
        response = await bound_llm.ainvoke(lc_messages)
        
        return LLMResponse(
            content=str(response.content),
            provider=self.provider,
            model_name=self.model_name,
            usage_metadata=self._extract_usage_metadata(response),
            finish_reason=response.response_metadata.get('finish_reason'),
            raw_response=response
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


class OpenAIEmbeddingProvider(BaseLLMProvider, EmbeddingRepository):
    """OpenAI Embedding implementation using LangChain."""
    
    def __init__(
        self, 
        model_name: str = "text-embedding-3-small", 
        api_key: str = "",
        **kwargs
    ):
        super().__init__(
            provider=ModelProvider.OPENAI,
            model_name=model_name,
            api_key=api_key,
            **kwargs
        )
        
        self.embeddings = OpenAIEmbeddings(
            model=model_name,
            api_key=SecretStr(api_key) if api_key else None,
            **kwargs
        )
    
    
    async def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a single query."""
        
        return await self.embeddings.aembed_query(text)
    
    async def embed_documents(self, texts: List[str]) -> EmbeddingResponse:
        """Generate embeddings for multiple documents."""
        
        embeddings = await self.embeddings.aembed_documents(texts)
        
        return EmbeddingResponse(
            embeddings=embeddings,
            provider=self.provider,
            model_name=self.model_name,
            usage_metadata={"num_documents": len(texts)}
        )
