from app.domain.entities.developer_profile import (
    DeveloperProfile,
    Goal,
    ProjectType,
    SkillLevel,
)
from app.domain.entities.news import (
    ContentSafety,
    ProblemField,
    ProblemIdentification,
    ProblemSpace,
    ProjectDurationEstimator,
    SolutionTypeSection,
    SourceArticle,
    ValueIdentification,
)

DEFAULT_HOURS = {"amateur": 120, "novice": 80, "advanced": 40}


def make_problem_space(
    *,
    title: str = "Flood alerts for riverside towns",
    created_at: str = "2026-01-01T00:00:00",
    safety_approved: bool = True,
    value: int = 7,
    originality: int = 7,
    social_impact: int = 7,
    market_potential: int = 7,
    business_viability: int = 7,
    complexity: int = 5,
    developer_hours: dict[str, int] | None = None,
    solution_types: list[str] | None = None,
    primary_field: str = "climate",
    industry_tags: list[str] | None = None,
    embeddings: list[float] | None = None,
) -> ProblemSpace:
    return ProblemSpace(
        title=title,
        created_at=created_at,
        problem_identification=ProblemIdentification(
            description="Riverside towns get flood warnings too late to move people and goods.",
            functional_requirements=["Send alerts when river levels rise"],
            source_article=SourceArticle(
                article_id="a1",
                batch_id="b1",
                title=title,
                url="https://example.com",
                source="example",
                pulled_at=created_at,
            ),
        ),
        problem_field=ProblemField(
            primary_field=primary_field,
            industry_tags=industry_tags or [],
            embeddings=embeddings,
        ),
        content_safety=ContentSafety(safety_approved=safety_approved, safety_score=0.9),
        value_identification=ValueIdentification(
            value_score=value,
            originality_score=originality,
            social_impact_score=social_impact,
            market_potential_score=market_potential,
            business_viability_score=business_viability,
            social_impact_reasoning="Protects lives",
            market_potential_reasoning="Councils will pay",
            value_reasoning="Clear, urgent need",
        ),
        solution_type=SolutionTypeSection(potential_solution_types=solution_types or ["web_app"]),
        project_duration_estimator=ProjectDurationEstimator(
            complexity_score=complexity,
            developer_hours=developer_hours or DEFAULT_HOURS,
        ),
    )


def make_profile(
    *,
    skill_level: SkillLevel = SkillLevel.NOVICE,
    hours_per_week: int = 10,
    weeks: int = 8,
    project_types: list[ProjectType] | None = None,
    goals: list[Goal] | None = None,
    interests: list[str] | None = None,
) -> DeveloperProfile:
    return DeveloperProfile(
        skill_level=skill_level,
        available_hours_per_week=hours_per_week,
        project_duration_weeks=weeks,
        project_types=project_types or [ProjectType.WEB_APP],
        goals=goals or [],
        interests=interests or [],
    )
