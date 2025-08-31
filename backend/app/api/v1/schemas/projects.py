from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

# New schemas for problem spaces endpoint
class SkillLevel(str, Enum):
    AMATEUR = "amateur"
    NOVICE = "novice"
    ADVANCED = "advanced"

class Goal(str, Enum):
    PORTFOLIO_PROJECT = "portfolio_project"
    LEARN_SKILLS = "learn_skills"
    COMPETITION = "competition"
    SOLVE_PROBLEM = "solve_problem"
    SIDE_HUSTLE = "side_hustle"

class ProjectType(str, Enum):
    WEB_APP = "web_app"
    MOBILE_APP = "mobile_app"
    DESKTOP_APP = "desktop_app"
    IOT_PROJECT = "iot_project"
    ROBOTICS_PROJECT = "robotics_project"
    API_SERVICE = "api_service"
    AI_MODEL = "ai_model"
    HARDWARE_DEVICE = "hardware_device"
    OTHER = "other"

class DeveloperProfileSchema(BaseModel):
    skill_level: SkillLevel
    available_hours_per_week: int
    project_duration_weeks: int
    project_types: List[ProjectType]
    goals: List[Goal]
    interests: List[str]

class SearchFiltersSchema(BaseModel):
    industry_tags: Optional[List[str]] = None

class PaginationSchema(BaseModel):
    limit: int = 10

class ProblemSpacesRequestSchema(BaseModel):
    developer_profile: DeveloperProfileSchema
    search_filters: Optional[SearchFiltersSchema] = None
    pagination: PaginationSchema = PaginationSchema()

class ProblemSpaceResponseSchema(BaseModel):
    problem_space_id: str
    title: str
    created_at: str
    problem_identification: dict
    problem_field: dict
    content_safety: dict
    value_identification: dict
    solution_type: dict
    project_duration_estimator: dict
    match_score: float
    reasoning: str

class ProblemSpacesResponseSchema(BaseModel):
    problem_spaces: List[ProblemSpaceResponseSchema]
    total_count: int
    page: int
    limit: int

class ClaimProblemSpaceRequestSchema(BaseModel):
    problem_space_id: str

class ClaimProblemSpaceResponseSchema(BaseModel):
    problem_space_id: str
    title: str
    claimed_at: str
    message: str 
