"""Project Duration Estimator Agent implementation."""
from typing import Dict, Any
from app.domain.entities.agents import (
    AgentInput,
    ProjectDurationEstimatorResult,
    ProblemIdentificationResult,
    ProblemFieldResult,
    SolutionTypeResult,
    AgentConfig,
    AgentType
)
from app.domain.repositories import ProjectDurationEstimatorAgentRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from .base_agent import BaseAgent


class ProjectDurationEstimatorAgent(BaseAgent, ProjectDurationEstimatorAgentRepository):
    """Agent for estimating project duration for different developer skill levels."""
    
    def __init__(self, llm_factory: LLMProviderFactory, config: AgentConfig):
        super().__init__(llm_factory, config)
    
    async def estimate_duration(self, agent_input: AgentInput) -> ProjectDurationEstimatorResult:
        """Estimate project duration for different developer skill levels."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, ProjectDurationEstimatorResult):
            return result.result
        else:
            raise Exception(f"Project duration estimation failed: {result.error_message}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for project duration estimation."""
        format_data = {
            'title': '',
            'description': '',
            'functional_requirements': [],
            'primary_field': '',
            'target_users': []
        }
        
        # Get data from previous agents
        if AgentType.PROBLEM_IDENTIFICATION in agent_input.previous_results:
            prob_result = agent_input.previous_results[AgentType.PROBLEM_IDENTIFICATION]
            if prob_result.result and isinstance(prob_result.result, ProblemIdentificationResult):
                format_data.update({
                    'title': prob_result.result.source_article.title,
                    'description': prob_result.result.description,
                    'functional_requirements': prob_result.result.functional_requirements
                })
        
        if AgentType.PROBLEM_FIELD in agent_input.previous_results:
            field_result = agent_input.previous_results[AgentType.PROBLEM_FIELD]
            if field_result.result and isinstance(field_result.result, ProblemFieldResult):
                format_data.update({
                    'primary_field': field_result.result.primary_field,
                    'target_users': field_result.result.target_users
                })
        
        return self.config.user_prompt_template.format(**format_data)
    
    def _create_result_object(self, result_data: Dict[str, Any]):
        """Create the ProjectDurationEstimatorResult from parsed data."""
        return ProjectDurationEstimatorResult(
            complexity_score=int(result_data.get('complexity_score', 0)),
            developer_hours=result_data.get('developer_hours', {}),
            complexity_factors=result_data.get('complexity_factors', []),
            risk_factors=result_data.get('risk_factors', [])
        )
