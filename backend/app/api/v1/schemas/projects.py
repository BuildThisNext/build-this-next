from pydantic import BaseModel, Field

from app.application.use_cases.projects.match_problem_spaces_use_case import MatchResult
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
    project_types: list[ProjectType]
    goals: list[Goal]
    interests: list[str]

    def to_domain(self) -> DeveloperProfile:
        return DeveloperProfile(**self.model_dump())


class SearchFiltersSchema(BaseModel):
    industry_tags: list[str] | None = None


class PaginationSchema(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=100)


class ProblemSpacesRequestSchema(BaseModel):
    developer_profile: DeveloperProfileSchema
    search_filters: SearchFiltersSchema | None = None
    pagination: PaginationSchema = PaginationSchema()


SECTIONS = {
    "problem_space_id",
    "title",
    "created_at",
    "problem_identification",
    "problem_field",
    "content_safety",
    "value_identification",
    "solution_type",
    "project_duration_estimator",
}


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
    problem_spaces: list[ProblemSpaceResponseSchema]
    total_count: int
    page: int
    limit: int
    relaxed: bool = False

    @classmethod
    def from_result(cls, result: MatchResult) -> "ProblemSpacesResponseSchema":
        return cls(
            problem_spaces=[
                ProblemSpaceResponseSchema(
                    **match.problem_space.model_dump(include=SECTIONS),
                    match_score=match.match_score,
                    reasoning=". ".join(match.reasons),
                )
                for match in result.matches
            ],
            total_count=result.total_count,
            page=result.page,
            limit=result.limit,
            relaxed=result.relaxed,
        )


class ClaimProblemSpaceResponseSchema(BaseModel):
    problem_space_id: str
    title: str
    claimed_at: str
    message: str
