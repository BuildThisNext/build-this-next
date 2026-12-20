from typing import List
import time
import logging
import uuid
from datetime import datetime, timezone

from app.domain.entities.news import NewsArticle
from app.domain.repositories.event_registry_gateway_repository import IEventRegistryGateway
from app.domain.repositories.news_repository import INewsRepository

logger = logging.getLogger(__name__)


class PullNewsArticlesUseCase:
    """Use case for pulling news articles from external API and storing them."""
    
    def __init__(
        self,
        news_repository: INewsRepository,
        event_registry_gateway: IEventRegistryGateway,
    ):
        self.news_repository = news_repository
        self.event_registry_gateway = event_registry_gateway

    async def execute(self) -> List[NewsArticle]:
        """Pull news articles from the API and store them in repository."""
        start_time = time.time()
        logger.info("Starting news pull operation")
        
        try:
            # 1. Fetch articles from EventRegistry
            articles = await self.event_registry_gateway.fetch_articles()
            if not articles:
                logger.warning("No new articles found.")
                return []

            # 2. Add pull metadata to each article
            pull_id = str(uuid.uuid4())
            pulled_at = datetime.now(timezone.utc)
            for article in articles:
                article.pull_id = pull_id
                article.pulled_at = pulled_at

            # 3. Store raw articles in repository
            await self.news_repository.save_raw_articles(articles)
            
            duration = (time.time() - start_time) * 1000
            logger.info(f"News pull operation completed in {duration:.2f}ms")
            logger.info(f"Total articles fetched and stored: {len(articles)}")
            
            return articles
            
        except Exception as e:
            logger.error(f"Error during news pull operation: {str(e)}", exc_info=True)
            raise
