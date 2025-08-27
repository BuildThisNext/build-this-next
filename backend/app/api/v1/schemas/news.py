from pydantic import BaseModel
from typing import List
from app.domain.entities.news import NewsArticle

class NewsPullResponseSchema(BaseModel):
    success: bool
    message: str

class PaginatedArticlesResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[NewsArticle]
