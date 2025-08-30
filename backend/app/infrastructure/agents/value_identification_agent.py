"""Value Identification Agent implementation."""
from typing import Dict, Any
from app.domain.entities.agents import (
    AgentInput,
    ValueIdentificationResult,
    ProblemIdentificationResult,
    ProblemFieldResult,
    AgentConfig,
    AgentType
)
from app.domain.repositories import ValueIdentificationAgentRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from .base_agent import BaseAgent


class ValueIdentificationAgent(BaseAgent, ValueIdentificationAgentRepository):
    """Agent for assessing business and social value of identified problems."""
    
    def __init__(self, llm_factory: LLMProviderFactory, config: AgentConfig):
        super().__init__(llm_factory, config)
    
    async def assess_value(self, agent_input: AgentInput) -> ValueIdentificationResult:
        """Assess the business and social value of the problem."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, ValueIdentificationResult):
            return result.result
        else:
            raise Exception(f"Value identification failed: {result.error_message}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for value identification."""
        format_data = {
            'title': '',
            'description': '',
            'primary_field': '',
            'target_users': [],
            'functional_requirements': []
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
        """Create the ValueIdentificationResult from parsed data."""
        return ValueIdentificationResult(
            value_score=int(result_data.get('value_score', 1)),
            originality_score=int(result_data.get('originality_score', 1)),
            social_impact_score=int(result_data.get('social_impact_score', 1)),
            market_potential_score=int(result_data.get('market_potential_score', 1)),
            business_viability_score=int(result_data.get('business_viability_score', 1)),
            social_impact_reasoning=result_data.get('social_impact_reasoning', ''),
            market_potential_reasoning=result_data.get('market_potential_reasoning', ''),
            value_reasoning=result_data.get('value_reasoning', '')
        )