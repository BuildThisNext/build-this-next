from typing import List
from app.application.dtos import FeedbackDTO
from app.domain.entities.feedback import Feedback
from app.domain.repositories.feedback_repository import IFeedbackRepository


class FeedbackService:
    def __init__(self, feedback_repository: IFeedbackRepository):
        self.feedback_repository = feedback_repository

    async def save_feedback(self, feedback_data: FeedbackDTO) -> Feedback:
        allowed_types = {"suggestion", "bug", "feature", "other"}
        if feedback_data.feedback_type not in allowed_types:
            raise ValueError(f"Invalid feedback_type: {feedback_data.feedback_type}")
        feedback = Feedback(
            id=feedback_data.id,
            name=feedback_data.name,
            email=feedback_data.email,
            feedback_type=feedback_data.feedback_type,
            message=feedback_data.message,
            created_at=feedback_data.created_at,
        )
        return await self.feedback_repository.save(feedback)

    async def get_all_feedback(self) -> List[Feedback]:
        return await self.feedback_repository.get_all()
