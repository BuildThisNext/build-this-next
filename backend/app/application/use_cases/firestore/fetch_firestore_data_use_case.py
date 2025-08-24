from typing import Any
from app.domain.repositories.firestore_data_repository import IFirestoreDataRepository


class FetchFirestoreDataUseCase:
    def __init__(self, firestore_data_repository: IFirestoreDataRepository):
        self._firestore_data_repository = firestore_data_repository

    async def execute(self, path: str) -> Any:
        return await self._firestore_data_repository.get_data(path)
