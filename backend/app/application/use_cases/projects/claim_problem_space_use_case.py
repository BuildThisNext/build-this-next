import logging
from app.domain.repositories.news_repository import INewsRepository
from app.domain.entities.news import ProblemSpace

logger = logging.getLogger(__name__)


class ClaimProblemSpaceUseCase:
    def __init__(self, news_repository: INewsRepository):
        self.news_repository = news_repository

    async def execute(self, problem_space_id: str) -> ProblemSpace:
        """
        Execute the use case to claim a problem space.

        Args:
            problem_space_id: The ID of the problem space to claim

        Returns:
            The claimed ProblemSpace entity

        Raises:
            ValueError: If the problem space is not found
        """
        logger.info(
            f"Executing ClaimProblemSpaceUseCase for problem space: {problem_space_id}"
        )

        try:
            claimed_problem_space = await self.news_repository.claim_problem_space(
                problem_space_id
            )

            logger.info(f"Successfully claimed problem space: {problem_space_id}")
            return claimed_problem_space

        except ValueError:
            logger.warning(f"Problem space not found: {problem_space_id}")
            raise
        except Exception as e:
            logger.error(
                f"Error claiming problem space {problem_space_id}: {str(e)}",
                exc_info=True,
            )
            raise
