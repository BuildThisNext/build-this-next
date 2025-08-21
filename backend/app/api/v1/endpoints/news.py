from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import get_pull_news_articles_use_case, get_process_news_into_problems_use_case
from app.api.v1.schemas.news import NewsPullResponseSchema
from app.application.use_cases.news.pull_news_articles_use_case import PullNewsArticlesUseCase
from app.application.use_cases.news.process_news_into_problems_use_case import ProcessNewsIntoProblemsUseCase

router = APIRouter()

@router.get("/pull", response_model=NewsPullResponseSchema)
async def pull_news_articles(
    pull_use_case: PullNewsArticlesUseCase = Depends(get_pull_news_articles_use_case),
):
    """
    Pull news articles from external API and store them.
    This is now separated from processing for better modularity.
    """
    try:
        articles = await pull_use_case.execute()
        message = f"News pull completed successfully. {len(articles)} articles fetched."
        return {"success": True, "message": message}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@router.post("/process", response_model=NewsPullResponseSchema)
async def process_news_articles(
    process_use_case: ProcessNewsIntoProblemsUseCase = Depends(get_process_news_into_problems_use_case),
):
    """
    Process the latest batch of news articles into problem spaces.
    This operates independently of the pull operation for better modularity.
    """
    try:
        problem_spaces = await process_use_case.execute()
        message = f"News processing completed successfully. {len(problem_spaces)} problem spaces extracted."
        return {"success": True, "message": message}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
