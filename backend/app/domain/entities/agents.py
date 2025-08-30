"""Agent domain entities."""

from typing import List, Optional, Dict, Type, Union
from enum import Enum
from pydantic import BaseModel, Field
from .news import NewsArticle, SolutionType
from .llm import ModelProvider


class AgentType(Enum):
    """Types of agents in the processing pipeline."""

    PROBLEM_IDENTIFICATION = "problem_identification"
    PROBLEM_FIELD = "problem_field"
    CONTENT_SAFETY = "content_safety"
    VALUE_IDENTIFICATION = "value_identification"
    SOLUTION_TYPE = "solution_type"
    PROJECT_DURATION_ESTIMATOR = "project_duration_estimator"


class ProcessingStatus(Enum):
    """Status of agent processing."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class AgentConfig(BaseModel):
    """Configuration for an agent."""

    agent_type: AgentType
    pydantic_model: Optional[Type[BaseModel]] = None
    system_prompt: str
    user_prompt_template: str
    temperature: float = 1
    max_tokens: int = 2000
    enabled: bool = True
    retry_attempts: int = 3
    timeout_seconds: int = 60
    llm_provider: Optional[ModelProvider] = None
    llm_model: Optional[str] = None


class ProblemIdentificationResult(BaseModel):
    """Result from problem identification agent."""

    title: str = Field(..., min_length=10, max_length=3000)
    description: str = Field(..., min_length=50, max_length=3000)
    functional_requirements: List[str] = Field(..., min_length=1, max_length=3000)
    target_users: List[str] = Field(default_factory=list, max_length=3000)
    pain_points: List[str] = Field(default_factory=list, max_length=3000)
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class ProblemFieldResult(BaseModel):
    """Result from problem field identification agent."""

    primary_field: str = Field(..., min_length=3, max_length=3000)
    secondary_fields: List[str] = Field(default_factory=list, max_length=3000)
    industry_tags: List[str] = Field(default_factory=list, max_length=3000)
    technology_stack: List[str] = Field(default_factory=list, max_length=3000)
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class ContentSafetyResult(BaseModel):
    """Result from content safety evaluation agent."""

    is_safe: bool
    safety_score: float = Field(..., ge=0.0, le=1.0)
    safety_concerns: List[str] = Field(default_factory=list)
    content_flags: List[str] = Field(default_factory=list)
    recommendation: str = Field(..., min_length=10, max_length=3000)


class ValueIdentificationResult(BaseModel):
    """Result from value identification agent."""

    value_score: int = Field(..., ge=1, le=10)
    market_potential: str = Field(..., min_length=10, max_length=3000)
    implementation_complexity: str = Field(..., min_length=10, max_length=3000)
    social_impact: str = Field(..., min_length=10, max_length=3000)
    business_viability: str = Field(..., min_length=10, max_length=3000)
    reasoning: str = Field(..., min_length=10, max_length=3000)


class SolutionTypeResult(BaseModel):
    """Result from solution type identification agent."""

    primary_solution_type: SolutionType
    alternative_solutions: List[SolutionType] = Field(
        default_factory=list, max_length=3000
    )
    technical_requirements: List[str] = Field(default_factory=list, max_length=3000)
    estimated_complexity: str = Field(..., min_length=10, max_length=3000)
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class ProjectDurationEstimatorResult(BaseModel):
    """Result from project duration estimator agent."""

    amateur_developer_hours: int = Field(..., ge=1, description="Estimated work hours for amateur developer")
    novice_developer_hours: int = Field(..., ge=1, description="Estimated work hours for novice developer")
    advanced_developer_hours: int = Field(..., ge=1, description="Estimated work hours for advanced developer")
    complexity_factors: List[str] = Field(default_factory=list, max_length=3000, description="Factors affecting development time")
    risk_factors: List[str] = Field(default_factory=list, max_length=3000, description="Risk factors that could extend timeline")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in the duration estimates")


class AgentResult(BaseModel):
    """Generic agent processing result."""

    agent_type: AgentType
    status: ProcessingStatus
    result: Optional[
        Union[
            ProblemIdentificationResult,
            ProblemFieldResult,
            ContentSafetyResult,
            ValueIdentificationResult,
            SolutionTypeResult,
            ProjectDurationEstimatorResult,
        ]
    ] = None
    error_message: Optional[str] = None
    processing_time_ms: Optional[float] = None
    tokens_used: Optional[int] = None


class AgentInput(BaseModel):
    """Input data for agent processing."""

    article: NewsArticle
    previous_results: Dict[AgentType, AgentResult] = Field(default_factory=dict)
    batch_id: str
    article_index: int


class PipelineResult(BaseModel):
    """Result of entire agent pipeline processing."""

    batch_id: str
    article_index: int
    article_uri: str
    article_id: str
    agent_results: Dict[AgentType, AgentResult] = Field(default_factory=dict)
    final_status: ProcessingStatus
    total_processing_time_ms: float
    created_at: str

    def is_successful(self) -> bool:
        """Check if pipeline completed successfully."""
        return self.final_status == ProcessingStatus.COMPLETED and all(
            result.status == ProcessingStatus.COMPLETED
            for result in self.agent_results.values()
        )

    def get_safety_approved(self) -> bool:
        """Check if content passed safety evaluation."""
        safety_result: AgentResult | None = self.agent_results.get(
            AgentType.CONTENT_SAFETY
        )
        if not safety_result or not safety_result.result:
            return False
        if isinstance(safety_result.result, ContentSafetyResult):
            return safety_result.result.is_safe
        return False

    def get_value_score(self) -> Optional[int]:
        """Get the value score from value identification agent."""
        value_result: AgentResult | None = self.agent_results.get(
            AgentType.VALUE_IDENTIFICATION
        )
        if not value_result or not value_result.result:
            return None
        if isinstance(value_result.result, ValueIdentificationResult):
            return value_result.result.value_score
        return None
