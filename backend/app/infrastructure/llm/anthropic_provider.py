"""Anthropic LangChain provider implementation."""
from typing import List, Optional, AsyncGenerator, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage as ClientMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import SecretStr

from app.domain.entities.llm import (
    ChatMessage, 
    MessageRole, 
    GenerationConfig, 
    LLMResponse,
    ModelProvider
)
from app.domain.repositories.llm_repository import LLMRepository
from .base_llm_provider import BaseLLMProvider


class AnthropicLLMProvider(BaseLLMProvider, LLMRepository):
    """Anthropic LLM implementation using LangChain."""
    
    def __init__(
        self, 
        model_name: str = "claude-3-sonnet-20240229", 
        api_key: str = "",
        **kwargs
    ):
        super().__init__(
            provider=ModelProvider.ANTHROPIC,
            model_name=model_name,
            api_key=api_key,
            **kwargs
        )
        
        self.llm = ChatAnthropic(
            model=model_name,
            api_key=SecretStr(api_key),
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
            finish_reason=getattr(response, 'finish_reason', None)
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
            finish_reason=getattr(response, 'finish_reason', None)
        )
    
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
