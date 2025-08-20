import aiohttp
from typing import Dict, Any, List
import json

from langchain_google_vertexai import ChatVertexAI
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field
from langchain_core.output_parsers import StrOutputParser

from app.core.config import settings
from app.domain.entities.news import NewsArticle, ProblemSpace
from app.domain.entities.projects import ProjectRequirements, ProjectIdea
from app.domain.repositories.vertex_ai_gateway_repository import IVertexAIGateway


class ProblemSpaces(BaseModel):
    """A list of problem spaces extracted from news articles."""
    problem_spaces: List[ProblemSpace] = Field(description="A list of identified problem spaces.")

class VertexAIGateway(IVertexAIGateway):
    def __init__(self, api_key: str, project_id: str, model_id: str):
        self.model = ChatVertexAI(
            model_name=settings.VERTEX_MODEL_ID,
            project=settings.VERTEX_PROJECT_ID,
            location=settings.VERTEX_LOCATION,
        )
        self.endpoint = f"https://us-central1-aiplatform.googleapis.com/v1/projects/{project_id}/locations/us-central1/publishers/google/models/{model_id}:predict"

    async def generate_project_idea(self, requirements: ProjectRequirements) -> ProjectIdea:
        prompt_template = PromptTemplate.from_template(
            """Generate a project idea based on these requirements:
            Purpose: {project_purpose}
            Duration: {project_duration} weeks
            Time commitment: {hours_per_week} hours per week
            Project types: {project_types}
            Additional notes: {notes}"""
        )

        chain = prompt_template | self.model | StrOutputParser()

        project_types_str = ", ".join([k for k, v in requirements.project_types.model_dump().items() if v])

        idea_text = await chain.ainvoke({
            "project_purpose": requirements.project_purpose,
            "project_duration": requirements.project_duration,
            "hours_per_week": requirements.hours_per_week,
            "project_types": project_types_str,
            "notes": requirements.notes,
        })

        return ProjectIdea(idea=idea_text)

    async def extract_problem_spaces(self, articles: List[NewsArticle]) -> List[ProblemSpace]:
        prompt_template = PromptTemplate.from_template(
            """
            You are an AI specialized in identifying technological and business problem spaces from news articles.
    
            Instructions:
            1. Analyze the provided batch of news articles.
            2. Identify emerging problem spaces, challenges, or opportunities that could be addressed with technology.
            3. For each problem space, provide:
               - A clear title
               - A concise description
               - The source articles that informed this insight (by index)
               - Potential areas for innovation
            
            Extract the problem spaces based on the provided schema.
            
            Articles: {articles}
            """
        )

        structured_model = self.model.with_structured_output(ProblemSpaces)
        chain = prompt_template | structured_model

        # We need to serialize the articles to pass them into the prompt
        articles_json_str = json.dumps([article.model_dump() for article in articles[:25]])

        result = await chain.ainvoke({"articles": articles_json_str})

        return result.problem_spaces  

    def get_project_ideas(self, problem_statement: str) -> List[str]:
        # Implement the logic to call Vertex AI and get project ideas
        # For now, returning a mock list
        return ["Idea 1", "Idea 2", "Idea 3"] 
