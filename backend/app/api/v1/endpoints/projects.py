from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import get_project_service
from app.api.v1.schemas.projects import ProjectRequirementsSchema, ProjectIdeaSchema
from app.application.services.project_service import ProjectService
from app.domain.entities.projects import ProjectRequirements, ProjectType

router = APIRouter()

@router.post("/ideas", response_model=ProjectIdeaSchema)
async def generate_project_idea(
    requirements_schema: ProjectRequirementsSchema,
    project_service: ProjectService = Depends(get_project_service),
):
    try:
        # Map schema to domain entity
        project_requirements = ProjectRequirements(
            project_purpose=requirements_schema.project_purpose,
            project_duration=requirements_schema.project_duration,
            hours_per_week=requirements_schema.hours_per_week,
            project_types=ProjectType(**requirements_schema.project_types.model_dump()),
            notes=requirements_schema.notes,
        )
        
        project_idea = await project_service.generate_idea(project_requirements)
        return project_idea
    except Exception as e:
        # In a real app, you'd have more specific exception handling
        raise HTTPException(status_code=500, detail=str(e))
