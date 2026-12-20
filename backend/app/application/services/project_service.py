from fastapi import HTTPException
from app.application.dtos import ProjectDTO
from app.domain.entities.projects import Project, ProjectIdea
from app.domain.repositories.project_repository import IProjectRepository
from app.domain.repositories.news_repository import INewsRepository
from app.application.use_cases.projects.claim_problem_space_use_case import (
    ClaimProblemSpaceUseCase,
)
from app.api.v1.schemas.projects import (
    ClaimProblemSpaceResponseSchema,
)


class ProjectService:
    def __init__(
        self,
        project_repository: IProjectRepository,
        news_repository: INewsRepository,
    ):
        self.project_repository = project_repository
        self.news_repository = news_repository
        self.claim_problem_space_use_case = ClaimProblemSpaceUseCase(news_repository)

    def save_project(self, project_data: ProjectDTO) -> Project:
        # Convert string ideas to ProjectIdea objects
        project_ideas = [ProjectIdea(idea=idea) for idea in project_data.project_ideas]

        project = Project(
            id=project_data.id,
            user_id=project_data.user_id,
            problem_statement=project_data.problem_statement,
            project_ideas=project_ideas,
            created_at=project_data.created_at,
        )
        return self.project_repository.save(project)

    async def claim_problem_space(
        self, problem_space_id: str
    ) -> ClaimProblemSpaceResponseSchema:
        """
        Claim a problem space by moving it from problem-spaces to claimed collection.

        Returns:
            ClaimProblemSpaceResponseSchema with claimed problem space details
        """
        try:
            claimed_problem_space = await self.claim_problem_space_use_case.execute(
                problem_space_id
            )

            # Get the claimed_at timestamp from the data
            claimed_at = getattr(
                claimed_problem_space, "claimed_at", claimed_problem_space.updated_at
            )

            return ClaimProblemSpaceResponseSchema(
                problem_space_id=claimed_problem_space.problem_space_id,
                title=claimed_problem_space.title,
                claimed_at=str(claimed_at),
                message="Problem space claimed successfully",
            )

        except ValueError as e:
            raise HTTPException(
                status_code=404, detail=f"Problem space not found: {str(e)}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Failed to claim problem space: {str(e)}"
            )
