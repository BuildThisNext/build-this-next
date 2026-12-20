import pytest
from pydantic import ValidationError

from app.api.v1.schemas.projects import DeveloperProfileSchema, PaginationSchema
from app.domain.entities.developer_profile import DeveloperProfile, Goal, ProjectType, SkillLevel


def test_developer_profile_schema_maps_to_the_domain_entity():
    schema = DeveloperProfileSchema.model_validate(
        {
            "skill_level": "novice",
            "available_hours_per_week": 10,
            "project_duration_weeks": 8,
            "project_types": ["web_app", "ai_model"],
            "goals": ["portfolio_project"],
            "interests": ["climate"],
        }
    )

    assert schema.to_domain() == DeveloperProfile(
        skill_level=SkillLevel.NOVICE,
        available_hours_per_week=10,
        project_duration_weeks=8,
        project_types=[ProjectType.WEB_APP, ProjectType.AI_MODEL],
        goals=[Goal.PORTFOLIO_PROJECT],
        interests=["climate"],
    )


@pytest.mark.parametrize("pagination", [{"page": 0}, {"limit": 0}, {"limit": 101}])
def test_pagination_rejects_out_of_range_values(pagination):
    with pytest.raises(ValidationError):
        PaginationSchema.model_validate(pagination)
