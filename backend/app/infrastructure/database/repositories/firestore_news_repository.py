from datetime import datetime
from typing import List, Tuple, Optional, Dict
import logging
import asyncio
from google.cloud.firestore_v1.async_client import AsyncClient
from google.cloud.firestore_v1.async_aggregation import AsyncAggregationQuery
from google.cloud.firestore_v1.base_query import FieldFilter
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.agents import PipelineResult
from app.domain.repositories.news_repository import INewsRepository
from app.core.config import settings

logger = logging.getLogger(__name__)


class FirestoreNewsRepository(INewsRepository):
    def __init__(self, db: AsyncClient):
        self._db = db
        self.articles_collection = self._db.collection("raw-news")

    async def save_raw_articles(self, articles: List[NewsArticle]):
        """Save each raw article as a separate document in Firestore."""
        logger.info(f"Attempting to store {len(articles)} articles in Firestore")
        start_time = datetime.now()

        tasks = []
        for article in articles:
            doc_ref = self.articles_collection.document(article.article_id)
            tasks.append(doc_ref.set(article.model_dump()))

        await asyncio.gather(*tasks)

        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(
            f"Storage of {len(articles)} articles completed in {duration:.2f}ms"
        )

    async def save_problem_space(
        self,
        problem_space: ProblemSpace,
        source_article: NewsArticle,
    ):
        """Save a single extracted problem space to Firestore."""
        logger.info(
            f"Storing problem space {problem_space.problem_space_id} in Firestore"
        )
        start_time = datetime.now()

        doc_ref = self._db.collection("problem-spaces").document(
            problem_space.problem_space_id
        )

        enhanced_ps = problem_space.model_dump(mode="json")
        enhanced_ps.update(
            {
                "sourceArticle": source_article.model_dump(mode="json"),
                "createdAt": datetime.now(),
            }
        )

        await doc_ref.set(enhanced_ps)

        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(
            f"Problem space {problem_space.problem_space_id} storage completed in {duration:.2f}ms"
        )

    async def save_pipeline_results(
        self, pipeline_result: PipelineResult, article_id: str
    ):
        """Save intermediate or final pipeline results to Firestore for a single article."""
        logger.info(f"Saving pipeline results for article {article_id}")
        start_time = datetime.now()

        doc_ref = self._db.collection("pipeline-runs").document(article_id)

        result_data = pipeline_result.model_dump(by_alias=True, mode="json")

        await doc_ref.set(
            {
                "results": [result_data],  # Keep as a list for consistency
                "batchId": pipeline_result.batch_id,  # This is the pull_id for traceability
                "updatedAt": datetime.now(),
                "metadata": {
                    "resultsCount": 1,
                },
            },
            merge=True,
        )

        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(
            f"Pipeline results for article {article_id} saved in {duration:.2f}ms"
        )

    async def mark_article_as_processed(self, article_id: str):
        """Mark a single article as processed by updating its document."""
        logger.info(f"Marking article {article_id} as processed")
        doc_ref = self.articles_collection.document(article_id)
        try:
            await doc_ref.update({"is_processed": True})
            logger.info(f"Successfully marked article {article_id} as processed.")
        except Exception as e:
            logger.error(
                f"Error marking article {article_id} as processed: {e}", exc_info=True
            )
            raise

    async def get_problem_spaces(
        self,
        skill_level: str,
        available_hours: int,
        project_duration_weeks: int,
        project_types: List[str],
        goals: List[str],
        interests: List[str],
        industry_tags: Optional[List[str]] = None,
        page: int = 1,
        limit: int = 10,
    ) -> Tuple[List[ProblemSpace], int]:
        """Retrieve problem spaces with filtering and pagination."""
        logger.info(
            f"Retrieving problem spaces with filters: skill_level={skill_level}, project_types={project_types}, goals={goals}"
        )
        start_time = datetime.now()

        # Build and execute query to get ALL problem spaces (no pagination at DB level)
        query = self._build_problem_spaces_query()
        
        # Get all documents from the database (no limit/offset at DB level)
        logger.info("Retrieving all problem spaces from database for comprehensive filtering...")
        all_docs = await self._get_all_docs(query)
        
        # Process all problem spaces
        all_problem_spaces = await self._process_problem_spaces_docs(
            all_docs, skill_level, available_hours, project_duration_weeks, 
            project_types, goals, industry_tags
        )
        
        # Apply additional filtering in memory
        filtered_problem_spaces = self._apply_memory_filters(
            all_problem_spaces, skill_level, available_hours, project_duration_weeks,
            project_types, goals, industry_tags
        )
        
        # Apply pagination to filtered results
        total_count = len(filtered_problem_spaces)
        paginated_problem_spaces = self._apply_pagination_to_results(
            filtered_problem_spaces, page, limit
        )

        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(
            f"Retrieved {len(paginated_problem_spaces)} of {total_count} filtered problem spaces "
            f"(from {len(all_problem_spaces)} total) in {duration:.2f}ms"
        )

        return paginated_problem_spaces, total_count

    def _build_problem_spaces_query(self):
        """Build the base query for problem spaces with safety filter."""
        base_query = self._db.collection("problem-spaces")
        safety_filter = FieldFilter("content_safety.safety_approved", "==", True)
        return base_query.where(filter=safety_filter)

    async def _get_total_count(self, query) -> int:
        """Get total count of documents matching the query."""
        count_query = query.count()
        if isinstance(count_query, AsyncAggregationQuery):
            total_result = await count_query.get()
            return int(total_result[0][0].value)
        else:
            all_docs = await query.get()
            return len(all_docs)

    async def _process_problem_spaces_docs(
        self,
        docs,
        _skill_level: str,
        _available_hours: int,
        _project_duration_weeks: int,
        _project_types: List[str],
        _goals: List[str],
        industry_tags: Optional[List[str]] = None
    ) -> List[ProblemSpace]:
        """Process and filter problem space documents."""
        problem_spaces = []
        total_docs = len(docs)
        parsed_count = 0
        
        logger.info(f"Processing {total_docs} problem space documents")
        logger.info(f"Industry tags provided: {industry_tags}")
        
        for doc in docs:
            problem_space = self._parse_problem_space_doc(doc)
            if problem_space is None:
                continue
            
            parsed_count += 1
            # Just add the parsed problem space - let the use case handle filtering
            problem_spaces.append(problem_space)
        
        logger.info(f"Parsed {parsed_count}/{total_docs} documents, returning {len(problem_spaces)} problem spaces to use case for filtering")
        return problem_spaces

    async def _get_all_docs(self, query):
        """Get all documents from the query without pagination."""
        # Use a very large limit to get all documents
        # Firestore has a limit of 1000 documents per query, so we need to handle this
        all_docs = []
        last_doc = None
        batch_size = 1000  # Firestore's maximum batch size
        
        while True:
            if last_doc:
                batch_query = query.order_by("created_at", direction="DESCENDING").limit(batch_size).start_after(last_doc)
            else:
                batch_query = query.order_by("created_at", direction="DESCENDING").limit(batch_size)
            
            batch_docs = await batch_query.get()
            batch_list = list(batch_docs)
            
            if not batch_list:
                break
                
            all_docs.extend(batch_list)
            last_doc = batch_list[-1]
            
            # If we got fewer docs than the batch size, we've reached the end
            if len(batch_list) < batch_size:
                break
        
        logger.info(f"Retrieved {len(all_docs)} total documents from database")
        return all_docs

    def _apply_memory_filters(
        self,
        problem_spaces: List[ProblemSpace],
        skill_level: str,
        available_hours: int,
        project_duration_weeks: int,
        project_types: List[str],
        goals: List[str],
        industry_tags: Optional[List[str]] = None
    ) -> List[ProblemSpace]:
        """Apply additional filters in memory after retrieving all problem spaces."""
        filtered_spaces = []
        
        for problem_space in problem_spaces:
            if self._passes_additional_filters(
                problem_space, skill_level, available_hours, project_duration_weeks,
                project_types, goals, industry_tags
            ):
                filtered_spaces.append(problem_space)
        
        logger.info(f"Memory filtering: {len(problem_spaces)} -> {len(filtered_spaces)} problem spaces")
        return filtered_spaces

    def _apply_pagination_to_results(
        self, problem_spaces: List[ProblemSpace], page: int, limit: int
    ) -> List[ProblemSpace]:
        """Apply pagination to the filtered results."""
        start_index = (page - 1) * limit
        end_index = start_index + limit
        return problem_spaces[start_index:end_index]

    def _parse_problem_space_doc(self, doc) -> Optional[ProblemSpace]:
        """Parse a single problem space document."""
        try:
            data = doc.to_dict()
            if data is None:
                logger.warning(f"Document {doc.id} returned None for to_dict()")
                return None
                
            # Remove fields not part of the ProblemSpace entity
            self._clean_problem_space_data(data)
            
            return ProblemSpace.model_validate(data)
            
        except Exception as e:
            logger.warning(f"Failed to parse problem space document {doc.id}: {e}")
            return None

    def _clean_problem_space_data(self, data: dict):
        """Clean problem space data by removing unwanted fields."""
        if "sourceArticle" in data:
            del data["sourceArticle"]
        if "createdAt" in data:
            del data["createdAt"]

    def _passes_additional_filters(
        self,
        problem_space: ProblemSpace,
        skill_level: str,
        available_hours: int,
        project_duration_weeks: int,
        project_types: List[str],
        goals: List[str],
        industry_tags: Optional[List[str]] = None
    ) -> bool:
        """Apply additional filters that can't be done at the database level."""
        
        # Check project type compatibility
        if not self._passes_project_type_filter(problem_space, project_types):
            logger.info(f"Problem space {problem_space.problem_space_id} failed project type filter")
            return False
        
        # Check time compatibility
        if not self._passes_time_filter(problem_space, skill_level, available_hours, project_duration_weeks):
            logger.info(f"Problem space {problem_space.problem_space_id} failed time filter")
            return False
        
        # Check industry tags if provided
        if industry_tags and not self._passes_industry_filter(problem_space, industry_tags):
            logger.info(f"Problem space {problem_space.problem_space_id} failed industry filter")
            return False
        
        # Check goal-based score ranges
        if not self._passes_goal_based_score_ranges(problem_space, goals):
            logger.info(f"Problem space {problem_space.problem_space_id} failed goal-based score ranges filter")
            return False
        
        return True

    def _passes_project_type_filter(self, problem_space: ProblemSpace, project_types: List[str]) -> bool:
        """Check if problem space supports at least one of the developer's preferred project types."""
        solution_types = problem_space.solution_type.potential_solution_types
        has_match = any(pt in solution_types for pt in project_types)
        
        if not has_match:
            logger.info(
                f"Problem space {problem_space.problem_space_id} project type mismatch: "
                f"requested={project_types}, available={solution_types}"
            )
        
        return has_match

    def _passes_time_filter(
        self, 
        problem_space: ProblemSpace, 
        skill_level: str, 
        available_hours: int, 
        project_duration_weeks: int
    ) -> bool:
        """Check if problem space meets time constraints."""
        total_hours_needed = problem_space.project_duration_estimator.developer_hours.get(skill_level, 0)
        
        # Validate against maximum work hours limit
        if total_hours_needed > settings.MAX_WORK_HOURS_LIMIT:
            logger.info(
                f"Problem space {problem_space.problem_space_id} exceeds maximum work hours limit: "
                f"{total_hours_needed} > {settings.MAX_WORK_HOURS_LIMIT}"
            )
            return False
        
        available_total_hours = available_hours * project_duration_weeks
        passes = total_hours_needed <= available_total_hours * 1.2  # Allow 20% flexibility
        
        if not passes:
            logger.info(
                f"Problem space {problem_space.problem_space_id} time constraint failed: "
                f"needed={total_hours_needed}h, available={available_total_hours}h "
                f"(skill_level={skill_level}, hours_per_week={available_hours}, weeks={project_duration_weeks})"
            )
        
        return passes

    def _passes_industry_filter(self, problem_space: ProblemSpace, industry_tags: List[str]) -> bool:
        """Check if problem space matches any of the specified industry tags."""
        problem_industry_tags = [tag.lower() for tag in problem_space.problem_field.industry_tags]
        search_industry_tags = [tag.lower() for tag in industry_tags]
        return any(search_tag in problem_industry_tags for search_tag in search_industry_tags)

    def _passes_goal_based_score_ranges(self, problem_space: ProblemSpace, goals: List[str]) -> bool:
        """Check if problem space meets score requirements for the specified goals."""
        # Define score ranges for different goals (temporarily relaxed for debugging)
        goal_ranges = {
            "portfolio_project": {
                "originality_score": {"min": 5, "max": 10},  # Relaxed from 7-10
                "complexity_score": {"min": 3, "max": 8},    # Relaxed from 4-7
                "value_score": {"min": 4, "max": 10},        # Relaxed from 6-10
            },
            "learn_skills": {
                "complexity_score": {"min": 2, "max": 9},    # Relaxed from 3-8
                "value_score": {"min": 3, "max": 10},        # Relaxed from 5-10
            },
            "competition": {
                "originality_score": {"min": 5, "max": 10},  # Relaxed from 7-10
                "complexity_score": {"min": 3, "max": 8},    # Relaxed from 4-7
                "value_score": {"min": 4, "max": 10},        # Relaxed from 6-10
            },
            "solve_problem": {
                "social_impact_score": {"min": 5, "max": 10}, # Relaxed from 7-10
                "value_score": {"min": 5, "max": 10},         # Relaxed from 7-10
            },
            "side_hustle": {
                "market_potential_score": {"min": 5, "max": 10}, # Relaxed from 7-10
                "business_viability_score": {"min": 4, "max": 10}, # Relaxed from 6-10
            },
        }
        
        # Check each goal
        for goal in goals:
            if goal not in goal_ranges:
                continue
                
            if not self._passes_single_goal_ranges(problem_space, goal_ranges[goal], goal):
                return False
        
        return True

    def _passes_single_goal_ranges(self, problem_space: ProblemSpace, ranges: Dict[str, Dict[str, int]], goal: str) -> bool:
        """Check if problem space meets score requirements for a single goal."""
        value_id = problem_space.value_identification
        duration_estimator = problem_space.project_duration_estimator
        
        # Check each score range for this goal
        for score_name, range_config in ranges.items():
            score_value = self._get_score_value(score_name, value_id, duration_estimator)
            if score_value is None:
                continue
            
            if not (range_config["min"] <= score_value <= range_config["max"]):
                logger.info(
                    f"Problem space {problem_space.problem_space_id} failed {goal} goal: "
                    f"{score_name}={score_value} not in range [{range_config['min']}, {range_config['max']}]"
                )
                return False
        
        return True

    def _get_score_value(
        self, 
        score_name: str, 
        value_id, 
        duration_estimator
    ) -> Optional[int]:
        """Get the score value for a given score name."""
        score_mapping = {
            "originality_score": value_id.originality_score,
            "complexity_score": duration_estimator.complexity_score,
            "value_score": value_id.value_score,
            "social_impact_score": value_id.social_impact_score,
            "market_potential_score": value_id.market_potential_score,
            "business_viability_score": value_id.business_viability_score,
        }
        return score_mapping.get(score_name)

    def _get_sources_breakdown(self, articles_data: List[dict]) -> dict:
        """Get a breakdown of article sources by type."""
        breakdown = {}
        for article in articles_data:
            source_type = article.get("source", {}).get("dataType", "unknown")
            breakdown[source_type] = breakdown.get(source_type, 0) + 1
        return breakdown

    async def get_articles_by_processed_status(
        self, is_processed: bool, page: int, page_size: int
    ) -> Tuple[List[NewsArticle], int]:
        """Retrieve articles based on their processed status with server-side pagination."""
        logger.info(
            f"Retrieving articles with is_processed={is_processed} from Firestore (page={page}, size={page_size})"
        )
        start_time = datetime.now()

        base_query = self.articles_collection.where(
            filter=FieldFilter("is_processed", "==", is_processed)
        )

        # Get total count for pagination
        count_query = base_query.count()
        if isinstance(count_query, AsyncAggregationQuery):
            total_articles_result = await count_query.get()
            total_articles: int = int(total_articles_result[0][0].value)
        else:  # Fallback for environments where count() might not be fully async
            all_docs = await base_query.get()
            total_articles: int = len(all_docs)

        # Get paginated documents
        offset = (page - 1) * page_size
        paginated_query = (
            base_query.order_by("pulled_at", direction="DESCENDING")
            .limit(page_size)
            .offset(offset)
        )
        docs = await paginated_query.get()

        articles = [NewsArticle.model_validate(doc.to_dict()) for doc in docs]

        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(
            f"Retrieved {len(articles)} of {total_articles} articles with is_processed={is_processed} in {duration:.2f}ms"
        )

        return articles, total_articles

    async def get_next_unprocessed_article(self) -> Optional[NewsArticle]:
        """Retrieve the next unprocessed article in LIFO order."""
        query = (
            self.articles_collection.where(
                filter=FieldFilter("is_processed", "==", False)
            )
            .order_by("pulled_at", direction="DESCENDING")
            .limit(1)
        )
        docs = await query.get()

        if docs:
            doc = docs[0]
            article = NewsArticle.model_validate(doc.to_dict())
            logger.info(
                f"Found next unprocessed article {article.article_id} from pull {article.pull_id}"
            )
            return article

        logger.info("No unprocessed articles found.")
        return None

    async def get_matchable_problem_spaces(self) -> List[ProblemSpace]:
        docs = await self._get_all_docs(self._build_problem_spaces_query())
        parsed = (self._parse_problem_space_doc(doc) for doc in docs)
        return [problem_space for problem_space in parsed if problem_space is not None]

    async def claim_problem_space(self, problem_space_id: str) -> ProblemSpace:
        """Claim a problem space by moving it from problem-spaces to claimed collection."""
        logger.info(f"Claiming problem space {problem_space_id}")
        start_time = datetime.now()

        try:
            # Get the problem space document from problem-spaces collection
            problem_space_ref = self._db.collection("problem-spaces").document(problem_space_id)
            problem_space_doc = await problem_space_ref.get()

            if not problem_space_doc.exists:
                raise ValueError(f"Problem space {problem_space_id} not found")

            # Get the document data
            problem_space_data = problem_space_doc.to_dict()
            
            if problem_space_data is None:
                raise ValueError(f"Problem space {problem_space_id} has no data")
            
            # Clean the data to match ProblemSpace entity structure
            self._clean_problem_space_data(problem_space_data)
            
            # Add claimed timestamp
            problem_space_data["claimed_at"] = datetime.now()
            
            # Create the problem space in claimed collection
            claimed_ref = self._db.collection("claimed").document(problem_space_id)
            
            await claimed_ref.set(problem_space_data)
            
            # Delete from problem-spaces collection
            await problem_space_ref.delete()
            
            # Convert back to ProblemSpace entity
            problem_space = ProblemSpace.model_validate(problem_space_data)
            
            duration = (datetime.now() - start_time).total_seconds() * 1000
            logger.info(f"Problem space {problem_space_id} claimed successfully in {duration:.2f}ms")
            
            return problem_space
            
        except Exception as e:
            logger.error(f"Error claiming problem space {problem_space_id}: {e}", exc_info=True)
            raise
