"""Problem Field Identification Agent implementation."""
from typing import Dict, Any

from app.domain.entities.agents import (
    AgentInput,
    ProblemFieldResult,
    ProblemIdentificationResult,
    AgentConfig,
    AgentType
)
from app.domain.repositories import ProblemFieldAgentRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from .base_agent import BaseAgent


class ProblemFieldAgent(BaseAgent, ProblemFieldAgentRepository):
    """Agent for identifying problem fields and technology domains."""
    
    def __init__(self, llm_factory: LLMProviderFactory, config: AgentConfig):
        super().__init__(llm_factory, config)
    
    async def identify_field(self, agent_input: AgentInput) -> ProblemFieldResult:
        """Identify the field and technology domain for the problem."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, ProblemFieldResult):
            return result.result
        else:
            raise Exception(f"Problem field identification failed: {result.error_message}")
    
    def _create_result_object(self, result_data: Dict[str, Any]) -> ProblemFieldResult:
        """Create ProblemFieldResult from parsed data."""
        try:
            return ProblemFieldResult(
                primary_field=result_data.get('primary_field', ''),
                secondary_fields=result_data.get('secondary_fields', []),
                industry_tags=result_data.get('industry_tags', []),
                technology_stack=result_data.get('technology_stack', []),
                confidence_score=float(result_data.get('confidence_score', 0.0))
            )
        except (ValueError, TypeError, KeyError) as e:
            raise ValueError(f"Invalid problem field result format: {str(e)}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for problem field identification."""
        format_data = {
            'title': '',
            'description': '',
            'functional_requirements': [],
            'target_users': []
        }
        
        # Get data from problem identification agent
        if AgentType.PROBLEM_IDENTIFICATION in agent_input.previous_results:
            prob_result = agent_input.previous_results[AgentType.PROBLEM_IDENTIFICATION]
            if prob_result.result and isinstance(prob_result.result, ProblemIdentificationResult):
                format_data.update({
                    'title': prob_result.result.title,
                    'description': prob_result.result.description,
                    'functional_requirements': prob_result.result.functional_requirements,
                    'target_users': prob_result.result.target_users
                })
        
        return self.config.user_prompt_template.format(**format_data)
