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

    def __init__(self, news_repository: INewsRepository, agent_pipeline: AgentPipeline):
        self.news_repository = news_repository
        self.agent_pipeline = agent_pipeline

    async def execute(self) -> List[ProblemSpace]:
        """
        Process news articles into problem spaces using AI agent pipeline.
        It fetches and processes one article at a time in a LIFO manner.
        """
        start_time = time.time()
        logger.info("Starting news processing operation with agent pipeline")

        processed_problem_spaces = []

        while True:
            try:
                # 1. Fetch the next unprocessed article
                next_article_data = (
                    await self.news_repository.get_next_unprocessed_article()
                )
                if not next_article_data:
                    logger.info("No more unprocessed articles to process.")
                    break

                article, batch_id = next_article_data
                logger.info(
                    f"Processing article {article.article_id} from batch {batch_id}"
                )

                # 2. Create agent input for the single article
                agent_input = AgentInput(
                    article=article,
                    previous_results={},
                    batch_id=batch_id,
                    article_index=0,  # Index is 0 as we process one at a time
                )

                # 3. Process through agent pipeline
                pipeline_results = await self.agent_pipeline.process_batch(
                    [agent_input]
                )

                # 4. Convert successful results to problem spaces
                problem_spaces = self.agent_pipeline.pipeline_results_to_problem_spaces(
                    pipeline_results
                )

                # 5. Save problem space and mark article as processed
                if problem_spaces:
                    problem_space = problem_spaces[0]
                    await self.news_repository.save_problem_space(
                        problem_space, article
                    )
                    processed_problem_spaces.append(problem_space)
                    logger.info(
                        f"Successfully created problem space {problem_space.id} from article {article.article_id}"
                    )
                else:
                    logger.warning(
                        f"No problem space extracted from article {article.article_id}."
                    )

                # 6. Mark article as processed regardless of outcome to prevent reprocessing
                await self.news_repository.mark_article_as_processed(article.article_id)

            except Exception as e:
                logger.error(
                    f"Error during single article processing: {str(e)}", exc_info=True
                )
                # Decide if we should break the loop or continue with the next article
                break

        duration = (time.time() - start_time) * 1000
        logger.info(
            f"News processing operation completed in {duration:.2f}ms. "
            f"Extracted {len(processed_problem_spaces)} problem spaces."
        )

        return processed_problem_spaces
