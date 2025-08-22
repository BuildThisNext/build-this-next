from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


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


class ProblemSpace(BaseModel):
    """Refined problem space generated from news articles by agent pipeline."""
    
    # Core problem definition (from Problem Identification Agent)
    title: str = Field(..., min_length=10, max_length=200)
    description: str = Field(..., min_length=50, max_length=2000)
    functional_requirements: List[str] = Field(..., min_length=1, max_length=20)
    target_users: List[str] = Field(default_factory=list, max_length=10)
    pain_points: List[str] = Field(default_factory=list, max_length=15)

    # Field classification (from Problem Field Agent)
    primary_field: str = Field(..., min_length=3, max_length=100)
    secondary_fields: List[str] = Field(default_factory=list, max_length=5)
    industry_tags: List[str] = Field(default_factory=list, max_length=10)
    technology_stack: List[str] = Field(default_factory=list, max_length=15)
    
    # Solution type (from Solution Type Agent)
    primary_solution_type: SolutionType
    alternative_solutions: List[SolutionType] = Field(default_factory=list, max_length=3)
    technical_requirements: List[str] = Field(default_factory=list, max_length=15)
    estimated_complexity: str = Field(..., min_length=10, max_length=200)
    
    # Value assessment (from Value Identification Agent)
    value_score: int = Field(..., ge=1, le=10)
    market_potential: str = Field(..., min_length=10, max_length=300)
    implementation_complexity: str = Field(..., min_length=10, max_length=300)
    social_impact: str = Field(..., min_length=10, max_length=300)
    business_viability: str = Field(..., min_length=10, max_length=300)
    value_reasoning: str = Field(..., min_length=50, max_length=1000)
    
    # Safety and metadata
    safety_approved: bool = True
    safety_score: float = Field(..., ge=0.0, le=1.0)
    
    # Source tracking
    source_article_uris: List[str] = Field(..., min_length=1)
    batch_id: str
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    # Legacy field for backward compatibility
    source_article_indices: List[int] = Field(default_factory=list)
    potential_areas: List[str] = Field(default_factory=list)  # Deprecated: use industry_tags instead 
