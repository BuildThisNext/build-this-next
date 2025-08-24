from abc import ABC, abstractmethod
from typing import Any


class IFirestoreDataRepository(ABC):
    @abstractmethod
    async def get_data(self, path: str) -> Any:
        """
        Fetches a document or collection from Firestore based on the given path.
        """
        pass
