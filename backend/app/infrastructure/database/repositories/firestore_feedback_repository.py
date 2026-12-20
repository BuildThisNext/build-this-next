from typing import List
from google.cloud.firestore_v1.async_client import AsyncClient
from app.domain.entities.feedback import Feedback
from app.domain.repositories.feedback_repository import IFeedbackRepository

class FirestoreFeedbackRepository(IFeedbackRepository):
    def __init__(self, db: AsyncClient):
        self._db = db

    async def save(self, feedback: Feedback) -> Feedback:
        feedback_ref = self._db.collection("feedback").document(feedback.id)
        await feedback_ref.set(feedback.model_dump())
        return feedback

    async def get_all(self) -> List[Feedback]:
        feedback_refs = self._db.collection("feedback").stream()
        feedback_list = []
        async for doc in feedback_refs:
            feedback_data = doc.to_dict()
            if feedback_data is not None:
                feedback_data["id"] = doc.id
                try:
                    feedback_list.append(Feedback.model_validate(feedback_data))
                except Exception as e:
                    # Log the error and skip malformed documents
                    print(f"Error creating Feedback from document {doc.id}: {e}")
                    continue
        return feedback_list
