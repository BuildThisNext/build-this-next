from pydantic import BaseModel
from typing import List


class FeedbackRequestSchema(BaseModel):
    name: str
    email: str
    feedback_type: str
    message: str


class FeedbackResponseSchema(BaseModel):
    id: str
    name: str
    email: str
    feedback_type: str
    message: str
    created_at: str
    status_message: str = "Feedback submitted successfully"


class FeedbackListResponseSchema(BaseModel):
    feedback: List[FeedbackResponseSchema]
    total_count: int
