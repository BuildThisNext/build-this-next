from fastapi.testclient import TestClient

from app.api.dependencies import get_project_service
from app.api.server import app
from app.api.v1.schemas.projects import ProblemSpacesResponseSchema
from app.domain.entities.developer_profile import DeveloperProfile


class RecordingProjectService:
    def __init__(self):
        self.received_profile = None

    async def get_problem_spaces(self, developer_profile, search_filters, pagination):
        self.received_profile = developer_profile
        return ProblemSpacesResponseSchema(problem_spaces=[], total_count=0, page=1, limit=10)


def test_endpoint_passes_a_domain_developer_profile_to_the_service():
    service = RecordingProjectService()
    app.dependency_overrides[get_project_service] = lambda: service
    try:
        response = TestClient(app).post(
            "/api/projects/problem-spaces",
            json={
                "developer_profile": {
                    "skill_level": "advanced",
                    "available_hours_per_week": 5,
                    "project_duration_weeks": 4,
                    "project_types": ["web_app"],
                    "goals": ["learn_skills"],
                    "interests": [],
                }
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert isinstance(service.received_profile, DeveloperProfile)
