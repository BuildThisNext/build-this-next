from pydantic import BaseModel
from typing import List, Optional

from app.domain.entities.developer_profile import (
    DeveloperProfile,
    Goal,
    ProjectType,
    SkillLevel,
)

class DeveloperProfileSchema(BaseModel):
    skill_level: SkillLevel
    available_hours_per_week: int
    project_duration_weeks: int
    project_types: List[ProjectType]
    goals: List[Goal]
    interests: List[str]

    def to_domain(self) -> DeveloperProfile:
        return DeveloperProfile(**self.model_dump())

class SearchFiltersSchema(BaseModel):
    industry_tags: Optional[List[str]] = None

class PaginationSchema(BaseModel):
    page: int = 1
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

class ClaimProblemSpaceResponseSchema(BaseModel):
    problem_space_id: str
    title: str
    claimed_at: str
    message: str 
