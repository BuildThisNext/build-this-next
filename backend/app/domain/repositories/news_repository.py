from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.agents import PipelineResult


class INewsRepository(ABC):
    @abstractmethod
    async def save_raw_articles(self, articles: List[NewsArticle]):
        pass

    @abstractmethod
    async def save_problem_space(
        self, problem_space: ProblemSpace, source_article: NewsArticle
    ):
        pass

    @abstractmethod
    async def save_pipeline_results(
        self, pipeline_result: PipelineResult, article_id: str
    ):
        """Save intermediate or final pipeline results for a single article."""
        pass

    @abstractmethod
    async def mark_article_as_processed(self, article_id: str):
        """Mark a single article as processed in the database."""
        pass

    @abstractmethod
    async def get_articles_by_processed_status(
        self, is_processed: bool, page: int, page_size: int
    ) -> Tuple[List[NewsArticle], int]:
        """Retrieve articles based on their processed status with pagination."""
        pass

    @abstractmethod
    async def get_next_unprocessed_article(self) -> Optional[NewsArticle]:
        """Retrieve the next unprocessed article in LIFO order."""
        pass
