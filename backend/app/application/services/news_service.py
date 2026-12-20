from typing import List
import time
import logging

from app.application.dtos import NewsDTO
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.repositories.event_registry_gateway_repository import (
    IEventRegistryGateway,
)
from app.domain.repositories.news_repository import INewsRepository



logger = logging.getLogger(__name__)


class NewsService:
    def __init__(
        self,
        news_repository: INewsRepository,
        event_registry_gateway: IEventRegistryGateway,
    ):
        self.news_repository = news_repository
        self.event_registry_gateway = event_registry_gateway

    async def get_news(self, news_dto: NewsDTO) -> List[NewsArticle]:
        news = await self.event_registry_gateway.get_news(news_dto.keyword)
        # Store the fetched news articles
        await self.news_repository.save_raw_articles(news)
        return news



    async def pull_news(self) -> List[NewsArticle]:
        """Pull news articles from the API and store them in Firestore."""
        start_time = time.time()
        logger.info("Starting news pull operation")
        
        try:
            # 1. Fetch articles from EventRegistry
            articles = await self.event_registry_gateway.fetch_articles()
            if not articles:
                logger.warning("No new articles found.")
                return []

            # 2. Store raw articles in Firestore
            await self.news_repository.save_raw_articles(articles)
            
            duration = (time.time() - start_time) * 1000
            logger.info("News pull operation completed in %.2fms", duration)
            logger.info("Total articles fetched and stored: %d", len(articles))
            
            return articles
            
        except Exception as e:
            logger.error("Error during news pull operation: %s", str(e), exc_info=True)
            raise
    
    async def process_news(self, articles: List[NewsArticle]) -> List[ProblemSpace]:
        """
        Process news articles into problem spaces using langchain.
        If articles not provided, retrieves the latest batch from Firestore.
        """
        start_time = time.time()
        logger.info("Starting news processing operation")
        
        try:
            # If articles not provided, retrieve latest from Firestore
            if articles is None:
                articles, batch_id = await self.news_repository.get_latest_articles()
                if not articles:
                    logger.warning("No articles found for processing.")
                    return []
                logger.info("Retrieved %d articles from batch %s for processing", len(articles), batch_id)
            
            # Process articles through agent pipeline to extract problem spaces
            logger.info("Processing %d articles to extract problem spaces", len(articles))
            # Note: This could use the ProcessNewsIntoProblemsUseCase for consistency
            problem_spaces: List[ProblemSpace] = []
            
            if not problem_spaces:
                logger.warning("No problem spaces were extracted.")
                return []
                
            # Store problem spaces in Firestore
            await self.news_repository.save_problem_spaces(problem_spaces, articles)
            
            duration = (time.time() - start_time) * 1000
            logger.info("News processing operation completed in %.2fms", duration)
            logger.info("Extracted %d problem spaces", len(problem_spaces))
            
            return problem_spaces
            
        except Exception as e:
            logger.error("Error during news processing operation: %s", str(e), exc_info=True)
            raise
