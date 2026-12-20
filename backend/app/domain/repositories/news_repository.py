from abc import ABC, abstractmethod

from app.domain.entities.agents import PipelineResult
from app.domain.entities.news import NewsArticle, ProblemSpace


class INewsRepository(ABC):
    @abstractmethod
    async def save_raw_articles(self, articles: list[NewsArticle]):
        pass

    @abstractmethod
    async def save_problem_space(self, problem_space: ProblemSpace, source_article: NewsArticle):
        pass

    @abstractmethod
    async def save_pipeline_results(self, pipeline_result: PipelineResult, article_id: str):
        """Save intermediate or final pipeline results for a single article."""
        pass

    @abstractmethod
    async def mark_article_as_processed(self, article_id: str):
        """Mark a single article as processed in the database."""
        pass

    @abstractmethod
    async def get_articles_by_processed_status(
        self, is_processed: bool, page: int, page_size: int
    ) -> tuple[list[NewsArticle], int]:
        """Retrieve articles based on their processed status with pagination."""
        pass

    @abstractmethod
    async def get_next_unprocessed_article(self) -> NewsArticle | None:
        """Retrieve the next unprocessed article in LIFO order."""
        pass

    @abstractmethod
    async def get_problem_spaces(
        self,
        skill_level: str,
        available_hours: int,
        project_duration_weeks: int,
        project_types: list[str],
        goals: list[str],
        interests: list[str],
        industry_tags: list[str] | None = None,
        page: int = 1,
        limit: int = 10,
    ) -> tuple[list[ProblemSpace], int]:
        """Retrieve problem spaces with filtering and pagination."""
        pass

    @abstractmethod
    async def get_matchable_problem_spaces(self) -> list[ProblemSpace]:
        """Every safety-approved, unclaimed Problem Space."""

    @abstractmethod
    async def claim_problem_space(self, problem_space_id: str) -> ProblemSpace:
        """Claim a problem space by moving it from problem-spaces to claimed collection."""
        pass
