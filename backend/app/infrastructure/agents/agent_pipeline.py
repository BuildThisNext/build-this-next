"""Agent pipeline orchestrator for sequential processing."""
import time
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
    AgentConfig
)
from app.domain.entities.news import ProblemSpace
from app.domain.repositories import AgentPipelineRepository, INewsRepository
from app.domain.repositories.llm_repository import LLMRepository
from app.core.agent_config import AgentConfigManager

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
        llm_repository: LLMRepository,
        news_repository: INewsRepository,
        config_manager: Optional[AgentConfigManager] = None
    ):
        self.llm_repository = llm_repository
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
                self.llm_repository, 
                configs[AgentType.PROBLEM_IDENTIFICATION]
            ),
            AgentType.PROBLEM_FIELD: ProblemFieldAgent(
                self.llm_repository, 
                configs[AgentType.PROBLEM_FIELD]
            ),
            AgentType.CONTENT_SAFETY: ContentSafetyAgent(
                self.llm_repository, 
                configs[AgentType.CONTENT_SAFETY]
            ),
            AgentType.VALUE_IDENTIFICATION: ValueIdentificationAgent(
                self.llm_repository, 
                configs[AgentType.VALUE_IDENTIFICATION]
            ),
            AgentType.SOLUTION_TYPE: SolutionTypeAgent(
                self.llm_repository, 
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
        pipeline_results = [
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

        # Process through each agent stage for the entire batch
        for agent_type in self.processing_order:
            agent = self.agents[agent_type]
            
            if not agent.get_config().enabled:
                self.logger.info(f"Skipping disabled agent stage: {agent_type.value}")
                continue

            self.logger.info(f"Starting agent stage: {agent_type.value} for batch {batch_id}")
            
            tasks = []
            for i, agent_input in enumerate(batch_inputs):
                # Skip processing for articles that have already failed or been halted
                if pipeline_results[i].final_status in [ProcessingStatus.FAILED, ProcessingStatus.COMPLETED]:
                    continue

                agent_input.previous_results = pipeline_results[i].agent_results
                tasks.append(agent.process(agent_input))

            if not tasks:
                self.logger.info(f"No articles to process for agent stage: {agent_type.value}")
                continue

            agent_results = await asyncio.gather(*tasks, return_exceptions=True)

            # Update pipeline_results with the results from this stage
            task_idx = 0
            for i in range(len(batch_inputs)):
                if pipeline_results[i].final_status in [ProcessingStatus.FAILED, ProcessingStatus.COMPLETED]:
                    continue
                
                result = agent_results[task_idx]
                task_idx += 1

                if isinstance(result, Exception):
                    error_msg = f"Agent {agent_type.value} failed with exception: {result}"
                    self.logger.error(error_msg, exc_info=result)
                    pipeline_results[i].final_status = ProcessingStatus.FAILED
                    continue

                pipeline_results[i].agent_results[agent_type] = result
                
                if result.status == ProcessingStatus.FAILED:
                    error_msg = f"Agent {agent_type.value} failed: {result.error_message}"
                    self.logger.error(error_msg)
                    pipeline_results[i].final_status = ProcessingStatus.FAILED
                
                # Halt processing for this article if content safety check fails
                if (agent_type == AgentType.CONTENT_SAFETY and 
                    result.result and not result.result.is_safe):
                    self.logger.warning(
                        f"Content safety check failed for article {batch_inputs[i].article.uri}. Halting pipeline for this article."
                    )
                    pipeline_results[i].final_status = ProcessingStatus.COMPLETED # Completed, but not successful overall

            # Save intermediate results to Firestore
            await self.news_repository.save_pipeline_results(pipeline_results, batch_id)
            self.logger.info(f"Completed and saved intermediate results for agent stage: {agent_type.value}")

        # Finalize status and processing time
        for result in pipeline_results:
            if result.final_status == ProcessingStatus.IN_PROGRESS:
                result.final_status = ProcessingStatus.COMPLETED
            
            total_time = sum(
                res.processing_time_ms for res in result.agent_results.values() if res.processing_time_ms
            )
            result.total_processing_time_ms = total_time

        # Save final results
        await self.news_repository.save_pipeline_results(pipeline_results, batch_id)
        
        self.logger.info(
            f"Batch processing for batch {batch_id} completed. "
            f"Successful: {sum(1 for r in pipeline_results if r.is_successful())}, "
            f"Failed or Unsafe: {sum(1 for r in pipeline_results if not r.is_successful())}"
        )
        
        return pipeline_results
    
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
