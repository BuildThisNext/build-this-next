"""Embedding service implementation."""
import logging
import asyncio
from typing import List, Optional

from app.domain.entities.agents import ProblemFieldResult
from app.domain.repositories.embedding_repository import EmbeddingServiceRepository
from app.domain.repositories.llm_repository import LLMProviderFactory
from app.domain.entities.llm import ModelProvider

logger = logging.getLogger(__name__)


class EmbeddingService(EmbeddingServiceRepository):
    """Service for generating embeddings for problem field results."""
    
    def __init__(
        self, 
        llm_factory: LLMProviderFactory,
        embedding_model: str = "text-embedding-3-small",
        embedding_provider: Optional[ModelProvider] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ):
        """
        Initialize the embedding service.
        
        Args:
            llm_factory: Factory for creating embedding providers
            embedding_model: Name of the embedding model to use
            embedding_provider: Provider for embeddings (auto-detected if None)
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
        """
        self.llm_factory = llm_factory
        self.embedding_model = embedding_model
        self.embedding_provider = embedding_provider
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Create embedding provider
        self.embedding_provider_instance = self.llm_factory.create_embedding(
            model_name=embedding_model,
            provider=embedding_provider
        )
    
    async def generate_problem_field_embeddings(self, problem_field: ProblemFieldResult) -> ProblemFieldResult:
        """Generate embeddings for a ProblemFieldResult and return the updated object."""
        try:
            # Combine all fields into a single text for embedding
            combined_text = self._combine_problem_field_text(problem_field)
            
            # Generate embeddings with retry logic
            embeddings = await self._generate_embeddings_with_retry(combined_text)
            
            # Create updated problem field with embeddings
            updated_problem_field = problem_field.model_copy(update={"embeddings": embeddings})
            
            logger.info(f"Successfully generated embeddings for problem field: {problem_field.primary_field}")
            return updated_problem_field
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings for problem field: {str(e)}")
            raise
    
    async def generate_embeddings_for_text(self, text: str) -> List[float]:
        """Generate embeddings for a single text string."""
        return await self._generate_embeddings_with_retry(text)
    
    async def generate_problem_field_embeddings_from_text(self, primary_field: str, secondary_fields: Optional[List[str]] = None, 
                                                        industry_tags: Optional[List[str]] = None, target_users: Optional[List[str]] = None) -> List[float]:
        """Generate embeddings for problem field data from individual components."""
        try:
            # Combine all fields into a single text for embedding
            text_parts = [primary_field]
            
            if secondary_fields:
                text_parts.extend(secondary_fields)
            if industry_tags:
                text_parts.extend(industry_tags)
            if target_users:
                text_parts.extend(target_users)
            
            # Filter out empty strings and join with spaces
            combined_text = " ".join(part.strip() for part in text_parts if part.strip())
            
            # Generate embeddings
            embeddings = await self._generate_embeddings_with_retry(combined_text)
            
            logger.info(f"Successfully generated embeddings for problem field: {primary_field}")
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings for problem field: {str(e)}")
            raise
    
    async def generate_embeddings_for_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple text strings."""
        embeddings = []
        for text in texts:
            embedding = await self._generate_embeddings_with_retry(text)
            embeddings.append(embedding)
        return embeddings
    
    def _combine_problem_field_text(self, problem_field: ProblemFieldResult) -> str:
        """Combine all problem field data into a single text string for embedding."""
        text_parts = [
            problem_field.primary_field,
            *problem_field.secondary_fields,
            *problem_field.industry_tags,
            *problem_field.target_users
        ]
        
        # Filter out empty strings and join with spaces
        return " ".join(part.strip() for part in text_parts if part.strip())
    
    async def _generate_embeddings_with_retry(self, text: str) -> List[float]:
        """Generate embeddings with retry logic."""
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Generating embeddings (attempt {attempt + 1}/{self.max_retries})")
                return await self.embedding_provider_instance.embed_query(text)
                
            except Exception as e:
                last_exception = e
                logger.warning(
                    f"Embedding generation failed (attempt {attempt + 1}/{self.max_retries}): {str(e)}"
                )
                
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay * (attempt + 1))  # Exponential backoff
        
        # All retries failed
        logger.error(f"Embedding generation failed after {self.max_retries} attempts")
        raise RuntimeError(f"Embedding generation failed after {self.max_retries} attempts: {str(last_exception)}")
