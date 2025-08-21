"""Problem Identification Agent implementation."""
from typing import Dict, Any

from app.domain.entities.agents import (
    AgentInput,
    ProblemIdentificationResult,
    AgentConfig
)
from app.domain.repositories import ProblemIdentificationAgentRepository
from app.domain.repositories.llm_repository import LLMRepository
from .base_agent import BaseAgent


class ProblemIdentificationAgent(BaseAgent, ProblemIdentificationAgentRepository):
    """Agent for identifying problems and requirements from news articles."""
    
    def __init__(self, llm_repository: LLMRepository, config: AgentConfig):
        super().__init__(llm_repository, config)
    
    async def identify_problem(self, agent_input: AgentInput) -> ProblemIdentificationResult:
        """Identify problems and requirements from the news article."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, ProblemIdentificationResult):
            return result.result
        else:
            raise Exception(f"Problem identification failed: {result.error_message}")
    
    def _create_result_object(self, result_data: Dict[str, Any]) -> ProblemIdentificationResult:
        """Create ProblemIdentificationResult from parsed data."""
        try:
            return ProblemIdentificationResult(
                title=result_data.get('title', ''),
                description=result_data.get('description', ''),
                functional_requirements=result_data.get('functional_requirements', []),
                target_users=result_data.get('target_users', []),
                pain_points=result_data.get('pain_points', []),
                confidence_score=float(result_data.get('confidence_score', 0.0))
            )
        except (ValueError, TypeError, KeyError) as e:
            raise ValueError(f"Invalid problem identification result format: {str(e)}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for problem identification."""
        format_data = {
            'title': agent_input.article.title,
            'content': agent_input.article.body,
            'url': agent_input.article.url
        }
        
        return self.config.user_prompt_template.format(**format_data)
