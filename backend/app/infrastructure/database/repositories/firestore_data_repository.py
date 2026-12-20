import logging
from typing import Any, List
from google.cloud.firestore_v1.async_client import AsyncClient
from app.domain.repositories.firestore_data_repository import IFirestoreDataRepository

logger = logging.getLogger(__name__)


class FirestoreDataRepository(IFirestoreDataRepository):
    def __init__(self, db: AsyncClient):
        self._db = db

    async def get_data(self, path: str) -> Any:
        """
        Fetches a document or collection from Firestore based on the given path.

        """
        path_parts = [part for part in path.split("/") if part]
        if not path_parts:
            return None

        # Even segments -> document, Odd segments -> collection
        logger.info(f"Fetching document from path: {path}")
        doc_ref = self._db.document(path)
        doc = await doc_ref.get()
        if doc.exists:
            return doc.to_dict()
        return None
