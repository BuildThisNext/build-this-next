from pydantic import BaseModel
from datetime import datetime

class Feedback(BaseModel):
    id: str
    name: str
    email: str
    feedback_type: str
    message: str
    created_at: datetime
