from app.domain.services.problem_space_matching import MatchSettings, match_problem_spaces
from tests.builders import make_problem_space, make_profile

SETTINGS = MatchSettings(relevance_threshold=0.3, max_work_hours=1000)


def titles(outcome) -> list[str]:
    return [match.problem_space.title for match in outcome.matches]


def test_unsafe_problem_spaces_are_never_matched():
    unsafe = make_problem_space(title="Unsafe problem space", safety_approved=False)

    outcome = match_problem_spaces([unsafe], make_profile(), SETTINGS)

    assert outcome.matches == []


def test_time_allows_twenty_percent_over_the_available_hours():
    profile = make_profile(hours_per_week=10, weeks=8)
    within_margin = make_problem_space(title="Within the margin", developer_hours={"novice": 96})
    over_margin = make_problem_space(title="Over the margin", developer_hours={"novice": 97})

    outcome = match_problem_spaces([within_margin, over_margin], profile, SETTINGS)

    assert titles(outcome) == ["Within the margin"]


def test_time_uses_the_estimate_for_the_developers_skill_level():
    profile = make_profile(hours_per_week=10, weeks=8)
    novice_friendly = make_problem_space(developer_hours={"novice": 80, "amateur": 500})

    outcome = match_problem_spaces([novice_friendly], profile, SETTINGS)

    assert len(outcome.matches) == 1


def test_estimates_above_the_work_hours_limit_are_never_matched():
    profile = make_profile(hours_per_week=100, weeks=52)
    huge = make_problem_space(developer_hours={"novice": 1001})

    outcome = match_problem_spaces([huge], profile, SETTINGS)

    assert outcome.matches == []
