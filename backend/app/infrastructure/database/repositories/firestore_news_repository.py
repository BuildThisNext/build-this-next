from datetime import datetime
from typing import List, Tuple
import logging
from google.cloud.firestore_v1.async_client import AsyncClient
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.agents import PipelineResult
from app.domain.repositories.news_repository import INewsRepository
from app.core.config import settings


logger = logging.getLogger(__name__)


class FirestoreNewsRepository(INewsRepository):
    def __init__(self, db: AsyncClient):
        self._db = db

    async def save_raw_articles(self, articles: List[NewsArticle]):
        """Save raw articles to Firestore, respecting document size limits."""
        logger.info(f"Attempting to store {len(articles)} articles in Firestore")
        start_time = datetime.now()
        
        current_date_time = datetime.now().isoformat().replace(":", "-").replace(
            ".", "-"
        )
        doc_ref = self._db.collection("raw-news").document(current_date_time)
        
        # Start with all articles and reduce gradually if needed
        articles_to_save = articles.copy()
        
        while articles_to_save:
            try:
                articles_data = [article.model_dump() for article in articles_to_save]
                
                await doc_ref.set({
                    "data": articles_data,
                    "timestamp": datetime.now(),
                    "fetchedAt": current_date_time,
                    "metadata": {
                        "articleCount": len(articles_data),
                        "sourcesBreakdown": self._get_sources_breakdown(articles_data),
                        "originalCount": len(articles),
                        "truncated": len(articles) > len(articles_to_save)
                    }
                })
                
                # If we get here, the save was successful
                if len(articles_to_save) < len(articles):
                    logger.warning(f"Document size limit reached. Saved {len(articles_to_save)} of {len(articles)} articles.")
                else:
                    logger.info(f"Successfully stored all {len(articles)} articles")
                
                break
                
            except Exception as e:
                error_message = str(e)
                if "exceeds the maximum allowed size" in error_message:
                    # Reduce by configured batch size
                    reduction = min(settings.FIRESTORE_ARTICLE_REDUCTION_BATCH_SIZE, len(articles_to_save))
                    articles_to_save = articles_to_save[:-reduction]
                    logger.warning(f"Document too large, reducing to {len(articles_to_save)} articles (removed {reduction} articles)")
                else:
                    # For other errors, just raise them
                    logger.error(f"Error saving articles: {error_message}")
                    raise
        
        if not articles_to_save:
            logger.error("Could not save any articles due to size constraints")
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(f"Storage completed in {duration:.2f}ms")

    async def save_problem_spaces(
        self,
        problem_spaces: List[ProblemSpace],
        source_articles: List[NewsArticle],
    ):
        """Save extracted problem spaces to Firestore."""
        logger.info(f"Storing {len(problem_spaces)} problem spaces in Firestore")
        start_time = datetime.now()
        
        current_date_time = datetime.now().isoformat().replace(":", "-").replace(
            ".", "-"
        )
        doc_ref = self._db.collection("problem-spaces").document(current_date_time)

        source_articles_data = [
            article.model_dump() for article in source_articles
        ]
        
        # Create a mapping from URI to article data for efficient lookup
        source_articles_map = {article["uri"]: article for article in source_articles_data}

        enhanced_problem_spaces = []
        for ps in problem_spaces:
            full_source_articles = [
                source_articles_map[uri] for uri in ps.source_article_uris if uri in source_articles_map
            ]
            enhanced_ps = ps.model_dump()
            enhanced_ps.update({
                "sourceArticles": full_source_articles,
                "createdAt": datetime.now(),
                "batchId": current_date_time
            })
            enhanced_problem_spaces.append(enhanced_ps)

        await doc_ref.set({
            "problemSpaces": enhanced_problem_spaces,
            "timestamp": datetime.now(),
            "generatedAt": current_date_time,
            "metadata": {
                "problemSpacesCount": len(enhanced_problem_spaces),
                "sourceArticlesCount": len(source_articles_data)
            }
        })
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(f"Problem spaces storage completed in {duration:.2f}ms")
    
    async def save_pipeline_results(self, pipeline_results: List[PipelineResult], batch_id: str):
        """Save intermediate or final pipeline results to Firestore."""
        logger.info(f"Saving {len(pipeline_results)} pipeline results for batch {batch_id}")
        start_time = datetime.now()

        doc_ref = self._db.collection("pipeline-runs").document(batch_id)

        results_data = [result.model_dump(by_alias=True, mode='json') for result in pipeline_results]

        await doc_ref.set({
            "results": results_data,
            "batchId": batch_id,
            "updatedAt": datetime.now(),
            "metadata": {
                "resultsCount": len(results_data),
            }
        }, merge=True) # Use merge=True to update or create the document

        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(f"Pipeline results for batch {batch_id} saved in {duration:.2f}ms")

    def _get_sources_breakdown(self, articles_data: List[dict]) -> dict:
        """Get a breakdown of article sources by type."""
        breakdown = {}
        for article in articles_data:
            source_type = article.get("source", {}).get("dataType", "unknown")
            breakdown[source_type] = breakdown.get(source_type, 0) + 1
        return breakdown
    
    async def get_latest_articles(self) -> Tuple[List[NewsArticle], str]:
        """Retrieve the most recently stored articles and their batch ID."""
        logger.info("Retrieving the latest news articles from Firestore")
        start_time = datetime.now()
        
        # Query to get the latest document based on timestamp
        query = self._db.collection("raw-news").order_by("timestamp", direction="DESCENDING").limit(1)
        docs = await query.get()
        
        if not docs or len(docs) == 0:
            logger.warning("No articles found in Firestore")
            return [], ""
            
        latest_doc = docs[0]
        data = latest_doc.to_dict()
        
        batch_id = latest_doc.id
        # Safely access the data field with a default empty list if not present
        articles_data = data.get("data", []) if data is not None else []
        articles = [NewsArticle.model_validate(article) for article in articles_data]
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(f"Retrieved {len(articles)} articles from batch {batch_id} in {duration:.2f}ms")
        
        return articles, batch_id
