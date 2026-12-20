import pytest

from app.domain.entities.developer_profile import Goal, ProjectType
from app.domain.services.problem_space_matching import (
    MatchSettings,
    RelevanceQuery,
    match_problem_spaces,
)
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


def test_goal_fit_includes_both_ends_of_a_band():
    profile = make_profile(goals=[Goal.SOLVE_PROBLEM])
    at_minimum = make_problem_space(title="At minimum", social_impact=6, value=6)
    at_maximum = make_problem_space(title="At maximum", social_impact=10, value=10)
    below = make_problem_space(title="Below the band", social_impact=5, value=10)

    outcome = match_problem_spaces([at_minimum, at_maximum, below], profile, SETTINGS)

    assert sorted(titles(outcome)) == ["At maximum", "At minimum"]


def test_goal_fit_applies_complexity_bands():
    profile = make_profile(goals=[Goal.COMPETITION])
    too_complex = make_problem_space(title="Too complex", originality=9, value=9, complexity=9)
    in_band = make_problem_space(title="Complexity in band", originality=9, value=9, complexity=8)

    outcome = match_problem_spaces([too_complex, in_band], profile, SETTINGS)

    assert titles(outcome) == ["Complexity in band"]


def test_goal_fit_requires_every_selected_goal():
    profile = make_profile(goals=[Goal.PORTFOLIO_PROJECT, Goal.SIDE_HUSTLE])
    portfolio_only = make_problem_space(
        title="Portfolio only", originality=8, value=8, market_potential=3
    )
    both = make_problem_space(title="Fits both goals", originality=8, value=8, market_potential=8)

    outcome = match_problem_spaces([portfolio_only, both], profile, SETTINGS)

    assert titles(outcome) == ["Fits both goals"]


def test_relevance_is_not_checked_without_interests_or_tags():
    unrelated = make_problem_space(primary_field="logistics", embeddings=[0.0, 1.0])

    outcome = match_problem_spaces(
        [unrelated], make_profile(), SETTINGS, RelevanceQuery(terms=[], embedding=[1.0, 0.0])
    )

    assert len(outcome.matches) == 1


def test_relevance_requires_similarity_at_or_above_the_threshold():
    query = RelevanceQuery(terms=["climate"], embedding=[1.0, 0.0])
    close = make_problem_space(title="Close to climate", embeddings=[0.9, 0.1])
    far = make_problem_space(title="Far from climate", embeddings=[0.1, 0.9])

    outcome = match_problem_spaces([close, far], make_profile(), SETTINGS, query)

    assert titles(outcome) == ["Close to climate"]


def test_relevance_falls_back_to_keywords_when_a_problem_space_has_no_embedding():
    query = RelevanceQuery(terms=["Energy"], embedding=[1.0, 0.0])
    tagged = make_problem_space(title="Tagged with energy", industry_tags=["energy"])
    untagged = make_problem_space(title="Not about energy", primary_field="health")

    outcome = match_problem_spaces([tagged, untagged], make_profile(), SETTINGS, query)

    assert titles(outcome) == ["Tagged with energy"]


def test_relevance_falls_back_to_keywords_when_the_query_has_no_embedding():
    query = RelevanceQuery(terms=["climate"])
    in_field = make_problem_space(title="Climate in field", embeddings=[0.0, 1.0])

    outcome = match_problem_spaces([in_field], make_profile(), SETTINGS, query)

    assert titles(outcome) == ["Climate in field"]


def test_relevance_falls_back_to_keywords_when_embedding_sizes_differ():
    query = RelevanceQuery(terms=["climate"], embedding=[1.0, 0.0, 0.0])
    older_model = make_problem_space(title="Older embedding", embeddings=[0.0, 1.0])

    outcome = match_problem_spaces([older_model], make_profile(), SETTINGS, query)

    assert titles(outcome) == ["Older embedding"]


def test_a_full_match_is_not_relaxed():
    outcome = match_problem_spaces([make_problem_space()], make_profile(), SETTINGS)

    assert not outcome.relaxed


def test_relaxes_to_safety_and_time_when_nothing_passes_every_check():
    profile = make_profile(goals=[Goal.SIDE_HUSTLE], interests=["robotics"])
    off_goal = make_problem_space(title="Off goal, in time", market_potential=2)
    over_time = make_problem_space(title="Off goal, over time", developer_hours={"novice": 500})
    unsafe = make_problem_space(title="Off goal and unsafe", safety_approved=False)
    query = RelevanceQuery(terms=profile.interests)

    outcome = match_problem_spaces([off_goal, over_time, unsafe], profile, SETTINGS, query)

    assert outcome.relaxed
    assert titles(outcome) == ["Off goal, in time"]


def scores(outcome) -> list[float]:
    return [match.match_score for match in outcome.matches]


def test_without_interests_the_goal_weighted_score_orders_matches():
    profile = make_profile(goals=[Goal.PORTFOLIO_PROJECT])
    plain = make_problem_space(title="Less original", originality=6, solution_types=["other"])
    original = make_problem_space(title="More original", originality=9, solution_types=["other"])

    outcome = match_problem_spaces([plain, original], profile, SETTINGS)

    assert titles(outcome) == ["More original", "Less original"]
    assert scores(outcome) == pytest.approx([7.4, 6.2])


def test_goal_weighted_scores_are_averaged_across_goals():
    profile = make_profile(goals=[Goal.PORTFOLIO_PROJECT, Goal.SOLVE_PROBLEM])
    problem_space = make_problem_space(originality=9, social_impact=8, solution_types=["other"])

    outcome = match_problem_spaces([problem_space], profile, SETTINGS)

    assert scores(outcome) == pytest.approx([(7.5 + 7.7) / 2])


def test_without_goals_the_value_score_is_the_base():
    problem_space = make_problem_space(value=6, solution_types=["other"])

    outcome = match_problem_spaces([problem_space], make_profile(), SETTINGS)

    assert scores(outcome) == pytest.approx([6.0])


def test_with_interests_similarity_is_the_base():
    query = RelevanceQuery(terms=["climate"], embedding=[1.0, 0.0])
    problem_space = make_problem_space(embeddings=[0.6, 0.8], solution_types=["other"])

    outcome = match_problem_spaces([problem_space], make_profile(), SETTINGS, query)

    assert scores(outcome) == pytest.approx([6.0])


def test_a_liked_solution_type_adds_a_bonus_without_excluding_others():
    profile = make_profile(project_types=[ProjectType.MOBILE_APP])
    liked = make_problem_space(title="Suggested as mobile", value=6, solution_types=["mobile_app"])
    other = make_problem_space(
        title="Suggested as hardware", value=6, solution_types=["hardware_device"]
    )

    outcome = match_problem_spaces([other, liked], profile, SETTINGS)

    assert titles(outcome) == ["Suggested as mobile", "Suggested as hardware"]
    assert scores(outcome) == pytest.approx([7.0, 6.0])


def test_the_match_score_is_capped_at_ten():
    profile = make_profile(project_types=[ProjectType.WEB_APP])
    problem_space = make_problem_space(value=10, solution_types=["web_app"])

    outcome = match_problem_spaces([problem_space], profile, SETTINGS)

    assert scores(outcome) == [10.0]


def test_ties_put_the_newest_problem_space_first():
    older = make_problem_space(title="Older problem", created_at="2026-01-01T00:00:00")
    newer = make_problem_space(title="Newer problem", created_at="2026-03-01T00:00:00")

    outcome = match_problem_spaces([older, newer], make_profile(), SETTINGS)

    assert titles(outcome) == ["Newer problem", "Older problem"]


def test_reasons_explain_goal_fit_time_and_a_liked_solution_type():
    profile = make_profile(
        goals=[Goal.SOLVE_PROBLEM], project_types=[ProjectType.MOBILE_APP], hours_per_week=10
    )
    problem_space = make_problem_space(
        social_impact=9, value=8, solution_types=["mobile_app"], developer_hours={"novice": 60}
    )

    [match] = match_problem_spaces([problem_space], profile, SETTINGS).matches

    assert match.reasons == [
        "Fits your goal to solve a problem: social impact 9/10, value 8/10",
        "About 60 hours, within the 80 you have",
        "Suggested solution: mobile app, which you like building",
    ]


def test_reasons_show_similarity_when_embeddings_decide_relevance():
    query = RelevanceQuery(terms=["climate"], embedding=[1.0, 0.0])
    problem_space = make_problem_space(embeddings=[0.6, 0.8], solution_types=["other"])

    [match] = match_problem_spaces([problem_space], make_profile(), SETTINGS, query).matches

    assert "Related to your interests (similarity 0.60)" in match.reasons


def test_reasons_name_the_matching_terms_when_keywords_decide_relevance():
    query = RelevanceQuery(terms=["Climate", "energy"])
    problem_space = make_problem_space(industry_tags=["energy"], solution_types=["other"])

    [match] = match_problem_spaces([problem_space], make_profile(), SETTINGS, query).matches

    assert "Mentions Climate, energy" in match.reasons
