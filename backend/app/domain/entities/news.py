from pydantic import BaseModel, Field
from typing import List, Optional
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


class ProblemSpace(BaseModel):
    """Refined problem space generated from news articles by agent pipeline."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    # Core problem definition (from Problem Identification Agent)
    title: str = Field(..., min_length=10, max_length=3000)
    description: str = Field(..., min_length=50, max_length=3000)
    functional_requirements: List[str] = Field(..., min_length=1, max_length=3000)
    target_users: List[str] = Field(default_factory=list, max_length=3000)
    pain_points: List[str] = Field(default_factory=list, max_length=3000)

    # Field classification (from Problem Field Agent)
    primary_field: str = Field(..., min_length=3, max_length=3000)
    secondary_fields: List[str] = Field(default_factory=list, max_length=3000)
    industry_tags: List[str] = Field(default_factory=list, max_length=3000)
    technology_stack: List[str] = Field(default_factory=list, max_length=3000)

    # Solution type (from Solution Type Agent)
    primary_solution_type: SolutionType
    alternative_solutions: List[SolutionType] = Field(
        default_factory=list, max_length=3000
    )
    technical_requirements: List[str] = Field(default_factory=list, max_length=3000)
    estimated_complexity: str = Field(..., min_length=10, max_length=3000)

    # Value assessment (from Value Identification Agent)
    value_score: int = Field(..., ge=1, le=10)
    market_potential: str = Field(..., min_length=10, max_length=3000)
    implementation_complexity: str = Field(..., min_length=10, max_length=3000)
    social_impact: str = Field(..., min_length=10, max_length=3000)
    business_viability: str = Field(..., min_length=10, max_length=3000)
    value_reasoning: str = Field(..., min_length=50, max_length=3000)

    # Duration estimates (from Project Duration Estimator Agent)
    amateur_developer_hours: Optional[int] = Field(None, ge=1, description="Estimated work hours for amateur developer")
    novice_developer_hours: Optional[int] = Field(None, ge=1, description="Estimated work hours for novice developer")
    advanced_developer_hours: Optional[int] = Field(None, ge=1, description="Estimated work hours for advanced developer")
    complexity_factors: List[str] = Field(default_factory=list, max_length=3000, description="Factors affecting development time")
    risk_factors: List[str] = Field(default_factory=list, max_length=3000, description="Risk factors that could extend timeline")

    # Safety and metadata
    safety_approved: bool = True
    safety_score: float = Field(..., ge=0.0, le=1.0)

    # Source tracking
    source_article_id: str
    batch_id: str
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
