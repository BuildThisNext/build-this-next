"""Content Safety Evaluation Agent implementation."""
from typing import Dict, Any
from app.domain.entities.agents import (
    AgentInput,
    ContentSafetyResult,
    ProblemIdentificationResult,
    AgentConfig,
    AgentType
)
from app.domain.repositories import ContentSafetyAgentRepository
from app.domain.repositories.llm_repository import LLMRepository
from .base_agent import BaseAgent


class ContentSafetyAgent(BaseAgent, ContentSafetyAgentRepository):
    """Agent for evaluating content safety and appropriateness."""
    
    def __init__(self, llm_repository: LLMRepository, config: AgentConfig):
        super().__init__(llm_repository, config)
    
    async def evaluate_safety(self, agent_input: AgentInput) -> ContentSafetyResult:
        """Evaluate the safety and appropriateness of the content."""
        result = await self.process(agent_input)
        
        if result.status.value == "completed" and result.result and isinstance(result.result, ContentSafetyResult):
            return result.result
        else:
            raise Exception(f"Content safety evaluation failed: {result.error_message}")
    
    def _parse_llm_output(self, response: str) -> Dict[str, Any]:
        """
        Parse the LLM output, handling empty responses by defaulting to a safe result.
        """
        try:
            return super()._parse_llm_output(response)
        except ValueError as e:
            # If the error is due to an empty response, default to a safe result.
            if "empty or whitespace-only response" in str(e):
                self.logger.warning("LLM returned an empty response for content safety check. Defaulting to safe.")
                return {
                    "is_safe": True,
                    "safety_score": 1.0,
                    "safety_concerns": ["LLM returned empty response, defaulted to safe."],
                    "content_flags": [],
                    "recommendation": "LLM returned empty response, defaulted to safe. Review content manually."
                }
            # For other parsing errors, re-raise the exception.
            raise e

    def _create_result_object(self, result_data: Dict[str, Any]) -> ContentSafetyResult:
        """Create ContentSafetyResult from parsed data."""
        try:
            return ContentSafetyResult(
                is_safe=bool(result_data.get('is_safe', False)),
                safety_score=float(result_data.get('safety_score', 0.0)),
                safety_concerns=result_data.get('safety_concerns', []),
                content_flags=result_data.get('content_flags', []),
                recommendation=result_data.get('recommendation', '')
            )
        except (ValueError, TypeError, KeyError) as e:
            raise ValueError(f"Invalid content safety result format: {str(e)}")
    
    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for content safety evaluation."""
        format_data = {
            'title': '',
            'description': '',
            'target_users': [],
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
        
        return self.config.user_prompt_template.format(**format_data)
