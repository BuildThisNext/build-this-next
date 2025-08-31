from typing import List, Optional
from fastapi import HTTPException
from app.application.dtos import ProjectDTO
from app.domain.entities.projects import Project, ProjectIdea
from app.domain.entities.news import ProblemSpace
from app.domain.repositories.project_repository import IProjectRepository
from app.domain.repositories.news_repository import INewsRepository
from app.infrastructure.embedding.embedding_service import EmbeddingService
from app.application.use_cases.projects.get_problem_spaces_use_case import (
    GetProblemSpacesUseCase,
)
from app.application.use_cases.projects.claim_problem_space_use_case import (
    ClaimProblemSpaceUseCase,
)
from app.api.v1.schemas.projects import (
    DeveloperProfileSchema,
    SearchFiltersSchema,
    PaginationSchema,
    ProblemSpaceResponseSchema,
    ProblemSpacesResponseSchema,
    ClaimProblemSpaceRequestSchema,
    ClaimProblemSpaceResponseSchema,
    Goal,
)


class ProjectService:
    def __init__(
        self,
        project_repository: IProjectRepository,
        news_repository: INewsRepository,
        embedding_service: Optional[EmbeddingService] = None,
    ):
        self.project_repository = project_repository
        self.news_repository = news_repository
        self.embedding_service = embedding_service
        self.get_problem_spaces_use_case = GetProblemSpacesUseCase(
            news_repository, embedding_service
        )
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

    async def get_problem_spaces(
        self,
        developer_profile: DeveloperProfileSchema,
        search_filters: Optional[SearchFiltersSchema] = None,
        pagination: Optional[PaginationSchema] = None,
    ) -> ProblemSpacesResponseSchema:
        """
        Get problem spaces matched to developer preferences.

        Returns:
            ProblemSpacesResponseSchema with matched problem spaces
        """
        # Use default pagination if none provided
        if pagination is None:
            pagination = PaginationSchema()

        # Execute use case
        problem_spaces, total_count = await self.get_problem_spaces_use_case.execute(
            developer_profile, search_filters, pagination
        )

        # Return 404 if no problem spaces found
        if not problem_spaces:
            raise HTTPException(
                status_code=404,
                detail="No problem spaces found matching your criteria. Try adjusting your skill level, project duration, or goals.",
            )

        # Convert to response schema
        response_problem_spaces = self._convert_to_response_schema(
            problem_spaces, developer_profile
        )

        return ProblemSpacesResponseSchema(
            problem_spaces=response_problem_spaces,
            total_count=total_count,
            page=1,
            limit=pagination.limit,
        )

    async def claim_problem_space(
        self, request: ClaimProblemSpaceRequestSchema
    ) -> ClaimProblemSpaceResponseSchema:
        """
        Claim a problem space by moving it from problem-spaces to claimed collection.

        Returns:
            ClaimProblemSpaceResponseSchema with claimed problem space details
        """
        try:
            claimed_problem_space = await self.claim_problem_space_use_case.execute(
                request.problem_space_id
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

    def _convert_to_response_schema(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
    ) -> List[ProblemSpaceResponseSchema]:
        """Convert problem spaces to response schema format."""
        response_problem_spaces = []

        for problem_space in problem_spaces:
            # Calculate match score for response
            match_score = self.get_problem_spaces_use_case._calculate_match_score(
                problem_space, developer_profile
            )

            # Generate reasoning for the match
            reasoning = self._generate_match_reasoning(
                problem_space, developer_profile, match_score
            )

            response_problem_space = ProblemSpaceResponseSchema(
                problem_space_id=problem_space.problem_space_id,
                title=problem_space.title,
                created_at=problem_space.created_at,
                problem_identification=problem_space.problem_identification.model_dump(),
                problem_field=problem_space.problem_field.model_dump(),
                content_safety=problem_space.content_safety.model_dump(),
                value_identification=problem_space.value_identification.model_dump(),
                solution_type=problem_space.solution_type.model_dump(),
                project_duration_estimator=problem_space.project_duration_estimator.model_dump(),
                match_score=match_score,
                reasoning=reasoning,
            )
            response_problem_spaces.append(response_problem_space)

        return response_problem_spaces

    def _generate_match_reasoning(
        self,
        problem_space: ProblemSpace,
        developer_profile: DeveloperProfileSchema,
        match_score: float,
    ) -> str:
        """Generate reasoning for why this problem space matches the developer profile."""
        reasoning_parts = []

        # Add goal-based reasoning
        reasoning_parts.extend(
            self._get_goal_based_reasoning(problem_space, developer_profile)
        )

        # Add project type compatibility
        project_type_reasoning = self._get_project_type_reasoning(
            problem_space, developer_profile
        )
        if project_type_reasoning:
            reasoning_parts.append(project_type_reasoning)

        # Add interest matching
        interest_reasoning = self._get_interest_reasoning(
            problem_space, developer_profile
        )
        if interest_reasoning:
            reasoning_parts.append(interest_reasoning)

        if not reasoning_parts:
            reasoning_parts.append("Good overall match based on your profile")

        return ". ".join(reasoning_parts) + f" (Match score: {match_score:.1f}/10)"

    def _get_goal_based_reasoning(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> List[str]:
        """Get reasoning based on developer goals."""
        reasoning_parts = []

        for goal in developer_profile.goals:
            goal_reasoning = self._get_single_goal_reasoning(problem_space, goal)
            if goal_reasoning:
                reasoning_parts.append(goal_reasoning)

        return reasoning_parts

    def _get_single_goal_reasoning(
        self, problem_space: ProblemSpace, goal: Goal
    ) -> Optional[str]:
        """Get reasoning for a single goal."""
        if goal.value == "portfolio_project":
            return self._get_portfolio_project_reasoning(problem_space)
        elif goal.value == "learn_skills":
            return self._get_learn_skills_reasoning(problem_space)
        elif goal.value == "solve_problem":
            return self._get_solve_problem_reasoning(problem_space)
        elif goal.value == "side_hustle":
            return self._get_side_hustle_reasoning(problem_space)
        return None

    def _get_portfolio_project_reasoning(
        self, problem_space: ProblemSpace
    ) -> Optional[str]:
        """Get reasoning for portfolio project goal."""
        if problem_space.value_identification.originality_score >= 7:
            return "High originality score makes it great for portfolio"
        return None

    def _get_learn_skills_reasoning(self, problem_space: ProblemSpace) -> Optional[str]:
        """Get reasoning for learn skills goal."""
        complexity = problem_space.project_duration_estimator.complexity_score
        if 3 <= complexity <= 6:
            return "Moderate complexity perfect for skill development"
        return None

    def _get_solve_problem_reasoning(
        self, problem_space: ProblemSpace
    ) -> Optional[str]:
        """Get reasoning for solve problem goal."""
        if problem_space.value_identification.social_impact_score >= 7:
            return "High social impact aligns with problem-solving goals"
        return None

    def _get_side_hustle_reasoning(self, problem_space: ProblemSpace) -> Optional[str]:
        """Get reasoning for side hustle goal."""
        if problem_space.value_identification.market_potential_score >= 7:
            return "Strong market potential for side hustle"
        return None

    def _get_project_type_reasoning(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> Optional[str]:
        """Get reasoning based on project type compatibility."""
        solution_types = problem_space.solution_type.potential_solution_types
        matching_types = [
            pt.value
            for pt in developer_profile.project_types
            if pt.value in solution_types
        ]

        if matching_types:
            return f"Supports your preferred project types: {', '.join(matching_types)}"

        return None

    def _get_interest_reasoning(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> Optional[str]:
        """Get reasoning based on interest matching."""
        interests = developer_profile.interests
        problem_field = problem_space.problem_field.primary_field.lower()
        matching_interests = [
            interest for interest in interests if interest.lower() in problem_field
        ]

        if matching_interests:
            return f"Matches your interests: {', '.join(matching_interests)}"

        return None
