from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.dependencies import (
    get_pull_news_articles_use_case,
    get_process_news_into_problems_use_case,
    get_articles_use_case,
)
from app.api.v1.schemas.news import (
    NewsPullResponseSchema,
    PaginatedArticlesResponse,
    ProblemSpaceGenerationResponse,
)
from app.application.use_cases.news.pull_news_articles_use_case import (
    PullNewsArticlesUseCase,
)
from app.application.use_cases.news.process_news_into_problems_use_case import (
    ProcessNewsIntoProblemsUseCase,
)
from app.application.use_cases.news.get_articles_use_case import GetArticlesUseCase

router = APIRouter()


@router.get("/articles", response_model=PaginatedArticlesResponse)
async def get_articles_by_status(
    is_processed: bool,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    use_case: GetArticlesUseCase = Depends(get_articles_use_case),
):
    """
    Retrieve articles based on their processed status with pagination.
    """
    try:
        articles, total = await use_case.execute(
            is_processed=is_processed, page=page, page_size=page_size
        )
        return {"total": total, "page": page, "page_size": page_size, "items": articles}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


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


@router.post("/process", response_model=ProblemSpaceGenerationResponse)
async def process_news_articles(
    process_use_case: ProcessNewsIntoProblemsUseCase = Depends(
        get_process_news_into_problems_use_case
    ),
):
    """
    Process a single unprocessed news article into a problem space.
    This operates independently of the pull operation for better modularity.
    """
    try:
        problem_space = await process_use_case.execute()
        if problem_space:
            return {"success": True, "problem_space_id": problem_space.problem_space_id}
        else:
            raise HTTPException(status_code=500, detail="Failed to process article.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
