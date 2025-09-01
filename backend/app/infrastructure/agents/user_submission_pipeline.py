"""Specialized agent pipeline for user-submitted problem spaces."""

import logging
import uuid
from typing import Optional
from datetime import datetime

from app.domain.entities.agents import (
    AgentInput,
    AgentType,
    AgentResult,
    ProcessingStatus,
    ContentSafetyResult,
    ValueIdentificationResult,
    AgentConfig,
    PipelineResult,
)
from app.domain.entities.news import (
    ProblemSpace,
    ProblemIdentification,
    ProblemField,
    ContentSafety,
    ValueIdentification,
    SolutionTypeSection,
    ProjectDurationEstimator,
    SourceArticle,
)
from app.domain.repositories import AgentPipelineRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from app.core.agent_config import AgentConfigManager
from app.domain.repositories.embedding_repository import EmbeddingServiceRepository

from .content_safety_agent import ContentSafetyAgent
from .value_identification_agent import ValueIdentificationAgent

logger = logging.getLogger(__name__)


class UserSubmissionPipeline(AgentPipelineRepository):
    """Specialized pipeline for processing user-submitted problem spaces."""

    def __init__(
        self,
        llm_factory: LLMProviderFactory,
        config_manager: Optional[AgentConfigManager] = None,
        embedding_service: Optional[EmbeddingServiceRepository] = None,
    ):
        self.llm_factory = llm_factory
        self.config_manager = config_manager or AgentConfigManager()
        self.embedding_service = embedding_service
        self.logger = logging.getLogger(__name__)

        # Initialize only the needed agents
        self._initialize_agents()

    def _initialize_agents(self) -> None:
        """Initialize only the agents needed for user submissions."""
        configs = self.config_manager.get_all_configs()

        self.agents = {
            AgentType.CONTENT_SAFETY: ContentSafetyAgent(
                self.llm_factory, configs[AgentType.CONTENT_SAFETY]
            ),
            AgentType.VALUE_IDENTIFICATION: ValueIdentificationAgent(
                self.llm_factory, configs[AgentType.VALUE_IDENTIFICATION]
            ),
        }

        # Define the processing order for user submissions
        self.processing_order = [
            AgentType.CONTENT_SAFETY,
            AgentType.VALUE_IDENTIFICATION,
        ]

    async def process_user_submission(
        self, 
        submission_data: dict,
        mock_article
    ) -> Optional[ProblemSpace]:
        """Process a user submission through the specialized pipeline."""
        self.logger.info("Starting user submission pipeline processing")

        try:
            # Create agent input
            agent_input = AgentInput(
                article=mock_article,
                previous_results={},
                batch_id=f"user_submission_{datetime.now().isoformat()}",
                article_index=0,
            )

            # Process through the specialized pipeline
            pipeline_result = await self._process_user_submission_pipeline(
                agent_input, submission_data
            )

            if pipeline_result:
                # Convert to problem space
                problem_space = await self._create_problem_space_from_user_submission(
                    submission_data, pipeline_result
                )
                return problem_space

            return None

        except Exception as e:
            self.logger.error(
                f"Error during user submission pipeline processing: {str(e)}", exc_info=True
            )
            raise

    async def _process_user_submission_pipeline(
        self, 
        agent_input: AgentInput, 
        submission_data: dict
    ) -> Optional[dict]:
        """Process the user submission through the specialized agent pipeline."""
        pipeline_results = {}

        for agent_type in self.processing_order:
            if not self.agents[agent_type].get_config().enabled:
                self.logger.info(f"Skipping disabled agent stage: {agent_type.value}")
                continue

            self.logger.info(f"Starting agent stage: {agent_type.value}")

            try:
                agent_result = await self.agents[agent_type].process(agent_input)
                
                if isinstance(agent_result, AgentResult) and agent_result.status == ProcessingStatus.COMPLETED:
                    pipeline_results[agent_type] = agent_result.result
                    self.logger.info(f"Completed agent stage: {agent_type.value}")
                else:
                    self.logger.error(f"Agent {agent_type.value} failed or returned invalid result")
                    return None

            except Exception as e:
                self.logger.error(f"Agent {agent_type.value} failed with exception: {str(e)}")
                return None

        return pipeline_results

    async def _create_problem_space_from_user_submission(
        self, 
        submission_data: dict, 
        pipeline_results: dict
    ) -> ProblemSpace:
        """Create a ProblemSpace entity from user submission and pipeline results."""
        
        # Extract agent results
        safety_result = pipeline_results.get(AgentType.CONTENT_SAFETY)
        value_result = pipeline_results.get(AgentType.VALUE_IDENTIFICATION)

        if not isinstance(safety_result, ContentSafetyResult):
            raise ValueError("Missing or invalid ContentSafetyResult")
        if not isinstance(value_result, ValueIdentificationResult):
            raise ValueError("Missing or invalid ValueIdentificationResult")

        # Create source article for the user submission
        source_article = SourceArticle(
            article_id=str(uuid.uuid4()),
            batch_id="user_submission",
            title=submission_data["title"],
            url="",
            source="User Submission",
            pulled_at=datetime.now().isoformat(),
        )

        # Create nested sections using user data and agent results
        problem_identification = ProblemIdentification(
            description=submission_data["description"],
            pain_points=submission_data["pain_points"],
            functional_requirements=submission_data["functional_requirements"],
            source_article=source_article,
        )

        # For problem field, we'll use basic categorization based on the description
        # This could be enhanced with a simple rule-based classifier in the future
        problem_field = ProblemField(
            primary_field=self._infer_primary_field(submission_data["description"]),
            secondary_fields=[],
            industry_tags=self._infer_industry_tags(submission_data["description"]),
            target_users=submission_data["target_users"],
            embeddings=None,  # Will be generated below if embedding service is available
        )

        # Generate embeddings for the problem field if embedding service is available
        if self.embedding_service:
            try:
                # Generate embeddings using the simpler method
                embeddings = await self.embedding_service.generate_problem_field_embeddings_from_text(
                    primary_field=problem_field.primary_field,
                    secondary_fields=problem_field.secondary_fields,
                    industry_tags=problem_field.industry_tags,
                    target_users=problem_field.target_users
                )
                
                # Update the problem field with embeddings
                problem_field = ProblemField(
                    primary_field=problem_field.primary_field,
                    secondary_fields=problem_field.secondary_fields,
                    industry_tags=problem_field.industry_tags,
                    target_users=problem_field.target_users,
                    embeddings=embeddings,
                )
                
                self.logger.info("Successfully generated embeddings for user submission problem field")
                
            except Exception as e:
                self.logger.warning(f"Failed to generate embeddings for user submission problem field: {str(e)}")
                # Continue without embeddings - the problem field will have embeddings=None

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

        # For solution type, we'll infer from the functional requirements
        solution_type = SolutionTypeSection(
            potential_solution_types=self._infer_solution_types(submission_data["functional_requirements"]),
        )

        # For project duration, we'll use a simple heuristic based on requirements count
        project_duration_estimator = ProjectDurationEstimator(
            complexity_score=self._estimate_complexity_score(submission_data["functional_requirements"]),
            developer_hours=self._estimate_developer_hours(submission_data["functional_requirements"]),
            complexity_factors=self._identify_complexity_factors(submission_data["functional_requirements"]),
            risk_factors=self._identify_risk_factors(submission_data["functional_requirements"]),
        )

        return ProblemSpace(
            problem_space_id=str(uuid.uuid4()),
            title=submission_data["title"],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            problem_identification=problem_identification,
            problem_field=problem_field,
            content_safety=content_safety,
            value_identification=value_identification,
            solution_type=solution_type,
            project_duration_estimator=project_duration_estimator,
        )

    def _infer_primary_field(self, description: str) -> str:
        """Simple heuristic to infer primary field from description."""
        description_lower = description.lower()
        
        if any(word in description_lower for word in ["health", "medical", "patient", "doctor"]):
            return "Healthcare"
        elif any(word in description_lower for word in ["education", "student", "learning", "school"]):
            return "Education"
        elif any(word in description_lower for word in ["finance", "money", "banking", "investment"]):
            return "Finance"
        elif any(word in description_lower for word in ["business", "customer", "management", "operations"]):
            return "Business Operations"
        elif any(word in description_lower for word in ["environment", "climate", "sustainability"]):
            return "Environment"
        else:
            return "General"

    def _infer_industry_tags(self, description: str) -> list:
        """Simple heuristic to infer industry tags from description."""
        description_lower = description.lower()
        tags = []
        
        if any(word in description_lower for word in ["small business", "startup", "entrepreneur"]):
            tags.append("Small Business")
        if any(word in description_lower for word in ["healthcare", "medical"]):
            tags.append("Healthcare")
        if any(word in description_lower for word in ["education", "learning"]):
            tags.append("Education")
        if any(word in description_lower for word in ["finance", "banking"]):
            tags.append("Financial Services")
            
        return tags if tags else ["General"]

    def _infer_solution_types(self, functional_requirements: list) -> list:
        """Infer potential solution types from functional requirements."""
        requirements_text = " ".join(functional_requirements).lower()
        solution_types = []
        
        if any(word in requirements_text for word in ["web", "online", "website"]):
            solution_types.append("web_app")
        if any(word in requirements_text for word in ["mobile", "app", "phone"]):
            solution_types.append("mobile_app")
        if any(word in requirements_text for word in ["desktop", "computer", "software"]):
            solution_types.append("desktop_app")
        if any(word in requirements_text for word in ["api", "service", "backend"]):
            solution_types.append("api_service")
            
        return solution_types if solution_types else ["web_app"]

    def _estimate_complexity_score(self, functional_requirements: list) -> int:
        """Estimate complexity score based on functional requirements count and nature."""
        req_count = len(functional_requirements)
        
        if req_count <= 3:
            return 3
        elif req_count <= 6:
            return 5
        elif req_count <= 10:
            return 7
        else:
            return 9

    def _estimate_developer_hours(self, functional_requirements: list) -> dict:
        """Estimate developer hours based on functional requirements."""
        req_count = len(functional_requirements)
        base_hours = req_count * 20  # Rough estimate: 20 hours per requirement
        
        return {
            "amateur": min(base_hours * 2, 8736),
            "novice": min(base_hours * 1.5, 8736),
            "advanced": min(base_hours, 8736),
        }

    def _identify_complexity_factors(self, functional_requirements: list) -> list:
        """Identify complexity factors based on functional requirements."""
        factors = []
        req_count = len(functional_requirements)
        
        if req_count > 5:
            factors.append("Multiple functional requirements to implement")
        if req_count > 10:
            factors.append("High number of features requiring coordination")
            
        return factors

    def _identify_risk_factors(self, functional_requirements: list) -> list:
        """Identify risk factors based on functional requirements."""
        risks = []
        req_count = len(functional_requirements)
        
        if req_count > 8:
            risks.append("Scope creep due to many requirements")
        if req_count > 15:
            risks.append("Complex integration between many features")
            
        return risks

    async def process_article(
        self, agent_input: AgentInput
    ) -> Optional[PipelineResult]:
        """Implement abstract method - not used for user submissions."""
        return None

    def get_pipeline_config(self) -> dict[str, AgentConfig]:
        """Get configuration for all agents in the pipeline."""
        return {
            agent_type.value: agent.get_config()
            for agent_type, agent in self.agents.items()
        }

    def update_agent_config(self, agent_type: str, config: AgentConfig) -> None:
        """Update configuration for a specific agent."""
        try:
            agent_type_enum = AgentType(agent_type)
            if agent_type_enum in self.agents:
                self.agents[agent_type_enum] = type(self.agents[agent_type_enum])(
                    self.llm_factory, config
                )
                self.logger.info(f"Updated configuration for agent: {agent_type}")
            else:
                self.logger.warning(f"Agent type {agent_type} not found in pipeline")
        except ValueError:
            self.logger.error(f"Invalid agent type: {agent_type}")
