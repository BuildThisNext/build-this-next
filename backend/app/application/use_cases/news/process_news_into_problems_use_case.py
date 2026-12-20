from typing import Optional
import time
import logging

from app.domain.entities.news import ProblemSpace
from app.domain.entities.agents import AgentInput
from app.domain.repositories.news_repository import INewsRepository
from app.infrastructure.agents.agent_pipeline import AgentPipeline

logger = logging.getLogger(__name__)


class ProcessNewsIntoProblemsUseCase:
    """Use case for processing news articles into problem spaces using AI."""

    def __init__(self, news_repository: INewsRepository, agent_pipeline: AgentPipeline):
        self.news_repository = news_repository
        self.agent_pipeline = agent_pipeline

    async def execute(self) -> Optional[ProblemSpace]:
        """
        Process a single news article into a problem space using AI agent pipeline.
        It fetches and processes one article at a time in a LIFO manner.
        """
        start_time = time.time()
        logger.info("Starting single news article processing operation")

        try:
            # 1. Fetch the next unprocessed article
            article = await self.news_repository.get_next_unprocessed_article()
            if not article:
                logger.info("No unprocessed articles to process.")
                return None

            logger.info(
                f"Processing article {article.article_id} from pull {article.pull_id}"
            )

            # 2. Create agent input for the single article
            agent_input = AgentInput(
                article=article,
                previous_results={},
                batch_id=article.pull_id if article.pull_id is not None else "",
                article_index=0,
            )

            # 3. Process through agent pipeline
            pipeline_result = await self.agent_pipeline.process_article(agent_input)

            # 4. Convert successful result to a problem space
            problem_space = None
            if pipeline_result:
                problem_spaces = self.agent_pipeline.pipeline_results_to_problem_spaces(
                    [pipeline_result]
                )
                if problem_spaces:
                    problem_space = problem_spaces[0]

            # 5. Save problem space and mark article as processed
            if problem_space:
                await self.news_repository.save_problem_space(problem_space, article)
                logger.info(
                    f"Successfully created problem space {problem_space.problem_space_id} from article {article.article_id}"
                )
            else:
                logger.warning(
                    f"No problem space extracted from article {article.article_id}."
                )

            # 6. Mark article as processed regardless of outcome to prevent reprocessing
            await self.news_repository.mark_article_as_processed(article.article_id)

            duration = (time.time() - start_time) * 1000
            logger.info(
                f"Single article processing completed in {duration:.2f}ms. "
                f"Extracted problem space: {'Yes' if problem_space else 'No'}"
            )

            return problem_space

        except Exception as e:
            logger.error(
                f"Error during single article processing: {str(e)}", exc_info=True
            )
            # Re-raise the exception to be handled by the caller (e.g., scheduler)
            raise
