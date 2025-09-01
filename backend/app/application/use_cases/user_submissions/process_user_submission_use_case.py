from typing import Optional
import time
import logging
import uuid
from datetime import datetime

from app.domain.entities.news import ProblemSpace

from app.domain.repositories.news_repository import INewsRepository
from app.infrastructure.agents.user_submission_pipeline import UserSubmissionPipeline
from app.api.v1.schemas.user_submissions import UserProblemSpaceSubmission

logger = logging.getLogger(__name__)


class ProcessUserSubmissionUseCase:
    """Use case for processing user-submitted problem spaces using AI."""

    def __init__(
        self,
        news_repository: INewsRepository,
        user_submission_pipeline: UserSubmissionPipeline,
    ):
        self.news_repository = news_repository
        self.user_submission_pipeline = user_submission_pipeline

    async def execute(
        self, submission: UserProblemSpaceSubmission
    ) -> Optional[ProblemSpace]:
        """
        Process a user-submitted problem space through the AI agent pipeline.
        """
        start_time = time.time()
        logger.info("Starting user submission processing")

        try:
            # Create a mock article for the agent pipeline
            mock_article = self._create_mock_article(submission)

            # Process through specialized user submission pipeline
            problem_space = await self.user_submission_pipeline.process_user_submission(
                submission.model_dump(), mock_article
            )

            # Save problem space if processing was successful
            if problem_space:
                await self.news_repository.save_problem_space(
                    problem_space, mock_article
                )
                logger.info(
                    f"Successfully created problem space {problem_space.problem_space_id} from user submission"
                )
            else:
                logger.warning("No problem space extracted from user submission.")

            duration = (time.time() - start_time) * 1000
            logger.info(
                f"User submission processing completed in {duration:.2f}ms. "
                f"Extracted problem space: {'Yes' if problem_space else 'No'}"
            )

            return problem_space

        except Exception as e:
            logger.error(
                f"Error during user submission processing: {str(e)}", exc_info=True
            )
            raise

    def _create_mock_article(self, submission: UserProblemSpaceSubmission):
        """Create a mock article from user submission for agent pipeline processing."""
        from app.domain.entities.news import NewsArticle

        return NewsArticle(
            article_id=str(uuid.uuid4()),
            uri=str(uuid.uuid4()),
            lang="en",
            source={"dataType": "user_submission", "title": "User Submission"},
            title=submission.title,
            body=submission.description,
            url="",
            is_processed=False,
            pulled_at=datetime.now(),
            pull_id="user_submission",
        )
