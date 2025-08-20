from typing import List
import time
import logging

from app.application.dtos import NewsDTO
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.repositories.event_registry_gateway_repository import (
    IEventRegistryGateway,
)
from app.domain.repositories.news_repository import INewsRepository
from app.domain.repositories.vertex_ai_gateway_repository import IVertexAIGateway


logger = logging.getLogger(__name__)


class NewsService:
    def __init__(
        self,
        news_repository: INewsRepository,
        event_registry_gateway: IEventRegistryGateway,
        vertex_ai_gateway: IVertexAIGateway,
    ):
        self.news_repository = news_repository
        self.event_registry_gateway = event_registry_gateway
        self.vertex_ai_gateway = vertex_ai_gateway

    async def get_news(self, news_dto: NewsDTO) -> List[NewsArticle]:
        news = await self.event_registry_gateway.get_news(news_dto.keyword)
        # Store the fetched news articles
        await self.news_repository.save_raw_articles(news)
        return news

    async def pull_and_process_news(self) -> List[NewsArticle]:
        """Pull news articles and process them to extract problem spaces."""
        start_time = time.time()
        logger.info("Starting news pull and process operation")

        try:
            # Pull news articles and store them
            articles = await self.pull_news()
            if not articles:
                return []

            # Process articles into problem spaces
            await self.process_news(articles)

            total_duration = (time.time() - start_time) * 1000
            logger.info(f"Total pull and process operation completed in {total_duration:.2f}ms")
            
            return articles
            
        except Exception as e:
            logger.error(f"Error during news pull and process operation: {str(e)}", exc_info=True)
            raise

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
            logger.info(f"News pull operation completed in {duration:.2f}ms")
            logger.info(f"Total articles fetched and stored: {len(articles)}")
            
            return articles
            
        except Exception as e:
            logger.error(f"Error during news pull operation: {str(e)}", exc_info=True)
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
                logger.info(f"Retrieved {len(articles)} articles from batch {batch_id} for processing")
            
            # Extract problem spaces using VertexAI
            logger.info(f"Processing {len(articles)} articles to extract problem spaces")
            processing_start = time.time()
            problem_spaces = await self.vertex_ai_gateway.extract_problem_spaces(articles)
            processing_duration = (time.time() - processing_start) * 1000
            logger.info(f"AI processing completed in {processing_duration:.2f}ms")
            
            if not problem_spaces:
                logger.warning("No problem spaces were extracted.")
                return []
                
            # Store problem spaces in Firestore
            await self.news_repository.save_problem_spaces(problem_spaces, articles)
            
            duration = (time.time() - start_time) * 1000
            logger.info(f"News processing operation completed in {duration:.2f}ms")
            logger.info(f"Extracted {len(problem_spaces)} problem spaces")
            
            return problem_spaces
            
        except Exception as e:
            logger.error(f"Error during news processing operation: {str(e)}", exc_info=True)
            raise
