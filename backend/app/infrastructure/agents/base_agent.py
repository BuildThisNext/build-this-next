"""Base agent implementation using LangChain."""
import json
import time
import logging
from typing import Dict, Any
from app.domain.entities.agents import (
    AgentInput, 
    AgentResult, 
    ProcessingStatus, 
    AgentConfig,
    AgentType,
    ProblemFieldResult,
    ProblemIdentificationResult
)
from app.domain.repositories.llm_repository import LLMRepository
from app.domain.entities.llm import ChatMessage, MessageRole, GenerationConfig
from app.core.config import settings

logger = logging.getLogger(__name__)


class BaseAgent:
    """Base class for all LangChain-based agents."""
    
    def __init__(
        self, 
        llm_repository: LLMRepository,
        config: AgentConfig
    ):
        self.llm_repository = llm_repository
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    async def process(self, agent_input: AgentInput) -> AgentResult:
        """Process input through the agent and return result."""
        start_time = time.time()
        
        try:
            # Format prompts
            system_prompt = self.config.system_prompt
            user_prompt = self._format_user_prompt(agent_input)
            
            messages = [
                ChatMessage(role=MessageRole.SYSTEM, content=system_prompt),
                ChatMessage(role=MessageRole.USER, content=user_prompt)
            ]
            
            # Create generation config
            gen_config = GenerationConfig(
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            # Call LLM
            llm_response = await self.llm_repository.chat(messages, gen_config)
            
            # Debug logging before parsing
            self.logger.info(f"LLM Response before parsing for {self.config.agent_type.value}:")
            self.logger.info(f"  Finish Reason: {llm_response.finish_reason}")
            self.logger.info(f"  Usage: {llm_response.usage_metadata}")
            if llm_response.raw_response is not None and hasattr(llm_response.raw_response, 'dict'):
                self.logger.info(f"  Full Message: {llm_response.raw_response.dict()}")
            else:
                self.logger.info(f"  Full Message: {llm_response.raw_response}")


            # Parse and create result object
            parsed_output = self._parse_llm_output(llm_response.content)
            result_object = self._create_result_object(parsed_output)
            
            processing_time = (time.time() - start_time) * 1000
            
            self.logger.info(
                f"Successfully processed with {self.config.agent_type.value} agent in {processing_time:.2f}ms"
            )
            
            return AgentResult(
                agent_type=self.config.agent_type,
                status=ProcessingStatus.COMPLETED,
                result=result_object,
                processing_time_ms=processing_time,
                tokens_used=llm_response.usage_metadata.get('total_tokens') if llm_response.usage_metadata else None
            )
            
        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            error_msg = f"Error in {self.config.agent_type.value} agent: {str(e)}"
            
            self.logger.error(error_msg, exc_info=True)
            
            return AgentResult(
                agent_type=self.config.agent_type,
                status=ProcessingStatus.FAILED,
                error_message=error_msg,
                processing_time_ms=processing_time
            )

    def _parse_llm_output(self, response: str) -> Dict[str, Any]:
        """Parse the LLM's JSON output."""
        try:
            # Clean the response string
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.endswith("```"):
                response = response[:-3]
            
            if not response:
                raise ValueError("LLM returned an empty or whitespace-only response.")

            return json.loads(response)
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {response}", exc_info=True)
            raise ValueError(f"Invalid JSON format from LLM: {str(e)}")

    def _format_user_prompt(self, agent_input: AgentInput) -> str:
        """Format the user prompt with input data."""
        # Base formatting with article data
        format_data = {
            'title': agent_input.article.title,
            'content': agent_input.article.body,
            'url': agent_input.article.url,
            'source': agent_input.article.source.get('title', 'Unknown') if agent_input.article.source else 'Unknown'
        }
        
        # Add previous results if available
        self._add_previous_results_to_format_data(format_data, agent_input.previous_results)
        
        return self.config.user_prompt_template.format(**format_data)
    
    def _add_previous_results_to_format_data(
        self, 
        format_data: Dict[str, Any], 
        previous_results: Dict[AgentType, AgentResult]
    ) -> None:
        """Add previous agent results to format data."""
        # Add empty defaults
        format_data.update({
            'title': format_data.get('title', ''),
            'description': '',
            'functional_requirements': [],
            'target_users': [],
            'primary_field': '',
            'technology_stack': []
        })
        
        # Add data from previous results
        self._add_problem_identification_data(format_data, previous_results)
        self._add_problem_field_data(format_data, previous_results)

    def _add_problem_identification_data(
        self,
        format_data: Dict[str, Any], 
        previous_results: Dict[AgentType, AgentResult]
    ) -> None:
        """Add problem identification data to format data."""
        if AgentType.PROBLEM_IDENTIFICATION not in previous_results:
            return
        
        prob_result = previous_results[AgentType.PROBLEM_IDENTIFICATION]
        if not prob_result.result:
            return
            
        if not isinstance(prob_result.result, ProblemIdentificationResult):
            return
        
        format_data.update({
            'title': prob_result.result.title,
            'description': prob_result.result.description,
            'functional_requirements': prob_result.result.functional_requirements,
            'target_users': prob_result.result.target_users
        })

    def _add_problem_field_data(
        self,
        format_data: Dict[str, Any], 
        previous_results: Dict[AgentType, AgentResult]
    ) -> None:
        """Add problem field data to format data."""
        if AgentType.PROBLEM_FIELD not in previous_results:
            return
        
        field_result = previous_results[AgentType.PROBLEM_FIELD]
        if not field_result.result:
            return
            
        if not isinstance(field_result.result, ProblemFieldResult):
            return
        
        format_data.update({
            'primary_field': field_result.result.primary_field,
            'technology_stack': field_result.result.technology_stack
        })
    
    def _create_result_object(self, result_data: Dict[str, Any]):
        """Create the specific result object for this agent type."""
        # This method should be overridden by subclasses
        raise NotImplementedError("Subclasses must implement _create_result_object")
    
    def get_config(self) -> AgentConfig:
        """Get the current agent configuration."""
        return self.config
    
    def update_config(self, config: AgentConfig) -> None:
        """Update the agent configuration."""
        if config.agent_type != self.config.agent_type:
            raise ValueError(f"Cannot change agent type from {self.config.agent_type} to {config.agent_type}")
        self.config = config
        self.logger.info(f"Updated configuration for {self.config.agent_type.value} agent")
    
    def _log_model_parameter_adjustments(self, generation_config: GenerationConfig) -> None:
        """Log any model-specific parameter adjustments that will be applied."""
         # Check if the repository has a model_name attribute
        model_name = getattr(self.llm_repository, 'model_name', None)
        
        if model_name:
            try:
                from app.infrastructure.llm.model_config import ModelSpecificConfig
                
                model_config = ModelSpecificConfig()
                overrides = model_config.get_model_overrides(model_name)
                
                if overrides:
                    # Check temperature adjustment
                    original_temp = generation_config.temperature
                    adjusted_temp = model_config.apply_temperature_override(model_name, original_temp)
                    
                    if original_temp != adjusted_temp:
                        self.logger.info(
                            f"Model {model_name} temperature adjusted: {original_temp} -> {adjusted_temp} "
                            f"(reason: model constraint)"
                        )
                    
                    # Check max_tokens adjustment
                    if generation_config.max_tokens:
                        original_tokens = generation_config.max_tokens
                        adjusted_tokens = model_config.apply_max_tokens_override(model_name, original_tokens)
                        
                        if adjusted_tokens != original_tokens:
                            self.logger.info(
                                f"Model {model_name} max_tokens adjusted: {original_tokens} -> {adjusted_tokens} "
                                f"(reason: model limit)"
                            )
            except ImportError:
                self.logger.warning("ModelSpecificConfig not available, skipping parameter adjustments")
        else:
            try:
                self.logger.debug("Repository does not have model_name attribute, skipping parameter adjustments")
                self.logger.info(
                    f"Model {model_name}"
                    f"(reason: model limit)"
                )
            except ImportError:
                self.logger.warning("ModelSpecificConfig not available, skipping parameter adjustments")
