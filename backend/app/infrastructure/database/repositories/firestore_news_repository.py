from datetime import datetime
from typing import List, Tuple, Optional
import logging
import asyncio
from google.cloud.firestore_v1.async_client import AsyncClient
from google.cloud.firestore_v1.async_aggregation import AsyncAggregationQuery
from google.cloud.firestore_v1.base_query import FieldFilter
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.agents import PipelineResult
from app.domain.repositories.news_repository import INewsRepository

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
        except Exception:
            logger.exception(f"Error marking article {article_id} as processed")
            raise

    def _build_problem_spaces_query(self):
        """Build the base query for problem spaces with safety filter."""
        base_query = self._db.collection("problem-spaces")
        safety_filter = FieldFilter("content_safety.safety_approved", "==", True)
        return base_query.where(filter=safety_filter)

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
            
        except Exception:
            logger.exception(f"Error claiming problem space {problem_space_id}")
            raise
