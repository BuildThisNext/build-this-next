"""Content Safety Evaluation Agent implementation."""

import asyncio
from typing import Dict, Any
from app.domain.entities.agents import (
    AgentInput,
    ContentSafetyResult,
    ProblemIdentificationResult,
    AgentConfig,
    AgentType,
)
from app.domain.repositories import ContentSafetyAgentRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from .base_agent import BaseAgent


class ContentSafetyAgent(BaseAgent, ContentSafetyAgentRepository):
    """Agent for evaluating content safety and appropriateness."""

    def __init__(self, llm_factory: LLMProviderFactory, config: AgentConfig):
        super().__init__(llm_factory, config)

    async def evaluate_safety(self, agent_input: AgentInput) -> ContentSafetyResult:
        """Evaluate the safety and appropriateness of the content."""
        try:
            result = await self.process(agent_input)

            if (
                result.status.value == "completed"
                and result.result
                and isinstance(result.result, ContentSafetyResult)
            ):
                return result.result
            else:
                raise Exception(
                    f"Content safety evaluation failed: {result.error_message}"
                )
        except Exception as e:
            error_message = str(e)
            if "not a chat model" in error_message:
                self.logger.error(
                    "Invalid model usage for content safety agent. Check the model and endpoint configuration."
                )
                raise ValueError(
                    "Invalid model usage. Ensure the correct endpoint is used for the specified model."
                )
            elif "rate limit" in error_message:
                self.logger.warning(
                    "Rate limit reached. Retrying with exponential backoff."
                )
                return await self._retry_with_backoff(agent_input)
            else:
                raise

    async def _retry_with_backoff(
        self, agent_input: AgentInput, retries: int = 3
    ) -> ContentSafetyResult:
        """Retry the process with exponential backoff in case of rate limit errors."""
        last_exception = None
        for attempt in range(retries):
            try:
                await asyncio.sleep(2**attempt)  # Exponential backoff
                result = await self.process(agent_input)
                if result.status.value == "completed" and isinstance(
                    result.result, ContentSafetyResult
                ):
                    return result.result
            except Exception as e:
                last_exception = e
                self.logger.warning(
                    f"Retrying content safety evaluation (attempt {attempt + 1}/{retries})."
                )
        self.logger.error("Max retries reached for content safety evaluation.")
        if last_exception:
            raise last_exception
        # Fallback: return a default ContentSafetyResult if all retries fail and no exception was raised
        return ContentSafetyResult(safety_approved=False, safety_score=0.0)

    def _parse_llm_output(self, response: str) -> Dict[str, Any]:
        """
        Parse the LLM output, handling empty responses by defaulting to a safe result.
        """
        try:
            return super()._parse_llm_output(response)
        except ValueError as e:
            # If the error is due to an empty response, default to a safe result.
            if "empty or whitespace-only response" in str(e):
                self.logger.warning(
                    "LLM returned an empty response for content safety check. Defaulting to not-safe."
                )
                return {"safety_approved": False, "safety_score": 0.0}
            # For other parsing errors, re-raise the exception.
            raise e

    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt specifically for content safety evaluation."""
        format_data = {"title": "", "description": "", "functional_requirements": []}

        # Get data from previous agents
        if AgentType.PROBLEM_IDENTIFICATION in agent_input.previous_results:
            prob_result = agent_input.previous_results[AgentType.PROBLEM_IDENTIFICATION]
            if prob_result.result and isinstance(
                prob_result.result, ProblemIdentificationResult
            ):
                format_data.update(
                    {
                        "title": prob_result.result.source_article.title,
                        "description": prob_result.result.description,
                        "functional_requirements": prob_result.result.functional_requirements,
                    }
                )

        return self.config.user_prompt_template.format(**format_data)
    
    def _create_result_object(self, result_data: Dict[str, Any]):
        """Create the ContentSafetyResult from parsed data."""
        return ContentSafetyResult(
            safety_approved=result_data.get('safety_approved', False),
            safety_score=float(result_data.get('safety_score', 0.0))
        )
