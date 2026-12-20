from abc import ABC, abstractmethod
from typing import List
from app.domain.entities.feedback import Feedback

class IFeedbackRepository(ABC):
    @abstractmethod
    async def save(self, feedback: Feedback) -> Feedback:
        pass

    @abstractmethod
    async def get_all(self) -> List[Feedback]:
        pass
