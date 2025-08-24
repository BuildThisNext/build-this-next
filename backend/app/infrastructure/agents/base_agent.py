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
            self.logger.info(
                f"Processing article {agent_input.article.uri} with {self.config.agent_type.value} agent"
            )
            
            # Generate the prompt for this agent
            user_prompt = self._format_user_prompt(agent_input)
            
            # Create chat messages
            messages = [
                ChatMessage(role=MessageRole.SYSTEM, content=self.config.system_prompt),
                ChatMessage(role=MessageRole.USER, content=user_prompt)
            ]
            
            # Configure generation parameters
            generation_config = GenerationConfig(
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            # Log model-specific parameter adjustments if enabled
            if settings.LANGCHAIN_LOG_MODEL_OVERRIDES:
                self._log_model_parameter_adjustments(generation_config)
            
            # Process with LLM
            llm_response = await self.llm_repository.chat(messages, generation_config)
            self.logger.debug(f"LLM response length: {len(llm_response.content)}")
            self.logger.debug(f"LLM response: {llm_response.content}")
            # Parse and validate the response
            result_data = self._parse_response(llm_response.content)
            
            # Create the specific result object
            specific_result = self._create_result_object(result_data)
            
            processing_time = (time.time() - start_time) * 1000
            
            self.logger.info(
                f"Successfully processed with {self.config.agent_type.value} agent in {processing_time:.2f}ms"
            )
            
            return AgentResult(
                agent_type=self.config.agent_type,
                status=ProcessingStatus.COMPLETED,
                result=specific_result,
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
    
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response as JSON."""
        try:
            # Try to extract JSON from the response
            response = response.strip()
            
            # Handle markdown code blocks
            if response.startswith('```json'):
                response = response[7:]
            if response.startswith('```'):
                response = response[3:]
            if response.endswith('```'):
                response = response[:-3]
            
            response = response.strip()
            
            return json.loads(response)
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {response[:200]}...")
            raise ValueError(f"Invalid JSON response from {self.config.agent_type.value} agent: {str(e)}")
    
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
            self.logger.debug("Repository does not have model_name attribute, skipping parameter adjustments")
