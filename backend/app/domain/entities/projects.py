from pydantic import BaseModel
from datetime import datetime
from typing import List

class ProjectType(BaseModel):
    web: bool = False
    desktop: bool = False
    mobile: bool = False
    iot_robotics: bool = False

class ProjectRequirements(BaseModel):
    project_purpose: str
    project_duration: int
    hours_per_week: str
    project_types: ProjectType
    notes: str

class ProjectIdea(BaseModel):
    idea: str  

class Project(BaseModel):
    id: str
    user_id: str
    problem_statement: str
    project_ideas: List[ProjectIdea]
    created_at: datetime