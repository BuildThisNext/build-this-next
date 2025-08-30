from fastapi import APIRouter, HTTPException
from app.api.v1.schemas.projects import ProjectRequirementsSchema, ProjectIdeaSchema
from app.domain.entities.projects import ProjectIdea

router = APIRouter()
