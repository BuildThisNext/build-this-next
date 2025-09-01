from typing import List, Tuple, Optional
import logging
import numpy as np
from app.domain.entities.news import ProblemSpace
from app.domain.repositories.news_repository import INewsRepository
from app.infrastructure.embedding.embedding_service import EmbeddingService
from app.core.config import settings
from app.api.v1.schemas.projects import (
    SkillLevel,
    Goal,
    DeveloperProfileSchema,
    SearchFiltersSchema,
    PaginationSchema,
)

logger = logging.getLogger(__name__)


class GoalScoreRanges:
    """Defines score ranges for different goals to filter problem spaces."""

    RANGES = {
        Goal.PORTFOLIO_PROJECT: {
            "originality_score": {"min": 5, "max": 10},
            "complexity_score": {"min": 3, "max": 9},
            "value_score": {"min": 5, "max": 10},
        },
        Goal.LEARN_SKILLS: {
            "complexity_score": {"min": 2, "max": 9},
            "value_score": {"min": 4, "max": 10},
        },
        Goal.COMPETITION: {
            "originality_score": {"min": 5, "max": 10},
            "complexity_score": {"min": 3, "max": 8},
            "value_score": {"min": 5, "max": 10},
        },
        Goal.SOLVE_PROBLEM: {
            "social_impact_score": {"min": 6, "max": 10},
            "value_score": {"min": 6, "max": 10},
        },
        Goal.SIDE_HUSTLE: {
            "market_potential_score": {"min": 6, "max": 10},
            "business_viability_score": {"min": 5, "max": 10},
        },
    }


class GoalSortingWeights:
    """Defines sorting weights for different goals to prioritize relevant scores."""

    WEIGHTS = {
        Goal.PORTFOLIO_PROJECT: {
            "originality_score": 0.4,      # High weight for originality
            "value_score": 0.3,            # Good value for portfolio
            "complexity_score": 0.2,       # Moderate complexity
            "social_impact_score": 0.1,    # Some social impact
        },
        Goal.LEARN_SKILLS: {
            "complexity_score": 0.4,       # High weight for learning complexity
            "value_score": 0.3,            # Good value for learning
            "originality_score": 0.2,      # Some originality for learning
            "social_impact_score": 0.1,    # Some social impact
        },
        Goal.COMPETITION: {
            "originality_score": 0.5,      # Very high weight for originality
            "complexity_score": 0.3,       # Good complexity for competition
            "value_score": 0.2,            # Some value
        },
        Goal.SOLVE_PROBLEM: {
            "social_impact_score": 0.5,    # Very high weight for social impact
            "value_score": 0.4,            # High value for problem solving
            "originality_score": 0.1,      # Some originality
        },
        Goal.SIDE_HUSTLE: {
            "market_potential_score": 0.4,     # High weight for market potential
            "business_viability_score": 0.4,   # High weight for business viability
            "value_score": 0.2,                # Some value
        },
    }


class GetProblemSpacesUseCase:
    def __init__(
        self,
        news_repository: INewsRepository,
        embedding_service: Optional[EmbeddingService] = None,
    ):
        self.news_repository = news_repository
        self.embedding_service = embedding_service

    async def execute(
        self,
        developer_profile: DeveloperProfileSchema,
        search_filters: Optional[SearchFiltersSchema] = None,
        pagination: Optional[PaginationSchema] = None,
    ) -> Tuple[List[ProblemSpace], int]:
        """
        Execute the use case to retrieve problem spaces matched to developer preferences.

        Returns:
            Tuple of (problem_spaces, total_count)
        """
        logger.info(
            f"Executing GetProblemSpacesUseCase for skill level: {developer_profile.skill_level}"
        )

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
        limit = 50  # Reasonable default for pagination
        if pagination:
            page = pagination.page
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
            limit=limit,
        )

        # Apply combined filtering and scoring logic
        filtered_problem_spaces = self._apply_combined_filtering(
            problem_spaces, developer_profile
        )

        # If no results found, try with relaxed filtering
        if not filtered_problem_spaces:
            logger.info("No problem spaces found with strict filtering, trying with relaxed criteria...")
            filtered_problem_spaces = self._apply_relaxed_filtering(
                problem_spaces, developer_profile
            )

        # Apply semantic search if embeddings and search terms are available
        if search_filters and (search_filters.industry_tags or developer_profile.interests):
            filtered_problem_spaces = await self._apply_semantic_search(
                filtered_problem_spaces, developer_profile, search_filters
            )

        # Apply goal-based sorting to prioritize relevant scores for user's goals
        filtered_problem_spaces = self._apply_goal_based_sorting(
            filtered_problem_spaces, developer_profile
        )

        logger.info(
            f"Retrieved {len(filtered_problem_spaces)} problem spaces out of {total_count} total"
        )

        return filtered_problem_spaces, total_count

    def _apply_goal_based_sorting(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
    ) -> List[ProblemSpace]:
        """
        Apply goal-based sorting to prioritize problem spaces based on user's goals.
        This ensures the most relevant scores for each goal are prioritized.
        """
        if not problem_spaces:
            return problem_spaces

        logger.info(f"Applying goal-based sorting to {len(problem_spaces)} problem spaces")
        logger.info(f"User goals: {[goal.value for goal in developer_profile.goals]}")

        # Calculate goal-based scores for each problem space
        scored_spaces = []
        for problem_space in problem_spaces:
            goal_score = self._calculate_goal_based_sorting_score(problem_space, developer_profile)
            scored_spaces.append((problem_space, goal_score))

        # Sort by goal-based score (highest first)
        scored_spaces.sort(key=lambda x: x[1], reverse=True)

        # Extract sorted problem spaces
        sorted_spaces = [ps for ps, score in scored_spaces]

        # Log some sample scores for debugging
        if scored_spaces:
            top_score = scored_spaces[0][1]
            bottom_score = scored_spaces[-1][1]
            logger.info(f"Goal-based sorting scores - Top: {top_score:.3f}, Bottom: {bottom_score:.3f}")
            
            # Log top 3 problem spaces for debugging
            for i, (ps, score) in enumerate(scored_spaces[:3]):
                logger.info(f"Top {i+1}: {ps.problem_space_id} - Score: {score:.3f}")

        return sorted_spaces

    def _calculate_goal_based_sorting_score(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> float:
        """
        Calculate a goal-based sorting score that prioritizes the most relevant scores
        for the user's selected goals.
        """
        total_score = 0.0
        value_id = problem_space.value_identification
        complexity = problem_space.project_duration_estimator.complexity_score

        # Calculate weighted score for each goal
        for goal in developer_profile.goals:
            goal_score = self._calculate_single_goal_sorting_score(goal, value_id, complexity)
            total_score += goal_score

        # Normalize by number of goals
        if developer_profile.goals:
            total_score /= len(developer_profile.goals)

        return total_score

    def _calculate_single_goal_sorting_score(
        self, goal: Goal, value_id, complexity: int
    ) -> float:
        """
        Calculate sorting score for a single goal using weighted score components.
        """
        if goal not in GoalSortingWeights.WEIGHTS:
            return 0.0

        weights = GoalSortingWeights.WEIGHTS[goal]
        score = 0.0

        # Use a mapping to reduce cognitive complexity
        score_mapping = {
            "originality_score": value_id.originality_score,
            "value_score": value_id.value_score,
            "complexity_score": complexity,
            "social_impact_score": value_id.social_impact_score,
            "market_potential_score": value_id.market_potential_score,
            "business_viability_score": value_id.business_viability_score,
        }

        # Apply weights to relevant scores
        for score_type, weight in weights.items():
            if score_type in score_mapping:
                score += score_mapping[score_type] * weight

        return score

    def _generate_goal_based_reasoning(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> str:
        """
        Generate reasoning for why a problem space is well-suited for the user's goals.
        """
        reasoning_parts = []
        value_id = problem_space.value_identification
        complexity = problem_space.project_duration_estimator.complexity_score

        for goal in developer_profile.goals:
            goal_reasoning = self._get_goal_specific_reasoning(goal, value_id, complexity)
            reasoning_parts.extend(goal_reasoning)

        if not reasoning_parts:
            reasoning_parts.append("Well-balanced scores across all criteria")
            
        return "; ".join(reasoning_parts)

    def _get_goal_specific_reasoning(
        self, goal: Goal, value_id, complexity: int
    ) -> List[str]:
        """
        Get reasoning for a specific goal to reduce cognitive complexity.
        """
        reasoning_handlers = {
            Goal.PORTFOLIO_PROJECT: self._get_portfolio_reasoning,
            Goal.LEARN_SKILLS: self._get_learn_skills_reasoning,
            Goal.COMPETITION: self._get_competition_reasoning,
            Goal.SOLVE_PROBLEM: self._get_solve_problem_reasoning,
            Goal.SIDE_HUSTLE: self._get_side_hustle_reasoning,
        }
        
        handler = reasoning_handlers.get(goal)
        return handler(value_id, complexity) if handler else []

    def _get_portfolio_reasoning(self, value_id, complexity: int) -> List[str]:
        """Get reasoning for portfolio project goal."""
        reasoning = []
        if value_id.originality_score >= 7:
            reasoning.append(f"High originality ({value_id.originality_score}/10) perfect for portfolio")
        if value_id.value_score >= 7:
            reasoning.append(f"Strong value proposition ({value_id.value_score}/10)")
        return reasoning

    def _get_learn_skills_reasoning(self, value_id, complexity: int) -> List[str]:
        """Get reasoning for learn skills goal."""
        reasoning = []
        if 3 <= complexity <= 7:
            reasoning.append(f"Optimal complexity ({complexity}/10) for skill development")
        if value_id.value_score >= 6:
            reasoning.append(f"High learning value ({value_id.value_score}/10)")
        return reasoning

    def _get_competition_reasoning(self, value_id, complexity: int) -> List[str]:
        """Get reasoning for competition goal."""
        reasoning = []
        if value_id.originality_score >= 8:
            reasoning.append(f"Exceptional originality ({value_id.originality_score}/10) for competition")
        if complexity >= 5:
            reasoning.append(f"Challenging complexity ({complexity}/10)")
        return reasoning

    def _get_solve_problem_reasoning(self, value_id, complexity: int) -> List[str]:
        """Get reasoning for solve problem goal."""
        reasoning = []
        if value_id.social_impact_score >= 8:
            reasoning.append(f"High social impact ({value_id.social_impact_score}/10)")
        if value_id.value_score >= 7:
            reasoning.append(f"Strong problem-solving value ({value_id.value_score}/10)")
        return reasoning

    def _get_side_hustle_reasoning(self, value_id, complexity: int) -> List[str]:
        """Get reasoning for side hustle goal."""
        reasoning = []
        if value_id.market_potential_score >= 7:
            reasoning.append(f"High market potential ({value_id.market_potential_score}/10)")
        if value_id.business_viability_score >= 7:
            reasoning.append(f"Strong business viability ({value_id.business_viability_score}/10)")
        return reasoning

    def _apply_combined_filtering(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
    ) -> List[ProblemSpace]:
        """
        Apply combined filtering using AND logic:
        1. Safety approval (basic requirement)
        2. Goal-based score range filtering  
        3. Project type compatibility
        4. Time constraint compatibility
        """
        filtered_spaces = []
        total_spaces = len(problem_spaces)
        
        logger.info(f"Applying combined filtering to {total_spaces} problem spaces")

        for problem_space in problem_spaces:
            # Check safety first (basic requirement)
            if not self._is_safety_approved(problem_space):
                logger.info(f"Problem space {problem_space.problem_space_id} failed safety approval")
                continue
                
            # Check goal-based filtering
            if not self._passes_goal_based_filtering(problem_space, developer_profile):
                logger.info(f"Problem space {problem_space.problem_space_id} failed goal-based filtering")
                continue
                
            # Check project type compatibility
            if not self._passes_project_type_filtering(problem_space, developer_profile):
                logger.info(f"Problem space {problem_space.problem_space_id} failed project type filtering")
                continue
                
            # Check time compatibility
            if not self._is_compatible_with_developer(problem_space, developer_profile):
                logger.info(f"Problem space {problem_space.problem_space_id} failed time compatibility")
                continue

            filtered_spaces.append(problem_space)

        logger.info(f"Combined filtering: {total_spaces} -> {len(filtered_spaces)} problem spaces")
        
        if len(filtered_spaces) == 0:
            logger.warning("No problem spaces passed filtering. This may indicate overly restrictive criteria.")
            # Log a sample of the scores to help debug
            if problem_spaces:
                sample = problem_spaces[0]
                logger.info(f"Sample problem space scores - Originality: {sample.value_identification.originality_score}, "
                          f"Complexity: {sample.project_duration_estimator.complexity_score}, "
                          f"Value: {sample.value_identification.value_score}")
        
        return filtered_spaces

    def _apply_relaxed_filtering(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
    ) -> List[ProblemSpace]:
        """
        Apply relaxed filtering when strict filtering returns no results.
        Only applies basic safety and time compatibility checks.
        """
        filtered_spaces = []
        total_spaces = len(problem_spaces)
        
        logger.info(f"Applying relaxed filtering to {total_spaces} problem spaces")

        for problem_space in problem_spaces:
            # Check safety first (basic requirement)
            if not self._is_safety_approved(problem_space):
                logger.info(f"Problem space {problem_space.problem_space_id} failed safety approval")
                continue
                
            # Check time compatibility (still important)
            if not self._is_compatible_with_developer(problem_space, developer_profile):
                logger.info(f"Problem space {problem_space.problem_space_id} failed time compatibility")
                continue

            filtered_spaces.append(problem_space)

        logger.info(f"Relaxed filtering: {total_spaces} -> {len(filtered_spaces)} problem spaces")
        return filtered_spaces

    def _passes_goal_based_filtering(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> bool:
        """Check if problem space meets score requirements for all goals."""
        for goal in developer_profile.goals:
            if not self._passes_single_goal_filtering(problem_space, goal):
                logger.info(f"Problem space {problem_space.problem_space_id} failed goal filtering for: {goal.value}")
                return False
        return True

    def _passes_single_goal_filtering(
        self, problem_space: ProblemSpace, goal: Goal
    ) -> bool:
        """Check if problem space meets score requirements for a single goal."""
        if goal not in GoalScoreRanges.RANGES:
            return True  # If no ranges defined, pass through

        ranges = GoalScoreRanges.RANGES[goal]
        value_id = problem_space.value_identification
        duration_estimator = problem_space.project_duration_estimator

        # Use a mapping to reduce cognitive complexity
        score_mapping = {
            "originality_score": value_id.originality_score,
            "complexity_score": duration_estimator.complexity_score,
            "value_score": value_id.value_score,
            "social_impact_score": value_id.social_impact_score,
            "market_potential_score": value_id.market_potential_score,
            "business_viability_score": value_id.business_viability_score,
        }

        # Check each score range
        for score_name, range_config in ranges.items():
            if score_name not in score_mapping:
                continue
                
            score_value = score_mapping[score_name]
            if not (range_config["min"] <= score_value <= range_config["max"]):
                logger.info(
                    f"Problem space {problem_space.problem_space_id} failed {goal.value} goal: "
                    f"{score_name}={score_value} not in range [{range_config['min']}, {range_config['max']}]"
                )
                return False

        return True

    def _passes_project_type_filtering(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> bool:
        """Check if problem space supports at least one of the developer's preferred project types."""
        solution_types = problem_space.solution_type.potential_solution_types
        developer_types = [pt.value for pt in developer_profile.project_types]

        # Check if there's any overlap
        has_match = any(dev_type in solution_types for dev_type in developer_types)
        
        if not has_match:
            logger.info(
                f"Problem space {problem_space.problem_space_id} project type mismatch: "
                f"requested={developer_types}, available={solution_types}"
            )
        
        return has_match

    def _is_safety_approved(self, problem_space: ProblemSpace) -> bool:
        """Check if problem space is safety approved."""
        return problem_space.content_safety.safety_approved

    async def _apply_semantic_search(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
        search_filters: SearchFiltersSchema,
    ) -> List[ProblemSpace]:
        """
        Apply semantic search using embeddings for industry tags and interests.
        Returns problem spaces sorted by semantic similarity.
        """
        if not problem_spaces:
            return problem_spaces

        # Prepare search terms
        search_terms = []
        if search_filters.industry_tags:
            search_terms.extend(search_filters.industry_tags)
        if developer_profile.interests:
            search_terms.extend(developer_profile.interests)

        if not search_terms:
            return problem_spaces

        # Filter problem spaces that have embeddings
        problem_spaces_with_embeddings = [
            ps for ps in problem_spaces if ps.problem_field.embeddings is not None
        ]

        if not problem_spaces_with_embeddings:
            logger.warning(
                "No problem spaces with embeddings found for semantic search"
            )
            return problem_spaces

        # Calculate semantic similarity scores
        scored_spaces = []
        for problem_space in problem_spaces_with_embeddings:
            similarity_score = await self._calculate_semantic_similarity(
                problem_space, search_terms
            )
            scored_spaces.append((problem_space, similarity_score))

        # Sort by similarity score (highest first) and filter by threshold
        scored_spaces.sort(key=lambda x: x[1], reverse=True)

        # Filter by similarity threshold (0.3 is a reasonable threshold)
        threshold = 0.3
        filtered_spaces = [ps for ps, score in scored_spaces if score >= threshold]

        # If no spaces meet the threshold, return original list
        if not filtered_spaces:
            logger.info(
                "No problem spaces met semantic similarity threshold, returning original list"
            )
            return problem_spaces

        logger.info(
            f"Semantic search filtered {len(problem_spaces)} to {len(filtered_spaces)} problem spaces"
        )
        return filtered_spaces

    async def _calculate_semantic_similarity(
        self, problem_space: ProblemSpace, search_terms: List[str]
    ) -> float:
        """
        Calculate semantic similarity between problem space and search terms using embeddings.
        Uses cosine similarity between problem space embeddings and search term embeddings.
        """
        if not problem_space.problem_field.embeddings:
            return 0.0

        # If we have embedding service, use proper cosine similarity
        if self.embedding_service:
            try:
                # Generate embeddings for search terms
                search_text = " ".join(search_terms)
                search_embeddings = (
                    await self.embedding_service.generate_embeddings_for_text(
                        search_text
                    )
                )

                # Get problem space embeddings
                problem_embeddings = problem_space.problem_field.embeddings

                # Calculate cosine similarity
                similarity = self._cosine_similarity(
                    problem_embeddings, search_embeddings
                )
                return similarity

            except Exception as e:
                logger.warning(
                    f"Failed to calculate embedding similarity: {e}, falling back to text similarity"
                )
                return self._calculate_text_similarity_fallback(
                    problem_space, search_terms
                )

        # Fallback to text-based similarity if no embedding service
        return self._calculate_text_similarity_fallback(problem_space, search_terms)

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            return 0.0

        # Convert to numpy arrays for efficient calculation
        v1 = np.array(vec1)
        v2 = np.array(vec2)

        # Calculate cosine similarity
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)

        if norm_v1 == 0 or norm_v2 == 0:
            return 0.0

        return dot_product / (norm_v1 * norm_v2)

    def _calculate_text_similarity_fallback(
        self, problem_space: ProblemSpace, search_terms: List[str]
    ) -> float:
        """Calculate text-based similarity as fallback when embeddings are not available."""
        # Text-based similarity (fallback)
        problem_text = (
            f"{problem_space.problem_field.primary_field} "
            f"{' '.join(problem_space.problem_field.secondary_fields)} "
            f"{' '.join(problem_space.problem_field.industry_tags)}"
        ).lower()

        search_text = " ".join(search_terms).lower()

        # Calculate text similarity
        return self._calculate_text_similarity(problem_text, search_text)

    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate Jaccard similarity between two text strings."""
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union)

    def _score_and_filter_problem_spaces(
        self,
        problem_spaces: List[ProblemSpace],
        developer_profile: DeveloperProfileSchema,
    ) -> List[ProblemSpace]:
        """
        Score and filter problem spaces based on developer preferences.

        This method applies the scoring logic described in the schema:
        - portfolio_project -> prioritize originality_score + moderate complexity
        - learn_skills -> prioritize complexity matching skill level + educational value
        - competition -> prioritize originality_score + moderate complexity_score
        - solve_problem -> prioritize social_impact_score + value_score
        - side_hustle -> prioritize market_potential_score + business_viability_score
        """
        scored_spaces = []

        for problem_space in problem_spaces:
            # Filter by skill level and project duration
            if self._is_compatible_with_developer(problem_space, developer_profile):
                # Add match score to problem space (we'll need to extend the entity or create a wrapper)
                scored_spaces.append(problem_space)

        # Sort by match score (highest first)
        scored_spaces.sort(
            key=lambda ps: self._calculate_match_score(ps, developer_profile),
            reverse=True,
        )

        return scored_spaces

    def _calculate_match_score(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> float:
        """Calculate a match score between problem space and developer profile."""
        score = 0.0

        # Base score from value identification
        score += self._calculate_base_score(problem_space)
        
        # Goal-based scoring
        score += self._calculate_goal_based_score(problem_space, developer_profile)
        
        # Project type compatibility
        score += self._calculate_project_type_score(problem_space, developer_profile)
        
        # Interest matching
        score += self._calculate_interest_score(problem_space, developer_profile)

        return min(score, 10.0)  # Cap at 10.0

    def _calculate_base_score(self, problem_space: ProblemSpace) -> float:
        """Calculate base score from value identification."""
        value_id = problem_space.value_identification
        return (
            value_id.value_score * 0.2 +
            value_id.originality_score * 0.15 +
            value_id.social_impact_score * 0.15 +
            value_id.market_potential_score * 0.15 +
            value_id.business_viability_score * 0.15
        )

    def _calculate_goal_based_score(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> float:
        """Calculate goal-based scoring."""
        score = 0.0
        value_id = problem_space.value_identification
        complexity = problem_space.project_duration_estimator.complexity_score
        
        for goal in developer_profile.goals:
            score += self._calculate_single_goal_score(goal, value_id, complexity, developer_profile.skill_level)
        
        return score

    def _calculate_single_goal_score(
        self, goal: Goal, value_id, complexity: int, skill_level: SkillLevel
    ) -> float:
        """Calculate score for a single goal."""
        if goal == Goal.PORTFOLIO_PROJECT:
            return self._calculate_portfolio_project_score(value_id, complexity)
        elif goal == Goal.LEARN_SKILLS:
            return self._calculate_learn_skills_score(complexity, skill_level)
        elif goal == Goal.COMPETITION:
            return self._calculate_competition_score(value_id, complexity)
        elif goal == Goal.SOLVE_PROBLEM:
            return self._calculate_solve_problem_score(value_id)
        elif goal == Goal.SIDE_HUSTLE:
            return self._calculate_side_hustle_score(value_id)
        return 0.0

    def _calculate_portfolio_project_score(self, value_id, complexity: int) -> float:
        """Calculate score for portfolio project goal."""
        score = value_id.originality_score * 0.3
        if 4 <= complexity <= 7:
            score += 0.2
        return score

    def _calculate_learn_skills_score(self, complexity: int, skill_level: SkillLevel) -> float:
        """Calculate score for learn skills goal."""
        # Define complexity ranges for each skill level
        skill_level_ranges = {
            SkillLevel.AMATEUR: (0, 4),  # 0 to 4 complexity
            SkillLevel.NOVICE: (3, 6),   # 3 to 6 complexity
            SkillLevel.ADVANCED: (5, float('inf'))  # 5+ complexity
        }
        
        if skill_level in skill_level_ranges:
            min_complexity, max_complexity = skill_level_ranges[skill_level]
            if min_complexity <= complexity <= max_complexity:
                return 0.3
        
        return 0.0

    def _calculate_competition_score(self, value_id, complexity: int) -> float:
        """Calculate score for competition goal."""
        score = value_id.originality_score * 0.3
        if 4 <= complexity <= 7:
            score += 0.2
        return score

    def _calculate_solve_problem_score(self, value_id) -> float:
        """Calculate score for solve problem goal."""
        return value_id.social_impact_score * 0.3 + value_id.value_score * 0.2

    def _calculate_side_hustle_score(self, value_id) -> float:
        """Calculate score for side hustle goal."""
        return value_id.market_potential_score * 0.3 + value_id.business_viability_score * 0.2

    def _calculate_project_type_score(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> float:
        """Calculate project type compatibility score."""
        score = 0.0
        solution_types = problem_space.solution_type.potential_solution_types
        for project_type in developer_profile.project_types:
            if project_type.value in solution_types:
                score += 0.2
        return score

    def _calculate_interest_score(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> float:
        """Calculate interest matching score."""
        score = 0.0
        interests = developer_profile.interests
        problem_field = problem_space.problem_field.primary_field.lower()
        for interest in interests:
            if interest.lower() in problem_field:
                score += 0.1
        return score

    def _is_compatible_with_developer(
        self, problem_space: ProblemSpace, developer_profile: DeveloperProfileSchema
    ) -> bool:
        """Check if problem space is compatible with developer's constraints."""
        # Check project duration compatibility
        total_hours_needed = (
            problem_space.project_duration_estimator.developer_hours.get(
                developer_profile.skill_level.value, 0
            )
        )

        # Validate against maximum work hours limit
        if total_hours_needed > settings.MAX_WORK_HOURS_LIMIT:
            logger.info(
                f"Problem space {problem_space.problem_space_id} exceeds maximum work hours limit: "
                f"{total_hours_needed} > {settings.MAX_WORK_HOURS_LIMIT}"
            )
            return False

        available_total_hours = (
            developer_profile.available_hours_per_week
            * developer_profile.project_duration_weeks
        )

        # Allow some flexibility (within 20% of available time)
        return total_hours_needed <= available_total_hours * 1.2
