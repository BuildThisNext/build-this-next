"""Solution Type Identification Agent implementation."""
from typing import Dict, Any

from app.domain.entities.agents import (
    AgentInput,
    SolutionTypeResult,
    ProblemIdentificationResult,
    ProblemFieldResult,
    AgentConfig,
    AgentType
)
from app.domain.entities.news import SolutionType
from app.domain.repositories import SolutionTypeAgentRepository
from app.domain.repositories.llm_repository import LLMRepository
from .base_agent import BaseAgent


class SolutionTypeAgent(BaseAgent, SolutionTypeAgentRepository):
    """Agent for identifying appropriate solution types for problems."""
    
    def __init__(self, llm_repository: LLMRepository, config: AgentConfig):
        super().__init__(llm_repository, config)
    
    async def identify_solution_type(self, agent_input: AgentInput) -> SolutionTypeResult:
        """Identify the most appropriate solution type for the problem."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, SolutionTypeResult):
            return result.result
        else:
            raise Exception(f"Solution type identification failed: {result.error_message}")
    
    def _create_result_object(self, result_data: Dict[str, Any]) -> SolutionTypeResult:
        """Create SolutionTypeResult from parsed data."""
        try:
            # Parse primary solution type
            primary_type_str = result_data.get('primary_solution_type', 'other')
            primary_solution_type = SolutionType(primary_type_str)
            
            # Parse alternative solutions
            alternative_solutions = []
            alt_solutions_data = result_data.get('alternative_solutions', [])
            for alt_type_str in alt_solutions_data:
                try:
                    alternative_solutions.append(SolutionType(alt_type_str))
                except ValueError:
                    # Skip invalid solution types
                    continue
            
            return SolutionTypeResult(
                primary_solution_type=primary_solution_type,
                alternative_solutions=alternative_solutions,
                technical_requirements=result_data.get('technical_requirements', []),
                estimated_complexity=result_data.get('estimated_complexity', ''),
                confidence_score=float(result_data.get('confidence_score', 0.0))
            )
        except (ValueError, TypeError, KeyError) as e:
            raise ValueError(f"Invalid solution type result format: {str(e)}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for solution type identification."""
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
