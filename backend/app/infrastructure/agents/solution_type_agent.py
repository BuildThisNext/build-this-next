"""Solution Type Identification Agent implementation."""
from app.domain.entities.agents import (
    AgentInput,
    SolutionTypeResult,
    ProblemIdentificationResult,
    ProblemFieldResult,
    AgentConfig,
    AgentType
)
from app.domain.repositories import SolutionTypeAgentRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from .base_agent import BaseAgent


class SolutionTypeAgent(BaseAgent, SolutionTypeAgentRepository):
    """Agent for identifying appropriate solution types for problems."""
    
    def __init__(self, llm_factory: LLMProviderFactory, config: AgentConfig):
        super().__init__(llm_factory, config)
    
    async def identify_solution_type(self, agent_input: AgentInput) -> SolutionTypeResult:
        """Identify the most appropriate solution type for the problem."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, SolutionTypeResult):
            return result.result
        else:
            raise Exception(f"Solution type determination failed: {result.error_message}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for solution type determination."""
        format_data = {
            'title': '',
            'description': '',
            'target_users': [],
            'primary_field': '',
            'technology_stack': [],
            'functional_requirements': []
        }
        
        # Get data from previous agents
        if AgentType.PROBLEM_IDENTIFICATION in agent_input.previous_results:
            prob_result = agent_input.previous_results[AgentType.PROBLEM_IDENTIFICATION]
            if prob_result.result and isinstance(prob_result.result, ProblemIdentificationResult):
                format_data.update({
                    'title': prob_result.result.title,
                    'description': prob_result.result.description,
                    'target_users': prob_result.result.target_users,
                    'functional_requirements': prob_result.result.functional_requirements
                })
        
        if AgentType.PROBLEM_FIELD in agent_input.previous_results:
            field_result = agent_input.previous_results[AgentType.PROBLEM_FIELD]
            if field_result.result and isinstance(field_result.result, ProblemFieldResult):
                format_data.update({
                    'primary_field': field_result.result.primary_field,
                    'technology_stack': field_result.result.technology_stack
                })
        
        return self.config.user_prompt_template.format(**format_data)
       