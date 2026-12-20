from fastapi.testclient import TestClient

from app.api.dependencies import get_match_problem_spaces_use_case
from app.api.server import app
from app.application.use_cases.projects.match_problem_spaces_use_case import MatchResult
from app.domain.entities.developer_profile import DeveloperProfile
from app.domain.services.problem_space_matching import MatchedProblemSpace
from tests.builders import make_problem_space

REQUEST = {
    "developer_profile": {
        "skill_level": "advanced",
        "available_hours_per_week": 5,
        "project_duration_weeks": 4,
        "project_types": ["web_app"],
        "goals": ["learn_skills"],
        "interests": ["climate"],
    },
    "search_filters": {"industry_tags": ["energy"]},
    "pagination": {"page": 2, "limit": 1},
}


class StubMatchUseCase:
    def __init__(self, result: MatchResult):
        self.result = result
        self.calls: list[tuple] = []

    async def execute(self, profile, industry_tags=None, page=1, limit=10) -> MatchResult:
        self.calls.append((profile, industry_tags, page, limit))
        return self.result


def post_problem_spaces(use_case: StubMatchUseCase):
    app.dependency_overrides[get_match_problem_spaces_use_case] = lambda: use_case
    try:
        return TestClient(app).post("/api/projects/problem-spaces", json=REQUEST)
    finally:
        app.dependency_overrides.clear()


def test_passes_the_profile_tags_and_page_to_matching():
    use_case = StubMatchUseCase(MatchResult([], total_count=3, page=2, limit=1, relaxed=False))

    post_problem_spaces(use_case)

    [(profile, industry_tags, page, limit)] = use_case.calls
    assert isinstance(profile, DeveloperProfile)
    assert (industry_tags, page, limit) == (["energy"], 2, 1)


def test_returns_the_page_with_scores_reasoning_and_relaxed_flag():
    match = MatchedProblemSpace(
        make_problem_space(title="Flood alerts problem"),
        match_score=7.5,
        reasons=["Fits your goal", "About 60 hours"],
    )
    use_case = StubMatchUseCase(MatchResult([match], total_count=3, page=2, limit=1, relaxed=True))

    body = post_problem_spaces(use_case).json()

    assert (body["total_count"], body["page"], body["limit"], body["relaxed"]) == (3, 2, 1, True)
    [problem_space] = body["problem_spaces"]
    assert problem_space["title"] == "Flood alerts problem"
    assert problem_space["match_score"] == 7.5
    assert problem_space["reasoning"] == "Fits your goal. About 60 hours"


def test_responds_404_when_nothing_matches():
    use_case = StubMatchUseCase(MatchResult([], total_count=0, page=1, limit=10, relaxed=True))

    response = post_problem_spaces(use_case)

    assert response.status_code == 404
