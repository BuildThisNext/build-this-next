from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.dependencies import get_fetch_firestore_data_use_case
from app.application.use_cases.firestore.fetch_firestore_data_use_case import (
    FetchFirestoreDataUseCase,
)

router = APIRouter()


@router.get("/data")
async def fetch_firestore_data(
    path: str = Query(
        ...,
        description="The path to the Firestore document or collection (e.g., 'raw-news/some-document-id' or 'problem-spaces').",
    ),
    use_case: FetchFirestoreDataUseCase = Depends(get_fetch_firestore_data_use_case),
) -> Any:
    """
    Fetch data from a specified Firestore path.
    """
    try:
        data = await use_case.execute(path)
        if data is None:
            raise HTTPException(status_code=404, detail="Document not found")
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
