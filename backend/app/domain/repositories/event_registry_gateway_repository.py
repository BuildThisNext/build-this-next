from abc import ABC, abstractmethod
from typing import List

from app.domain.entities.news import NewsArticle


class IEventRegistryGateway(ABC):
    @abstractmethod
    async def get_news(self, keyword: str) -> List[NewsArticle]:
        pass

    @abstractmethod
    async def fetch_articles(self) -> List[NewsArticle]:
        pass