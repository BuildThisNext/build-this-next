import math
from dataclasses import dataclass, field

from app.domain.entities.developer_profile import DeveloperProfile, Goal
from app.domain.entities.news import ProblemSpace

TIME_MARGIN = 1.2
MAX_SCORE = 10.0
SOLUTION_TYPE_BONUS = 1.0

GOAL_BANDS: dict[Goal, dict[str, tuple[int, int]]] = {
    Goal.PORTFOLIO_PROJECT: {"originality": (5, 10), "complexity": (3, 8), "value": (5, 10)},
    Goal.LEARN_SKILLS: {"complexity": (2, 9), "value": (4, 10)},
    Goal.COMPETITION: {"originality": (5, 10), "complexity": (3, 8), "value": (5, 10)},
    Goal.SOLVE_PROBLEM: {"social_impact": (6, 10), "value": (6, 10)},
    Goal.SIDE_HUSTLE: {"market_potential": (6, 10), "business_viability": (5, 10)},
}

GOAL_LABELS = {
    Goal.PORTFOLIO_PROJECT: "build a portfolio project",
    Goal.LEARN_SKILLS: "learn new skills",
    Goal.COMPETITION: "enter a competition",
    Goal.SOLVE_PROBLEM: "solve a problem",
    Goal.SIDE_HUSTLE: "start a side hustle",
}

SOLUTION_LABELS = {
    "ai_model": "AI model",
    "api_service": "API service",
    "iot_project": "IoT project",
}

GOAL_WEIGHTS: dict[Goal, dict[str, float]] = {
    Goal.PORTFOLIO_PROJECT: {
        "originality": 0.4,
        "value": 0.3,
        "complexity": 0.2,
        "social_impact": 0.1,
    },
    Goal.LEARN_SKILLS: {"complexity": 0.4, "value": 0.3, "originality": 0.2, "social_impact": 0.1},
    Goal.COMPETITION: {"originality": 0.5, "complexity": 0.3, "value": 0.2},
    Goal.SOLVE_PROBLEM: {"social_impact": 0.5, "value": 0.4, "originality": 0.1},
    Goal.SIDE_HUSTLE: {"market_potential": 0.4, "business_viability": 0.4, "value": 0.2},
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
    matches = [_to_match(candidate, profile, query) for candidate in eligible]
    matches.sort(key=lambda m: (m.match_score, m.problem_space.created_at), reverse=True)
    return MatchOutcome(matches=matches, relaxed=relaxed)


def _to_match(
    problem_space: ProblemSpace, profile: DeveloperProfile, query: RelevanceQuery | None
) -> MatchedProblemSpace:
    terms = query.terms if query else []
    similarity = _similarity(problem_space, query) if query and terms else None
    liked_type = _liked_solution_type(problem_space, profile)

    base = similarity * MAX_SCORE if similarity is not None else _goal_score(problem_space, profile)
    bonus = SOLUTION_TYPE_BONUS if liked_type else 0.0
    reasons = [
        *_goal_reasons(problem_space, profile.goals),
        *_relevance_reasons(problem_space, terms, similarity),
        *_time_reasons(problem_space, profile),
        *_solution_type_reasons(liked_type),
    ]
    return MatchedProblemSpace(problem_space, min(base + bonus, MAX_SCORE), reasons)


def _goal_score(problem_space: ProblemSpace, profile: DeveloperProfile) -> float:
    scores = _scores(problem_space)
    if not profile.goals:
        return float(scores["value"])
    per_goal = [
        sum(weight * scores[name] for name, weight in GOAL_WEIGHTS[goal].items())
        for goal in profile.goals
    ]
    return sum(per_goal) / len(per_goal)


def _liked_solution_type(problem_space: ProblemSpace, profile: DeveloperProfile) -> str | None:
    liked = {project_type.value for project_type in profile.project_types}
    suggested = problem_space.solution_type.potential_solution_types
    return next((solution for solution in suggested if solution in liked), None)


def _goal_reasons(problem_space: ProblemSpace, goals: list[Goal]) -> list[str]:
    scores = _scores(problem_space)
    return [
        f"Fits your goal to {GOAL_LABELS[goal]}: "
        + ", ".join(f"{name.replace('_', ' ')} {scores[name]}/10" for name in GOAL_BANDS[goal])
        for goal in goals
        if _fits_goals(problem_space, [goal])
    ]


def _relevance_reasons(
    problem_space: ProblemSpace, terms: list[str], similarity: float | None
) -> list[str]:
    if similarity is not None:
        return [f"Related to your interests (similarity {similarity:.2f})"]
    mentioned = [term for term in terms if _mentions_any(problem_space, [term])]
    return [f"Mentions {', '.join(mentioned)}"] if mentioned else []


def _time_reasons(problem_space: ProblemSpace, profile: DeveloperProfile) -> list[str]:
    needed = _hours_needed(problem_space, profile)
    available = _hours_available(profile)
    if not needed:
        return []
    fit = "within" if needed <= available else "a little over"
    return [f"About {needed} hours, {fit} the {available} you have"]


def _solution_type_reasons(liked_type: str | None) -> list[str]:
    if liked_type is None:
        return []
    label = SOLUTION_LABELS.get(liked_type, liked_type.replace("_", " "))
    return [f"Suggested solution: {label}, which you like building"]


def _fits_time(
    problem_space: ProblemSpace, profile: DeveloperProfile, settings: MatchSettings
) -> bool:
    needed = _hours_needed(problem_space, profile)
    available = _hours_available(profile)
    return needed <= settings.max_work_hours and needed <= available * TIME_MARGIN


def _hours_available(profile: DeveloperProfile) -> int:
    return profile.available_hours_per_week * profile.project_duration_weeks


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
