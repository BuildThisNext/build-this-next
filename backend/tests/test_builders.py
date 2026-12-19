from tests.builders import make_problem_space


def test_builder_makes_a_valid_safe_problem_space():
    problem_space = make_problem_space(originality=9, solution_types=["mobile_app"])

    assert problem_space.content_safety.safety_approved
    assert problem_space.value_identification.originality_score == 9
    assert problem_space.solution_type.potential_solution_types == ["mobile_app"]
