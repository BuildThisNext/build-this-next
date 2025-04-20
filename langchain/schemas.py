from pydantic import BaseModel, Field
from typing import List, Optional

class ProblemSpace(BaseModel):
    """
    Represents a potential software project idea derived from a news article.
    """
    id: str = Field(description="A unique identifier for the problem space, potentially derived from the news URI.")
    title: str = Field(description="A concise and compelling title for the problem space inspired by the news article.")
    requirements: List[str] = Field(description="A list of 3-5 key points, potential features, or requirements derived from the news article's content.")

class Source(BaseModel):
    """
    Represents the source of a news article.
    """
    uri: Optional[str] = None
    dataType: Optional[str] = None
    title: Optional[str] = None

class NewsArticleInput(BaseModel):
    """
    Represents the input structure for a news article.
    Matches the expected keys for generate_problem_space_from_news.
    """
    uri: str
    url: Optional[str] = None
    title: str
    body: str
    source: Optional[Source] = None
    date: Optional[str] = None
    # Optional fields not strictly used by the prompt but part of the original TS type
    time: Optional[str] = None
    sentiment: Optional[float] = None
