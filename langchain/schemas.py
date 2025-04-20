from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class Problem(BaseModel):
    """
    Represents a single problem identified from a news article.
    """
    description: str = Field(description="A compelling problem statement identified from the article.")
    technique: Literal["Challenging Assumptions", "Empathy Shifting", "Problem Reframing"] = Field(
        description="The problem-finding technique used to identify this problem."
    )
    tags: List[str] = Field(description="A list of tags or categories relevant to this problem space.")


class ProblemSpace(BaseModel):
    """
    Represents a potential software project idea derived from a news article.
    """
    id: str = Field(description="A unique identifier for the problem space.")
    source_url: str = Field(description="The url of the news article that inspired this problem space.")
    problems: List[Problem] = Field(description="A list of compelling problems identified from this article, each with the technique used.")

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
    time: Optional[str] = None
    sentiment: Optional[float] = None
