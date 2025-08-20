from pydantic import BaseModel

class ProjectTypeSchema(BaseModel):
    web: bool = False
    desktop: bool = False
    mobile: bool = False
    iot_robotics: bool = False

class ProjectRequirementsSchema(BaseModel):
    project_purpose: str
    project_duration: int
    hours_per_week: str
    project_types: ProjectTypeSchema
    notes: str

class ProjectIdeaSchema(BaseModel):
    idea: str 
