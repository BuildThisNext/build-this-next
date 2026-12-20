import math
from dataclasses import dataclass, field

from app.domain.entities.developer_profile import DeveloperProfile, Goal
from app.domain.entities.news import ProblemSpace

TIME_MARGIN = 1.2

GOAL_BANDS: dict[Goal, dict[str, tuple[int, int]]] = {
    Goal.PORTFOLIO_PROJECT: {"originality": (5, 10), "complexity": (3, 8), "value": (5, 10)},
    Goal.LEARN_SKILLS: {"complexity": (2, 9), "value": (4, 10)},
    Goal.COMPETITION: {"originality": (5, 10), "complexity": (3, 8), "value": (5, 10)},
    Goal.SOLVE_PROBLEM: {"social_impact": (6, 10), "value": (6, 10)},
    Goal.SIDE_HUSTLE: {"market_potential": (6, 10), "business_viability": (5, 10)},
}


@dataclass(frozen=True)
class MatchSettings:
    relevance_threshold: float
    max_work_hours: int


@dataclass(frozen=True)
class RelevanceQuery:
    terms: list[str]
    embedding: list[float] | None = None


@dataclass(frozen=True)
class MatchedProblemSpace:
    problem_space: ProblemSpace
    match_score: float
    reasons: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MatchOutcome:
    matches: list[MatchedProblemSpace]
    relaxed: bool = False


def match_problem_spaces(
    candidates: list[ProblemSpace],
    profile: DeveloperProfile,
    settings: MatchSettings,
    query: RelevanceQuery | None = None,
) -> MatchOutcome:
    offerable = [
        candidate
        for candidate in candidates
        if candidate.content_safety.safety_approved and _fits_time(candidate, profile, settings)
    ]
    full_matches = [
        candidate
        for candidate in offerable
        if _fits_goals(candidate, profile.goals) and _is_relevant(candidate, query, settings)
    ]
    relaxed = not full_matches
    eligible = offerable if relaxed else full_matches
    return MatchOutcome(
        matches=[MatchedProblemSpace(ps, match_score=0.0) for ps in eligible],
        relaxed=relaxed,
    )


def _fits_time(
    problem_space: ProblemSpace, profile: DeveloperProfile, settings: MatchSettings
) -> bool:
    needed = _hours_needed(problem_space, profile)
    available = profile.available_hours_per_week * profile.project_duration_weeks
    return needed <= settings.max_work_hours and needed <= available * TIME_MARGIN


def _hours_needed(problem_space: ProblemSpace, profile: DeveloperProfile) -> int:
    return problem_space.project_duration_estimator.developer_hours.get(
        profile.skill_level.value, 0
    )


def _fits_goals(problem_space: ProblemSpace, goals: list[Goal]) -> bool:
    scores = _scores(problem_space)
    return all(
        low <= scores[name] <= high
        for goal in goals
        for name, (low, high) in GOAL_BANDS[goal].items()
    )


def _scores(problem_space: ProblemSpace) -> dict[str, int]:
    values = problem_space.value_identification
    return {
        "value": values.value_score,
        "originality": values.originality_score,
        "social_impact": values.social_impact_score,
        "market_potential": values.market_potential_score,
        "business_viability": values.business_viability_score,
        "complexity": problem_space.project_duration_estimator.complexity_score,
    }


def _is_relevant(
    problem_space: ProblemSpace, query: RelevanceQuery | None, settings: MatchSettings
) -> bool:
    if query is None or not query.terms:
        return True
    similarity = _similarity(problem_space, query)
    if similarity is None:
        return _mentions_any(problem_space, query.terms)
    return similarity >= settings.relevance_threshold


def _similarity(problem_space: ProblemSpace, query: RelevanceQuery) -> float | None:
    embedding = problem_space.problem_field.embeddings
    if not embedding or not query.embedding or len(embedding) != len(query.embedding):
        return None
    return _cosine(embedding, query.embedding)


def _cosine(a: list[float], b: list[float]) -> float:
    norms = math.hypot(*a) * math.hypot(*b)
    return math.fsum(x * y for x, y in zip(a, b, strict=True)) / norms if norms else 0.0


def _mentions_any(problem_space: ProblemSpace, terms: list[str]) -> bool:
    problem_field = problem_space.problem_field
    text = " ".join(
        [problem_field.primary_field, *problem_field.secondary_fields, *problem_field.industry_tags]
    )
    return any(term.lower() in text.lower() for term in terms)
