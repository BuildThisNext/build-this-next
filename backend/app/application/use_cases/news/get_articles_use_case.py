from typing import List, Tuple
import logging

from app.domain.entities.news import NewsArticle
from app.domain.repositories.news_repository import INewsRepository

logger = logging.getLogger(__name__)


class GetArticlesUseCase:
    """Use case for retrieving articles based on their processed status."""

    def __init__(self, news_repository: INewsRepository):
        self.news_repository = news_repository

    async def execute(
        self, is_processed: bool, page: int, page_size: int
    ) -> Tuple[List[NewsArticle], int]:
        """
        Retrieve articles from the repository based on the is_processed flag.
        """
        logger.info(
            f"Executing GetArticlesUseCase for is_processed={is_processed}, page={page}, size={page_size}"
        )
        try:
            articles, total = await self.news_repository.get_articles_by_processed_status(
                is_processed=is_processed, page=page, page_size=page_size
            )
            logger.info(
                f"Found {len(articles)} articles (total: {total}) with is_processed={is_processed}"
            )
            return articles, total
        except Exception as e:
            logger.error(
                f"Error during GetArticlesUseCase execution: {str(e)}", exc_info=True
            )
            raise
