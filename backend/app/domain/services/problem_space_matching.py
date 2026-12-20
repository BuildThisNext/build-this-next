from dataclasses import dataclass, field

from app.domain.entities.developer_profile import DeveloperProfile
from app.domain.entities.news import ProblemSpace

TIME_MARGIN = 1.2


@dataclass(frozen=True)
class MatchSettings:
    relevance_threshold: float
    max_work_hours: int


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
) -> MatchOutcome:
    eligible = [
        candidate
        for candidate in candidates
        if candidate.content_safety.safety_approved and _fits_time(candidate, profile, settings)
    ]
    return MatchOutcome(matches=[MatchedProblemSpace(ps, match_score=0.0) for ps in eligible])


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
