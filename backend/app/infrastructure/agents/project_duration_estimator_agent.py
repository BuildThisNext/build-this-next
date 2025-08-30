"""Project Duration Estimator Agent implementation."""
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
            'technology_stack': [],
            'primary_solution_type': '',
            'technical_requirements': [],
            'estimated_complexity': ''
        }
        
        # Get data from previous agents
        if AgentType.PROBLEM_IDENTIFICATION in agent_input.previous_results:
            prob_result = agent_input.previous_results[AgentType.PROBLEM_IDENTIFICATION]
            if prob_result.result and isinstance(prob_result.result, ProblemIdentificationResult):
                format_data.update({
                    'title': prob_result.result.title,
                    'description': prob_result.result.description,
                    'functional_requirements': prob_result.result.functional_requirements
                })
        
        if AgentType.PROBLEM_FIELD in agent_input.previous_results:
            field_result = agent_input.previous_results[AgentType.PROBLEM_FIELD]
            if field_result.result and isinstance(field_result.result, ProblemFieldResult):
                format_data.update({
                    'primary_field': field_result.result.primary_field,
                    'technology_stack': field_result.result.technology_stack
                })
        
        if AgentType.SOLUTION_TYPE in agent_input.previous_results:
            solution_result = agent_input.previous_results[AgentType.SOLUTION_TYPE]
            if solution_result.result and isinstance(solution_result.result, SolutionTypeResult):
                format_data.update({
                    'primary_solution_type': solution_result.result.primary_solution_type.value,
                    'technical_requirements': solution_result.result.technical_requirements,
                    'estimated_complexity': solution_result.result.estimated_complexity
                })
        
        return self.config.user_prompt_template.format(**format_data)
