"""Agent pipeline orchestrator for sequential processing."""
import logging
from typing import List, Dict, Optional
from datetime import datetime
import asyncio

from app.domain.entities.agents import (
    AgentInput,
    PipelineResult,
    ProblemIdentificationResult,
    ProblemFieldResult,
    ContentSafetyResult,
    ValueIdentificationResult,
    SolutionTypeResult,
    ProcessingStatus,
    AgentType,
    AgentConfig,
    AgentResult
)
from app.domain.entities.news import ProblemSpace
from app.domain.repositories import AgentPipelineRepository, INewsRepository
from app.domain.repositories.llm_repository import LLMRepository, LLMProviderFactory
from app.core.agent_config import AgentConfigManager
from app.domain.entities.llm import ModelProvider

from .problem_identification_agent import ProblemIdentificationAgent
from .problem_field_agent import ProblemFieldAgent
from .content_safety_agent import ContentSafetyAgent
from .value_identification_agent import ValueIdentificationAgent
from .solution_type_agent import SolutionTypeAgent

logger = logging.getLogger(__name__)


class AgentPipeline(AgentPipelineRepository):
    """Pipeline orchestrator for sequential agent processing."""
    
    def __init__(
        self, 
        llm_factory: LLMProviderFactory,
        news_repository: INewsRepository,
        config_manager: Optional[AgentConfigManager] = None
    ):
        self.llm_factory = llm_factory
        self.news_repository = news_repository
        self.config_manager = config_manager or AgentConfigManager()
        self.logger = logging.getLogger(__name__)
        
        # Initialize agents
        self._initialize_agents()
    
    def _initialize_agents(self) -> None:
        """Initialize all agents with their configurations."""
        configs = self.config_manager.get_all_configs()
        
        self.agents = {
            AgentType.PROBLEM_IDENTIFICATION: ProblemIdentificationAgent(
                self.llm_factory, 
                configs[AgentType.PROBLEM_IDENTIFICATION]
            ),
            AgentType.PROBLEM_FIELD: ProblemFieldAgent(
                self.llm_factory, 
                configs[AgentType.PROBLEM_FIELD]
            ),
            AgentType.CONTENT_SAFETY: ContentSafetyAgent(
                self.llm_factory, 
                configs[AgentType.CONTENT_SAFETY]
            ),
            AgentType.VALUE_IDENTIFICATION: ValueIdentificationAgent(
                self.llm_factory, 
                configs[AgentType.VALUE_IDENTIFICATION]
            ),
            AgentType.SOLUTION_TYPE: SolutionTypeAgent(
                self.llm_factory, 
                configs[AgentType.SOLUTION_TYPE]
            )
        }
        
        # Define the processing order
        self.processing_order = [
            AgentType.PROBLEM_IDENTIFICATION,
            AgentType.PROBLEM_FIELD,
            AgentType.CONTENT_SAFETY,
            AgentType.VALUE_IDENTIFICATION,
            AgentType.SOLUTION_TYPE
        ]
    
    async def process_batch(self, batch_inputs: List[AgentInput]) -> List[PipelineResult]:
        """Process a batch of articles through the agent pipeline, agent by agent."""
        if not batch_inputs:
            self.logger.warning("process_batch called with empty batch_inputs.")
            return []

        batch_id = batch_inputs[0].batch_id
        self.logger.info(f"Starting batch processing for {len(batch_inputs)} articles in batch {batch_id}")
        
        # Initialize pipeline results for each article
        pipeline_results = self._initialize_pipeline_results(batch_inputs)

        # Process through each agent stage for the entire batch
        for agent_type in self.processing_order:
            await self._process_agent_stage(agent_type, batch_inputs, pipeline_results, batch_id)

        # Finalize and save results
        self._finalize_pipeline_results(pipeline_results)
        await self.news_repository.save_pipeline_results(pipeline_results, batch_id)
        
        self.logger.info(
            f"Batch processing for batch {batch_id} completed. "
            f"Successful: {sum(1 for r in pipeline_results if r.is_successful())}, "
            f"Failed or Unsafe: {sum(1 for r in pipeline_results if not r.is_successful())}"
        )
        
        return pipeline_results

    def _initialize_pipeline_results(self, batch_inputs: List[AgentInput]) -> List[PipelineResult]:
        """Initialize pipeline results for each article in the batch."""
        return [
            PipelineResult(
                batch_id=inp.batch_id,
                article_index=inp.article_index,
                article_uri=inp.article.uri,
                agent_results={},
                final_status=ProcessingStatus.IN_PROGRESS,
                total_processing_time_ms=0.0,
                created_at=datetime.now().isoformat()
            ) for inp in batch_inputs
        ]

    async def _process_agent_stage(
        self, 
        agent_type: AgentType, 
        batch_inputs: List[AgentInput], 
        pipeline_results: List[PipelineResult], 
        batch_id: str
    ) -> None:
        """Process a single agent stage for all articles in the batch."""
        agent = self.agents[agent_type]
        
        if not agent.get_config().enabled:
            self.logger.info(f"Skipping disabled agent stage: {agent_type.value}")
            return

        self.logger.info(f"Starting agent stage: {agent_type.value} for batch {batch_id}")
        
        # Create tasks for processing
        tasks = self._create_processing_tasks(agent, batch_inputs, pipeline_results)
        
        if not tasks:
            self.logger.info(f"No articles to process for agent stage: {agent_type.value}")
            return

        # Execute tasks and process results
        agent_results = await asyncio.gather(*tasks, return_exceptions=True)
        self._process_agent_results(agent_type, agent_results, batch_inputs, pipeline_results)

        # Save intermediate results
        await self.news_repository.save_pipeline_results(pipeline_results, batch_id)
        self.logger.info(f"Completed and saved intermediate results for agent stage: {agent_type.value}")

    def _create_processing_tasks(
        self, 
        agent, 
        batch_inputs: List[AgentInput], 
        pipeline_results: List[PipelineResult]
    ) -> List:
        """Create processing tasks for articles that haven't failed or completed."""
        tasks = []
        for i, agent_input in enumerate(batch_inputs):
            if pipeline_results[i].final_status in [ProcessingStatus.FAILED, ProcessingStatus.COMPLETED]:
                continue

            agent_input.previous_results = pipeline_results[i].agent_results
            tasks.append(agent.process(agent_input))
        
        return tasks

    def _process_agent_results(
        self, 
        agent_type: AgentType, 
        agent_results: List, 
        batch_inputs: List[AgentInput], 
        pipeline_results: List[PipelineResult]
    ) -> None:
        """Process results from a single agent stage."""
        task_idx = 0
        for i in range(len(batch_inputs)):
            if pipeline_results[i].final_status in [ProcessingStatus.FAILED, ProcessingStatus.COMPLETED]:
                continue
            
            result = agent_results[task_idx]
            task_idx += 1

            if self._handle_agent_result(agent_type, result, i, batch_inputs, pipeline_results):
                continue

    def _handle_agent_result(
        self, 
        agent_type: AgentType, 
        result, 
        article_index: int, 
        batch_inputs: List[AgentInput], 
        pipeline_results: List[PipelineResult]
    ) -> bool:
        """Handle a single agent result. Returns True if processing should continue to next article."""
        if isinstance(result, Exception):
            error_msg = f"Agent {agent_type.value} failed with exception: {result}"
            self.logger.error(error_msg, exc_info=result)
            pipeline_results[article_index].final_status = ProcessingStatus.FAILED
            return True

        if not isinstance(result, AgentResult):
            self.logger.error(f"Unexpected result type for agent {agent_type.value}: {type(result)}")
            pipeline_results[article_index].final_status = ProcessingStatus.FAILED
            return True

        agent_result: AgentResult = result
        pipeline_results[article_index].agent_results[agent_type] = agent_result
        
        if agent_result.status == ProcessingStatus.FAILED:
            error_msg = f"Agent {agent_type.value} failed: {agent_result.error_message}"
            self.logger.error(error_msg)
            pipeline_results[article_index].final_status = ProcessingStatus.FAILED
            return True
        
        # Check content safety
        if self._check_content_safety(agent_type, agent_result, article_index, batch_inputs, pipeline_results):
            return True

        return False

    def _check_content_safety(
        self, 
        agent_type: AgentType, 
        agent_result: AgentResult, 
        article_index: int, 
        batch_inputs: List[AgentInput], 
        pipeline_results: List[PipelineResult]
    ) -> bool:
        """Check if content safety check failed and halt processing if needed."""
        if (agent_type == AgentType.CONTENT_SAFETY and 
            agent_result.result and isinstance(agent_result.result, ContentSafetyResult) and not agent_result.result.is_safe):
            self.logger.warning(
                f"Content safety check failed for article {batch_inputs[article_index].article.uri}. "
                f"Halting pipeline for this article."
            )
            pipeline_results[article_index].final_status = ProcessingStatus.COMPLETED
            return True
        return False

    def _finalize_pipeline_results(self, pipeline_results: List[PipelineResult]) -> None:
        """Finalize pipeline results by updating status and calculating processing time."""
        for result in pipeline_results:
            if result.final_status == ProcessingStatus.IN_PROGRESS:
                result.final_status = ProcessingStatus.COMPLETED
            
            total_time = sum(
                res.processing_time_ms for res in result.agent_results.values() if res.processing_time_ms
            )
            result.total_processing_time_ms = total_time
    
    def pipeline_results_to_problem_spaces(
        self, 
        pipeline_results: List[PipelineResult]
    ) -> List[ProblemSpace]:
        """Convert successful pipeline results to ProblemSpace entities."""
        problem_spaces = []
        
        for result in pipeline_results:
            # Only process successful results that passed safety check
            if not result.is_successful() or not result.get_safety_approved():
                self.logger.info(
                    f"Skipping article {result.article_uri}: "
                    f"Success={result.is_successful()}, Safe={result.get_safety_approved()}"
                )
                continue
            
            try:
                problem_space = self._create_problem_space_from_pipeline_result(result)
                problem_spaces.append(problem_space)
                
            except Exception as e:
                self.logger.error(
                    f"Failed to create ProblemSpace from pipeline result for "
                    f"article {result.article_uri}: {str(e)}"
                )
        
        return problem_spaces
    
    def _create_problem_space_from_pipeline_result(
        self, 
        pipeline_result: PipelineResult
    ) -> ProblemSpace:
        """Create a ProblemSpace entity from a successful pipeline result."""
        agent_results = pipeline_result.agent_results
        
        # Extract results from each agent with error handling
        prob_agent_result = agent_results.get(AgentType.PROBLEM_IDENTIFICATION)
        if not prob_agent_result or not isinstance(prob_agent_result.result, ProblemIdentificationResult):
            raise ValueError("Missing or invalid ProblemIdentificationResult")
        prob_result = prob_agent_result.result
        
        field_agent_result = agent_results.get(AgentType.PROBLEM_FIELD)
        if not field_agent_result or not isinstance(field_agent_result.result, ProblemFieldResult):
            raise ValueError("Missing or invalid ProblemFieldResult")
        field_result = field_agent_result.result
        
        safety_agent_result = agent_results.get(AgentType.CONTENT_SAFETY)
        if not safety_agent_result or not isinstance(safety_agent_result.result, ContentSafetyResult):
            raise ValueError("Missing or invalid ContentSafetyResult")
        safety_result = safety_agent_result.result
        
        value_agent_result = agent_results.get(AgentType.VALUE_IDENTIFICATION)
        if not value_agent_result or not isinstance(value_agent_result.result, ValueIdentificationResult):
            raise ValueError("Missing or invalid ValueIdentificationResult")
        value_result = value_agent_result.result
        
        solution_agent_result = agent_results.get(AgentType.SOLUTION_TYPE)
        if not solution_agent_result or not isinstance(solution_agent_result.result, SolutionTypeResult):
            raise ValueError("Missing or invalid SolutionTypeResult")
        solution_result = solution_agent_result.result

        return ProblemSpace(
            # Core problem definition
            title=prob_result.title,
            description=prob_result.description,
            functional_requirements=prob_result.functional_requirements,
            target_users=prob_result.target_users,
            pain_points=prob_result.pain_points,
            
            # Field classification
            primary_field=field_result.primary_field,
            secondary_fields=field_result.secondary_fields,
            industry_tags=field_result.industry_tags,
            technology_stack=field_result.technology_stack,
            
            # Solution type
            primary_solution_type=solution_result.primary_solution_type,
            alternative_solutions=solution_result.alternative_solutions,
            technical_requirements=solution_result.technical_requirements,
            estimated_complexity=solution_result.estimated_complexity,
            
            # Value assessment
            value_score=value_result.value_score,
            market_potential=value_result.market_potential,
            implementation_complexity=value_result.implementation_complexity,
            social_impact=value_result.social_impact,
            business_viability=value_result.business_viability,
            value_reasoning=value_result.reasoning,
            
            # Safety and metadata
            safety_approved=safety_result.is_safe,
            safety_score=safety_result.safety_score,
            
            # Source tracking
            source_article_uris=[pipeline_result.article_uri],
            batch_id=pipeline_result.batch_id,
            created_at=pipeline_result.created_at
        )
    
    def get_pipeline_config(self) -> Dict[str, AgentConfig]:
        """Get configuration for all agents in the pipeline."""
        return {
            agent_type.value: agent.get_config() 
            for agent_type, agent in self.agents.items()
        }
    
    def update_agent_config(self, agent_type: str, config: AgentConfig) -> None:
        """Update configuration for a specific agent."""
        try:
            agent_type_enum = AgentType(agent_type)
            self.agents[agent_type_enum].update_config(config)
            self.config_manager.update_config(agent_type_enum, config)
            
            self.logger.info(f"Updated configuration for agent: {agent_type}")
            
        except ValueError:
            raise ValueError(f"Invalid agent type: {agent_type}")
        except KeyError:
            raise ValueError(f"Agent not found: {agent_type}")
    
    def update_agent_llm_provider(self, agent_type: str, provider: str, model: str) -> None:
        """Update LLM provider and model for a specific agent."""
        try:
            agent_type_enum = AgentType(agent_type)
            agent = self.agents[agent_type_enum]
            current_config = agent.get_config()
            
            # Convert provider string to enum
            provider_enum = self._get_provider_enum(provider)
            
            # Create new config with updated LLM settings
            updated_config = AgentConfig(
                agent_type=current_config.agent_type,
                pydantic_model=current_config.pydantic_model,
                system_prompt=current_config.system_prompt,
                user_prompt_template=current_config.user_prompt_template,
                temperature=current_config.temperature,
                max_tokens=current_config.max_tokens,
                enabled=current_config.enabled,
                retry_attempts=current_config.retry_attempts,
                timeout_seconds=current_config.timeout_seconds,
                llm_provider=provider_enum,
                llm_model=model
            )
            
            # Update the agent configuration
            self.update_agent_config(agent_type, updated_config)
            
            # Force recreation of LLM repository on next use
            agent._llm_repository = None
            
            self.logger.info(f"Updated LLM provider for agent {agent_type}: {provider}/{model}")
            
        except ValueError:
            raise ValueError(f"Invalid agent type: {agent_type}")
        except KeyError:
            raise ValueError(f"Agent not found: {agent_type}")
    
    def _get_provider_enum(self, provider_name: str) -> ModelProvider:
        """Convert provider name string to ModelProvider enum."""
        provider_map = {
            "openai": ModelProvider.OPENAI,
            "anthropic": ModelProvider.ANTHROPIC,
            "ollama": ModelProvider.OLLAMA,
            "google": ModelProvider.GOOGLE
        }
        if provider_name not in provider_map:
            raise ValueError(f"Invalid provider: {provider_name}. Supported providers: {list(provider_map.keys())}")
        return provider_map[provider_name]
