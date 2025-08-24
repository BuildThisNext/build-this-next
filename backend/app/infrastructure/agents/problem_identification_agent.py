"""Problem Identification Agent implementation."""
from typing import Dict, Any

from app.domain.entities.agents import (
    AgentInput,
    ProblemIdentificationResult,
    AgentConfig
)
from app.domain.repositories import ProblemIdentificationAgentRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from .base_agent import BaseAgent


class ProblemIdentificationAgent(BaseAgent, ProblemIdentificationAgentRepository):
    """Agent for identifying problems and requirements from news articles."""
    
    def __init__(self, llm_factory: LLMProviderFactory, config: AgentConfig):
        super().__init__(llm_factory, config)
    
    async def identify_problem(self, agent_input: AgentInput) -> ProblemIdentificationResult:
        """Identify problems and requirements from the news article."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, ProblemIdentificationResult):
            return result.result
        else:
            raise Exception(f"Problem identification failed: {result.error_message}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for problem identification."""
        return self.config.user_prompt_template.format(
            title=agent_input.article.title,
            content=agent_input.article.body,
            url=agent_input.article.url
        )
              
  