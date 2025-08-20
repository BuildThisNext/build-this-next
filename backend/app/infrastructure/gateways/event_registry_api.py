from typing import List
import aiohttp
import logging
from datetime import datetime
from aiohttp import ClientTimeout

from app.domain.entities.news import NewsArticle
from app.domain.repositories.event_registry_gateway_repository import (
    IEventRegistryGateway,
)


logger = logging.getLogger(__name__)


class EventRegistryAPIError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class EventRegistryGateway(IEventRegistryGateway):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://eventregistry.org/api/v1"
        self.timeout = ClientTimeout(total=30)  # 30 seconds timeout

    async def get_news(self, keyword: str) -> List[NewsArticle]:
        """Get news articles containing the specified keyword."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/minuteStreamArticles",
                    json={
                        "query": {
                            "$query": {"lang": "eng", "keyword": keyword},
                            "$filter": {
                                "dataType": ["news", "pr", "blog"],
                                "startSourceRankPercentile": 0,
                                "endSourceRankPercentile": 50,
                            },
                        },
                        "recentActivityArticlesUpdatesAfterMinsAgo": 30,
                        "apiKey": self.api_key,
                    },
                    timeout=self.timeout,
                ) as response:
                    if response.status >= 400:
                        error_text = await response.text()
                        raise EventRegistryAPIError(f"HTTP error: {response.status} - {error_text}")

                    data = await response.json()

                    if not data or "recentActivityArticles" not in data:
                        raise EventRegistryAPIError("Invalid API response structure")

                    articles_data = data["recentActivityArticles"].get("activity", [])
                    return [NewsArticle.model_validate(article) for article in articles_data]

        except aiohttp.ClientError as e:
            logger.error(f"Request error occurred: {str(e)}")
            raise EventRegistryAPIError(f"Request error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            raise EventRegistryAPIError(f"Unexpected error: {str(e)}")

    async def fetch_articles(self) -> List[NewsArticle]:
        """Fetch recent news articles."""
        logger.info("Starting articles fetch")
        start_time = datetime.now()

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/minuteStreamArticles",
                    json={
                        "query": {
                            "$query": {"lang": "eng"},
                            "$filter": {
                                "dataType": ["news", "pr", "blog"],
                                "startSourceRankPercentile": 0,
                                "endSourceRankPercentile": 50,
                                "minSentiment": 0.5,
                                "maxSentiment": 1,
                            },
                        },
                        "recentActivityArticlesUpdatesAfterMinsAgo": 30,
                        "apiKey": self.api_key,
                    },
                    timeout=self.timeout,
                ) as response:
                    if response.status >= 400:
                        error_text = await response.text()
                        logger.error(f"HTTP error occurred: {response.status} - {error_text}")
                        raise EventRegistryAPIError(f"HTTP error: {response.status}")

                    data = await response.json()

                    if not data or "recentActivityArticles" not in data:
                        logger.error(f"API Response: {data}")
                        raise EventRegistryAPIError("Invalid API response structure")

                    articles_data = data["recentActivityArticles"].get("activity", [])
                    articles = [NewsArticle.model_validate(article) for article in articles_data]

                    duration = (datetime.now() - start_time).total_seconds() * 1000
                    logger.info(f"Retrieved {len(articles)} articles in {duration:.2f}ms")

                    return articles

        except aiohttp.ClientError as e:
            logger.error(f"Request error occurred: {str(e)}")
            raise EventRegistryAPIError(f"Request error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            raise EventRegistryAPIError(f"Unexpected error: {str(e)}")