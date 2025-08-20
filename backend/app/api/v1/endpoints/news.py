from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import get_news_service
from app.api.v1.schemas.news import NewsPullResponseSchema
from app.application.services.news_service import NewsService

router = APIRouter()

@router.get("/pull", response_model=NewsPullResponseSchema)
async def manual_news_pull(
    news_service: NewsService = Depends(get_news_service),
):
    try:
        await news_service.pull_and_process_news()
        return {"success": True, "message": "News pull initiated successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
