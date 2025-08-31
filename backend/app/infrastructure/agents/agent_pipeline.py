"""Agent pipeline orchestrator for sequential processing."""

import logging
from typing import List, Dict, Optional
from datetime import datetime


from app.domain.entities.agents import (
    AgentInput,
    PipelineResult,
    ProblemIdentificationResult,
    ProblemFieldResult,
    ContentSafetyResult,
    ValueIdentificationResult,
    SolutionTypeResult,
    ProjectDurationEstimatorResult,
    ProcessingStatus,
    AgentType,
    AgentConfig,
    AgentResult,
)
from app.domain.entities.news import (
    ProblemSpace,
    ProblemIdentification,
    ProblemField,
    ContentSafety,
    ValueIdentification,
    SolutionTypeSection,
    ProjectDurationEstimator,
)
from app.domain.repositories import AgentPipelineRepository, INewsRepository
from app.domain.repositories.llm_repository import LLMRepository, LLMProviderFactory
from app.domain.repositories.embedding_repository import EmbeddingServiceRepository
from app.core.agent_config import AgentConfigManager
from app.domain.entities.llm import ModelProvider

from .problem_identification_agent import ProblemIdentificationAgent
from .problem_field_agent import ProblemFieldAgent
from .content_safety_agent import ContentSafetyAgent
from .value_identification_agent import ValueIdentificationAgent
from .solution_type_agent import SolutionTypeAgent
from .project_duration_estimator_agent import ProjectDurationEstimatorAgent

logger = logging.getLogger(__name__)


class AgentPipeline(AgentPipelineRepository):
    """Pipeline orchestrator for sequential agent processing."""

    def __init__(
        self,
        llm_factory: LLMProviderFactory,
        news_repository: INewsRepository,
        config_manager: Optional[AgentConfigManager] = None,
        embedding_service: Optional[EmbeddingServiceRepository] = None,
    ):
        self.llm_factory = llm_factory
        self.news_repository = news_repository
        self.config_manager = config_manager or AgentConfigManager()
        self.embedding_service = embedding_service
        self.logger = logging.getLogger(__name__)

        # Initialize agents
        self._initialize_agents()

    def _initialize_agents(self) -> None:
        """Initialize all agents with their configurations."""
        configs = self.config_manager.get_all_configs()

        self.agents = {
            AgentType.PROBLEM_IDENTIFICATION: ProblemIdentificationAgent(
                self.llm_factory, configs[AgentType.PROBLEM_IDENTIFICATION]
            ),
            AgentType.PROBLEM_FIELD: ProblemFieldAgent(
                self.llm_factory, configs[AgentType.PROBLEM_FIELD]
            ),
            AgentType.CONTENT_SAFETY: ContentSafetyAgent(
                self.llm_factory, configs[AgentType.CONTENT_SAFETY]
            ),
            AgentType.VALUE_IDENTIFICATION: ValueIdentificationAgent(
                self.llm_factory, configs[AgentType.VALUE_IDENTIFICATION]
            ),
            AgentType.SOLUTION_TYPE: SolutionTypeAgent(
                self.llm_factory, configs[AgentType.SOLUTION_TYPE]
            ),
            AgentType.PROJECT_DURATION_ESTIMATOR: ProjectDurationEstimatorAgent(
                self.llm_factory, configs[AgentType.PROJECT_DURATION_ESTIMATOR]
            ),
        }

        # Define the processing order
        self.processing_order = [
            AgentType.PROBLEM_IDENTIFICATION,
            AgentType.PROBLEM_FIELD,
            AgentType.CONTENT_SAFETY,
            AgentType.VALUE_IDENTIFICATION,
            AgentType.SOLUTION_TYPE,
            AgentType.PROJECT_DURATION_ESTIMATOR,
        ]

    async def process_article(
        self, agent_input: AgentInput
    ) -> Optional[PipelineResult]:
        """Process a single article through the agent pipeline."""
        self.logger.info(
            f"Starting pipeline processing for article {agent_input.article.uri}"
        )

        pipeline_result = self._initialize_pipeline_result(agent_input)

        for agent_type in self.processing_order:
            if pipeline_result.final_status != ProcessingStatus.IN_PROGRESS:
                break  # Stop if the article processing has already failed or been halted
            await self._process_agent_stage_for_article(
                agent_type, agent_input, pipeline_result
            )

        # Generate embeddings if pipeline was successful and embedding service is available
        if (pipeline_result.final_status == ProcessingStatus.IN_PROGRESS and 
            self.embedding_service is not None):
            await self._generate_embeddings_for_pipeline_result(pipeline_result)

        self._finalize_pipeline_result(pipeline_result)
        await self.news_repository.save_pipeline_results(
            pipeline_result, agent_input.article.article_id
        )

        self.logger.info(
            f"Pipeline processing for article {agent_input.article.uri} completed with status: {pipeline_result.final_status.value}"
        )
        return pipeline_result

    def _initialize_pipeline_result(self, agent_input: AgentInput) -> PipelineResult:
        """Initialize a pipeline result for a single article."""
        return PipelineResult(
            batch_id=agent_input.batch_id,
            article_index=agent_input.article_index,
            article_uri=agent_input.article.uri,
            article_id=agent_input.article.article_id,
            agent_results={},
            final_status=ProcessingStatus.IN_PROGRESS,
            total_processing_time_ms=0.0,
            created_at=datetime.now().isoformat(),
        )

    async def _process_agent_stage_for_article(
        self,
        agent_type: AgentType,
        agent_input: AgentInput,
        pipeline_result: PipelineResult,
    ) -> None:
        """Process a single agent stage for a single article."""
        agent = self.agents[agent_type]

        if not agent.get_config().enabled:
            self.logger.info(f"Skipping disabled agent stage: {agent_type.value}")
            return

        self.logger.info(
            f"Starting agent stage: {agent_type.value} for article {agent_input.article.article_id}"
        )

        agent_input.previous_results = pipeline_result.agent_results

        try:
            agent_result = await agent.process(agent_input)
            self._handle_agent_result(agent_type, agent_result, pipeline_result)
        except Exception as e:
            self._handle_agent_result(agent_type, e, pipeline_result)

        # Save intermediate results
        await self.news_repository.save_pipeline_results(
            pipeline_result, agent_input.article.article_id
        )
        self.logger.info(
            f"Completed and saved intermediate results for agent stage: {agent_type.value}"
        )

    def _handle_agent_result(
        self, agent_type: AgentType, result, pipeline_result: PipelineResult
    ) -> None:
        """Handle a single agent result for an article."""
        if isinstance(result, Exception):
            error_msg = f"Agent {agent_type.value} failed with exception: {result}"
            self.logger.error(error_msg, exc_info=result)
            pipeline_result.final_status = ProcessingStatus.FAILED
            return

        if not isinstance(result, AgentResult):
            self.logger.error(
                f"Unexpected result type for agent {agent_type.value}: {type(result)}"
            )
            pipeline_result.final_status = ProcessingStatus.FAILED
            return

        agent_result: AgentResult = result
        pipeline_result.agent_results[agent_type] = agent_result

        if agent_result.status == ProcessingStatus.FAILED:
            error_msg = f"Agent {agent_type.value} failed: {agent_result.error_message}"
            self.logger.error(error_msg)
            pipeline_result.final_status = ProcessingStatus.FAILED
            return

        # Check content safety
        if (
            agent_type == AgentType.CONTENT_SAFETY
            and agent_result.result
            and isinstance(agent_result.result, ContentSafetyResult)
            and not agent_result.result.safety_approved
        ):
            self.logger.warning(
                f"Content safety check failed for article {pipeline_result.article_uri}. "
                f"Halting pipeline for this article."
            )
            pipeline_result.final_status = (
                ProcessingStatus.COMPLETED
            )  # Completed, but not successful

    async def _generate_embeddings_for_pipeline_result(self, pipeline_result: PipelineResult) -> None:
        """Generate embeddings for the problem field result in the pipeline."""
        try:
            # Get the problem field result from the pipeline
            problem_field_result = pipeline_result.agent_results.get(AgentType.PROBLEM_FIELD)
            if not problem_field_result or not problem_field_result.result:
                self.logger.warning("No problem field result found for embedding generation")
                return
            
            # Generate embeddings for the problem field
            updated_problem_field = await self.embedding_service.generate_problem_field_embeddings(
                problem_field_result.result
            )
            
            # Update the pipeline result with the embeddings
            problem_field_result.result = updated_problem_field
            pipeline_result.agent_results[AgentType.PROBLEM_FIELD] = problem_field_result
            
            self.logger.info("Successfully generated embeddings for problem field result")
            
        except Exception as e:
            self.logger.error(f"Failed to generate embeddings: {str(e)}")
            # Fail the entire pipeline if embedding generation fails
            pipeline_result.final_status = ProcessingStatus.FAILED
            raise

    def _finalize_pipeline_result(self, pipeline_result: PipelineResult) -> None:
        """Finalize a pipeline result by updating status and calculating processing time."""
        if pipeline_result.final_status == ProcessingStatus.IN_PROGRESS:
            pipeline_result.final_status = ProcessingStatus.COMPLETED

        total_time = sum(
            res.processing_time_ms
            for res in pipeline_result.agent_results.values()
            if res.processing_time_ms
        )
        pipeline_result.total_processing_time_ms = total_time

    def pipeline_results_to_problem_spaces(
        self, pipeline_results: List[PipelineResult]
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
        self, pipeline_result: PipelineResult
    ) -> ProblemSpace:
        """Create a ProblemSpace entity from a successful pipeline result."""
        agent_results = pipeline_result.agent_results

        # Extract results from each agent with error handling
        prob_agent_result = agent_results.get(AgentType.PROBLEM_IDENTIFICATION)
        if not prob_agent_result or not isinstance(
            prob_agent_result.result, ProblemIdentificationResult
        ):
            raise ValueError("Missing or invalid ProblemIdentificationResult")
        prob_result = prob_agent_result.result

        field_agent_result = agent_results.get(AgentType.PROBLEM_FIELD)
        if not field_agent_result or not isinstance(
            field_agent_result.result, ProblemFieldResult
        ):
            raise ValueError("Missing or invalid ProblemFieldResult")
        field_result = field_agent_result.result

        safety_agent_result = agent_results.get(AgentType.CONTENT_SAFETY)
        if not safety_agent_result or not isinstance(
            safety_agent_result.result, ContentSafetyResult
        ):
            raise ValueError("Missing or invalid ContentSafetyResult")
        safety_result = safety_agent_result.result

        value_agent_result = agent_results.get(AgentType.VALUE_IDENTIFICATION)
        if not value_agent_result or not isinstance(
            value_agent_result.result, ValueIdentificationResult
        ):
            raise ValueError("Missing or invalid ValueIdentificationResult")
        value_result = value_agent_result.result

        solution_agent_result = agent_results.get(AgentType.SOLUTION_TYPE)
        if not solution_agent_result or not isinstance(
            solution_agent_result.result, SolutionTypeResult
        ):
            raise ValueError("Missing or invalid SolutionTypeResult")
        solution_result = solution_agent_result.result

        duration_agent_result = agent_results.get(AgentType.PROJECT_DURATION_ESTIMATOR)
        if not duration_agent_result or not isinstance(
            duration_agent_result.result, ProjectDurationEstimatorResult
        ):
            raise ValueError("Missing or invalid ProjectDurationEstimatorResult")
        duration_result = duration_agent_result.result

        # Create nested sections

        problem_identification = ProblemIdentification(
            description=prob_result.description,
            pain_points=prob_result.pain_points,
            functional_requirements=prob_result.functional_requirements,
            source_article=prob_result.source_article,
        )

        problem_field = ProblemField(
            primary_field=field_result.primary_field,
            secondary_fields=field_result.secondary_fields,
            industry_tags=field_result.industry_tags,
            target_users=field_result.target_users,
            embeddings=field_result.embeddings,
        )

        content_safety = ContentSafety(
            safety_approved=safety_result.safety_approved,
            safety_score=safety_result.safety_score,
        )

        value_identification = ValueIdentification(
            value_score=value_result.value_score,
            originality_score=value_result.originality_score,
            social_impact_score=value_result.social_impact_score,
            market_potential_score=value_result.market_potential_score,
            business_viability_score=value_result.business_viability_score,
            social_impact_reasoning=value_result.social_impact_reasoning,
            market_potential_reasoning=value_result.market_potential_reasoning,
            value_reasoning=value_result.value_reasoning,
        )

        solution_type = SolutionTypeSection(
            potential_solution_types=solution_result.potential_solution_types,
        )

        project_duration_estimator = ProjectDurationEstimator(
            complexity_score=duration_result.complexity_score,
            developer_hours=duration_result.developer_hours,
            complexity_factors=duration_result.complexity_factors,
            risk_factors=duration_result.risk_factors,
        )

        return ProblemSpace(
            problem_space_id=pipeline_result.article_id,
            title=prob_result.source_article.title,  # Use title from source article
            created_at=pipeline_result.created_at,
            updated_at=pipeline_result.created_at,
            problem_identification=problem_identification,
            problem_field=problem_field,
            content_safety=content_safety,
            value_identification=value_identification,
            solution_type=solution_type,
            project_duration_estimator=project_duration_estimator,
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

    def update_agent_llm_provider(
        self, agent_type: str, provider: str, model: str
    ) -> None:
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
                llm_model=model,
            )

            # Update the agent configuration
            self.update_agent_config(agent_type, updated_config)

            # Force recreation of LLM repository on next use
            agent._llm_repository = None

            self.logger.info(
                f"Updated LLM provider for agent {agent_type}: {provider}/{model}"
            )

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
            "google": ModelProvider.GOOGLE,
        }
        if provider_name not in provider_map:
            raise ValueError(
                f"Invalid provider: {provider_name}. Supported providers: {list(provider_map.keys())}"
            )
        return provider_map[provider_name]
