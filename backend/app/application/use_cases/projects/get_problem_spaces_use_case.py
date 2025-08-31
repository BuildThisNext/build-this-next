from typing import List, Tuple, Optional
import logging
from app.domain.entities.news import ProblemSpace
from app.domain.repositories.news_repository import INewsRepository
from app.api.v1.schemas.projects import (
    SkillLevel, Goal, ProjectType, DeveloperProfileSchema, 
    SearchFiltersSchema, PaginationSchema
)

logger = logging.getLogger(__name__)


class GetProblemSpacesUseCase:
    def __init__(self, news_repository: INewsRepository):
        self.news_repository = news_repository

    async def execute(
        self,
        developer_profile: DeveloperProfileSchema,
        search_filters: Optional[SearchFiltersSchema] = None,
        pagination: Optional[PaginationSchema] = None
    ) -> Tuple[List[ProblemSpace], int]:
        """
        Execute the use case to retrieve problem spaces matched to developer preferences.
        
        Returns:
            Tuple of (problem_spaces, total_count)
        """
        logger.info(f"Executing GetProblemSpacesUseCase for skill level: {developer_profile.skill_level}")
        
        # Extract parameters from developer profile
        skill_level = developer_profile.skill_level.value
        available_hours = developer_profile.available_hours_per_week
        project_duration_weeks = developer_profile.project_duration_weeks
        project_types = [pt.value for pt in developer_profile.project_types]
        goals = [goal.value for goal in developer_profile.goals]
        interests = developer_profile.interests
        
        # Extract search filters
        industry_tags = None
        if search_filters and search_filters.industry_tags:
            industry_tags = search_filters.industry_tags
        
        # Extract pagination with defaults
        page = 1
        limit = 10
        if pagination:
            limit = pagination.limit
        
        # Get problem spaces from repository
        problem_spaces, total_count = await self.news_repository.get_problem_spaces(
            skill_level=skill_level,
            available_hours=available_hours,
            project_duration_weeks=project_duration_weeks,
            project_types=project_types,
            goals=goals,
            interests=interests,
            industry_tags=industry_tags,
            page=page,
            limit=limit
        )
        
        # Apply matching and scoring logic
        scored_problem_spaces = self._score_and_filter_problem_spaces(
            problem_spaces, developer_profile, search_filters
        )
        
        logger.info(f"Retrieved {len(scored_problem_spaces)} problem spaces out of {total_count} total")
        
        return scored_problem_spaces, total_count

    def _score_and_filter_problem_spaces(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
        search_filters: Optional[SearchFiltersSchema]
    ) -> List[ProblemSpace]:
        """
        Score and filter problem spaces based on developer preferences.
        
        This method applies the scoring logic described in the schema:
        - portfolio_project → prioritize originality_score + moderate complexity
        - learn_skills → prioritize complexity matching skill level + educational value
        - competition → prioritize originality_score + moderate complexity_score 
        - solve_problem → prioritize social_impact_score + value_score
        - side_hustle → prioritize market_potential_score + business_viability_score
        """
        scored_spaces = []
        
        for problem_space in problem_spaces:
            # Calculate match score based on goals
            match_score = self._calculate_match_score(problem_space, developer_profile)
            
            # Filter by skill level and project duration
            if self._is_compatible_with_developer(problem_space, developer_profile):
                # Add match score to problem space (we'll need to extend the entity or create a wrapper)
                scored_spaces.append(problem_space)
        
        # Sort by match score (highest first)
        scored_spaces.sort(key=lambda ps: self._calculate_match_score(ps, developer_profile), reverse=True)
        
        return scored_spaces

    def _calculate_match_score(
        self, 
        problem_space: ProblemSpace, 
        developer_profile: DeveloperProfileSchema
    ) -> float:
        """Calculate a match score between problem space and developer profile."""
        score = 0.0
        
        # Base score from value identification
        value_id = problem_space.value_identification
        score += value_id.value_score * 0.2
        score += value_id.originality_score * 0.15
        score += value_id.social_impact_score * 0.15
        score += value_id.market_potential_score * 0.15
        score += value_id.business_viability_score * 0.15
        
        # Goal-based scoring
        for goal in developer_profile.goals:
            if goal == Goal.PORTFOLIO_PROJECT:
                score += value_id.originality_score * 0.3
                # Moderate complexity bonus
                complexity = problem_space.project_duration_estimator.complexity_score
                if 4 <= complexity <= 7:
                    score += 0.2
            elif goal == Goal.LEARN_SKILLS:
                # Match complexity to skill level
                complexity = problem_space.project_duration_estimator.complexity_score
                if developer_profile.skill_level == SkillLevel.AMATEUR and complexity <= 4:
                    score += 0.3
                elif developer_profile.skill_level == SkillLevel.NOVICE and 3 <= complexity <= 6:
                    score += 0.3
                elif developer_profile.skill_level == SkillLevel.ADVANCED and complexity >= 5:
                    score += 0.3
            elif goal == Goal.COMPETITION:
                score += value_id.originality_score * 0.3
                complexity = problem_space.project_duration_estimator.complexity_score
                if 4 <= complexity <= 7:
                    score += 0.2
            elif goal == Goal.SOLVE_PROBLEM:
                score += value_id.social_impact_score * 0.3
                score += value_id.value_score * 0.2
            elif goal == Goal.SIDE_HUSTLE:
                score += value_id.market_potential_score * 0.3
                score += value_id.business_viability_score * 0.2
        
        # Project type compatibility
        solution_types = problem_space.solution_type.potential_solution_types
        for project_type in developer_profile.project_types:
            if project_type.value in solution_types:
                score += 0.2
        
        # Interest matching (simple keyword matching)
        interests = developer_profile.interests
        problem_field = problem_space.problem_field.primary_field.lower()
        for interest in interests:
            if interest.lower() in problem_field:
                score += 0.1
        
        return min(score, 10.0)  # Cap at 10.0

    def _is_compatible_with_developer(
        self, 
        problem_space: ProblemSpace, 
        developer_profile: DeveloperProfileSchema
    ) -> bool:
        """Check if problem space is compatible with developer's constraints."""
        # Check project duration compatibility
        total_hours_needed = problem_space.project_duration_estimator.developer_hours.get(
            developer_profile.skill_level.value, 0
        )
        
        available_total_hours = (
            developer_profile.available_hours_per_week * 
            developer_profile.project_duration_weeks
        )
        
        # Allow some flexibility (within 20% of available time)
        return total_hours_needed <= available_total_hours * 1.2
