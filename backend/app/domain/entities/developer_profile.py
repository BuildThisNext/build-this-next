from enum import Enum

from pydantic import BaseModel, ConfigDict


class SkillLevel(str, Enum):
    AMATEUR = "amateur"
    NOVICE = "novice"
    ADVANCED = "advanced"


class Goal(str, Enum):
    PORTFOLIO_PROJECT = "portfolio_project"
    LEARN_SKILLS = "learn_skills"
    COMPETITION = "competition"
    SOLVE_PROBLEM = "solve_problem"
    SIDE_HUSTLE = "side_hustle"


class ProjectType(str, Enum):
    WEB_APP = "web_app"
    MOBILE_APP = "mobile_app"
    DESKTOP_APP = "desktop_app"
    IOT_PROJECT = "iot_project"
    ROBOTICS_PROJECT = "robotics_project"
    API_SERVICE = "api_service"
    AI_MODEL = "ai_model"
    HARDWARE_DEVICE = "hardware_device"
    OTHER = "other"


class DeveloperProfile(BaseModel):
    model_config = ConfigDict(frozen=True)

    skill_level: SkillLevel
    available_hours_per_week: int
    project_duration_weeks: int
    project_types: list[ProjectType]
    goals: list[Goal]
    interests: list[str]
