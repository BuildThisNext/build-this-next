from typing import List, Optional
import time
import logging

from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.agents import AgentInput
from app.domain.repositories.news_repository import INewsRepository
from app.infrastructure.agents.agent_pipeline import AgentPipeline

logger = logging.getLogger(__name__)


class ProcessNewsIntoProblemsUseCase:
    """Use case for processing news articles into problem spaces using AI."""
    
    def __init__(
        self,
        news_repository: INewsRepository,
        agent_pipeline: AgentPipeline
    ):
        self.news_repository = news_repository
        self.agent_pipeline = agent_pipeline

    async def execute(self, articles: Optional[List[NewsArticle]] = None) -> List[ProblemSpace]:
        """
        Process news articles into problem spaces using AI agent pipeline.
        If articles not provided, retrieves the latest batch from repository.
        """
        start_time = time.time()
        logger.info("Starting news processing operation with agent pipeline")
        
        try:
            # If articles not provided, retrieve latest from repository
            if articles is None:
                articles, batch_id = await self.news_repository.get_latest_articles()
                if not articles:
                    logger.warning("No articles found for processing.")
                    return []
                logger.info("Retrieved %d articles from batch %s for processing", len(articles), batch_id)
            else:
                # Generate batch ID for provided articles
                batch_id = f"batch_{int(time.time())}"
            
            # Create agent inputs for batch processing
            logger.info("Processing %d articles through agent pipeline", len(articles))
            agent_inputs = []
            
            for index, article in enumerate(articles):
                agent_input = AgentInput(
                    article=article,
                    previous_results={},
                    batch_id=batch_id,
                    article_index=index
                )
                agent_inputs.append(agent_input)
            
            # Process through agent pipeline
            pipeline_results = await self.agent_pipeline.process_batch(agent_inputs)
            
            # Convert successful results to problem spaces
            problem_spaces = self.agent_pipeline.pipeline_results_to_problem_spaces(pipeline_results)
            
            if not problem_spaces:
                logger.warning("No problem spaces were extracted from the articles.")
                return []
            
            # Store problem spaces in repository
            await self.news_repository.save_problem_spaces(problem_spaces, articles)
            
            duration = (time.time() - start_time) * 1000
            logger.info("News processing operation completed in %.2fms", duration)
            logger.info("Extracted %d problem spaces from %d articles", len(problem_spaces), len(articles))
            
            # Log processing statistics
            successful_count = sum(1 for r in pipeline_results if r.is_successful())
            safe_count = sum(1 for r in pipeline_results if r.get_safety_approved())
            
            logger.info(
                "Processing statistics: %d successful, %d passed safety check, %d final problem spaces",
                successful_count, safe_count, len(problem_spaces)
            )
            
            return problem_spaces
            
        except Exception as e:
            logger.error("Error during news processing operation: %s", str(e), exc_info=True)
            raise
