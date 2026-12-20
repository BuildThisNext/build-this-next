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
    
    def _create_result_object(self, result_data: Dict[str, Any]):
        """Create the ProblemIdentificationResult with source article information."""
        from app.domain.entities.news import SourceArticle
        
        # Create source article object from the input article
        source_article = SourceArticle(
            article_id=self.current_agent_input.article.article_id,
            batch_id=self.current_agent_input.batch_id,
            title=self.current_agent_input.article.title,
            url=self.current_agent_input.article.url,
            source=self.current_agent_input.article.source.get('title', 'Unknown') if self.current_agent_input.article.source else 'Unknown',
            pulled_at=self.current_agent_input.article.pulled_at.isoformat(),
        )
        
        # Create the result object
        return ProblemIdentificationResult(
            description=result_data.get('description', ''),
            pain_points=result_data.get('pain_points', []),
            functional_requirements=result_data.get('functional_requirements', []),
            source_article=source_article,
        )
              
  