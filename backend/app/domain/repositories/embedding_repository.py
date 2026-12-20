"""Embedding repository interfaces."""
from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.agents import ProblemFieldResult


class EmbeddingServiceRepository(ABC):
    """Abstract interface for embedding service operations."""
    
    @abstractmethod
    async def generate_problem_field_embeddings(self, problem_field: ProblemFieldResult) -> ProblemFieldResult:
        """Generate embeddings for a ProblemFieldResult and return the updated object."""
        ...
    
    @abstractmethod
    async def generate_embeddings_for_text(self, text: str) -> List[float]:
        """Generate embeddings for a single text string."""
        ...
    
    @abstractmethod
    async def generate_embeddings_for_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple text strings."""
        ...
    
    @abstractmethod
    async def generate_problem_field_embeddings_from_text(self, primary_field: str, secondary_fields: Optional[List[str]] = None, 
                                                        industry_tags: Optional[List[str]] = None, target_users: Optional[List[str]] = None) -> List[float]:
        """Generate embeddings for problem field data from individual components."""
        ...
