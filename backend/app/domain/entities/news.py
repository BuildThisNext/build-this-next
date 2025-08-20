from pydantic import BaseModel
from typing import List, Optional

class NewsArticle(BaseModel):
    uri: str
    lang: str
    source: dict
    title: str
    body: str
    url: str
    eventUri: Optional[str] = None
    authors: List[dict] = []
    concepts: List[dict] = []
    categories: List[dict] = []
    links: List[dict] = []
    videos: List[dict] = []
    image: Optional[str] = None
    sentiment: Optional[float] = None
    wgt: Optional[int] = None
    relevance: Optional[int] = None

class ProblemSpace(BaseModel):
    title: str
    description: str
    source_article_indices: List[int]
    potential_areas: List[str] 
