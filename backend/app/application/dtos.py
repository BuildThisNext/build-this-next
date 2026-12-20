from pydantic import BaseModel
from datetime import datetime
from typing import List

class NewsDTO(BaseModel):
    keyword: str

class ProjectDTO(BaseModel):
    id: str
    user_id: str
    problem_statement: str
    project_ideas: List[str]
    created_at: datetime

class FeedbackDTO(BaseModel):
    id: str
    name: str
    email: str
    feedback_type: str
    message: str
    created_at: datetime