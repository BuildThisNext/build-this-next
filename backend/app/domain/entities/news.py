from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime, timezone
from enum import Enum
import uuid


class SolutionType(Enum):
    """Types of solutions that can be built."""

    MOBILE_APP = "mobile_app"
    WEB_APP = "web_app"
    DESKTOP_APP = "desktop_app"
    IOT_PROJECT = "iot_project"
    ROBOTICS_PROJECT = "robotics_project"
    API_SERVICE = "api_service"
    AI_MODEL = "ai_model"
    HARDWARE_DEVICE = "hardware_device"
    OTHER = "other"


class NewsArticle(BaseModel):
    article_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    uri: str
    lang: str
    source: dict
    title: str
    body: str
    url: str
    eventUri: Optional[str] = None
    authors: List[dict] = []
    concepts: List[dict] = []
    categories: List[dict] = []
    links: List[dict] = []
    videos: List[dict] = []
    image: Optional[str] = None
    sentiment: Optional[float] = None
    wgt: Optional[int] = None
    relevance: Optional[int] = None
    is_processed: bool = False
    pulled_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    pull_id: Optional[str] = None


class SourceArticle(BaseModel):
    """Source article information for problem identification."""
    
    article_id: str
    batch_id: str
    title: str
    url: str
    source: str
    pulled_at: str


class ProblemIdentification(BaseModel):
    """Problem identification section from the agent pipeline."""
    
    description: str = Field(..., min_length=50, max_length=3000)
    pain_points: List[str] = Field(default_factory=list, max_length=3000)
    functional_requirements: List[str] = Field(..., min_length=1, max_length=3000)
    source_article: SourceArticle


class ProblemField(BaseModel):
    """Problem field classification section from the agent pipeline."""
    
    primary_field: str = Field(..., min_length=3, max_length=3000)
    secondary_fields: List[str] = Field(default_factory=list, max_length=3000)
    industry_tags: List[str] = Field(default_factory=list, max_length=3000)
    target_users: List[str] = Field(default_factory=list, max_length=3000)
    embeddings: Optional[List[float]] = Field(default=None, description="Vector embeddings for similarity search")


class ContentSafety(BaseModel):
    """Content safety evaluation section from the agent pipeline."""
    
    safety_approved: bool
    safety_score: float = Field(..., ge=0.0, le=1.0)


class ValueIdentification(BaseModel):
    """Value identification section from the agent pipeline."""
    
    value_score: int = Field(..., ge=1, le=10)
    originality_score: int = Field(..., ge=1, le=10)
    social_impact_score: int = Field(..., ge=1, le=10)
    market_potential_score: int = Field(..., ge=1, le=10)
    business_viability_score: int = Field(..., ge=1, le=10)
    social_impact_reasoning: str = Field(..., min_length=10, max_length=3000)
    market_potential_reasoning: str = Field(..., min_length=10, max_length=3000)
    value_reasoning: str = Field(..., min_length=10, max_length=3000)


class SolutionTypeSection(BaseModel):
    """Solution type identification section from the agent pipeline."""
    
    potential_solution_types: List[str] = Field(default_factory=list, max_length=3000)


class ProjectDurationEstimator(BaseModel):
    """Project duration estimation section from the agent pipeline."""
    
    complexity_score: int = Field(..., ge=0, le=10, description="Complexity score for the problem space")
    developer_hours: Dict[str, int] = Field(..., description="Estimated work hours by developer skill level")
    complexity_factors: List[str] = Field(default_factory=list, max_length=3000, description="Factors affecting development time")
    risk_factors: List[str] = Field(default_factory=list, max_length=3000, description="Risk factors that could extend timeline")


class ProblemSpace(BaseModel):
    """Refined problem space generated from news articles by agent pipeline."""

    problem_space_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = Field(..., min_length=10, max_length=3000)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    # Nested agent results
    problem_identification: ProblemIdentification
    problem_field: ProblemField
    content_safety: ContentSafety
    value_identification: ValueIdentification
    solution_type: SolutionTypeSection
    project_duration_estimator: ProjectDurationEstimator
