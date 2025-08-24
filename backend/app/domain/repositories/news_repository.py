from abc import ABC, abstractmethod
from typing import List, Tuple
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.agents import PipelineResult

class INewsRepository(ABC):

    @abstractmethod
    async def save_raw_articles(self, articles: List[NewsArticle]):
        pass

    @abstractmethod
    async def save_problem_spaces(self, problem_spaces: List[ProblemSpace], source_articles: List[NewsArticle]):
        pass
    
    @abstractmethod
    async def get_latest_articles(self) -> Tuple[List[NewsArticle], str]:
        """Retrieve the most recently stored articles and their batch ID."""
        pass

    @abstractmethod
    async def save_pipeline_results(self, pipeline_results: List[PipelineResult], batch_id: str):
        """Save intermediate or final pipeline results."""
        pass

