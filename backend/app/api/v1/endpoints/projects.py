from fastapi import APIRouter, HTTPException
from app.api.v1.schemas.projects import ProjectRequirementsSchema, ProjectIdeaSchema
from app.domain.entities.projects import ProjectIdea

router = APIRouter()

@router.post("/ideas", response_model=ProjectIdeaSchema)
async def generate_project_idea(
    requirements_schema: ProjectRequirementsSchema,
):
    """
    Generate project ideas endpoint.
    
    Note: Vertex AI functionality removed. 
    This endpoint currently returns a placeholder response.
    Implement with LangChain to restore functionality.
    """
    try:
        # Use the requirements in the placeholder response to show it's being received
        purpose = requirements_schema.project_purpose or "general development"
        
        # Return placeholder response until LangChain implementation is added
        project_idea = ProjectIdea(
            idea=f"Project idea generation temporarily disabled for '{purpose}'. Please implement with LangChain to restore this functionality."
        )
        return project_idea
    except Exception as e:
        # In a real app, you'd have more specific exception handling
        raise HTTPException(status_code=500, detail=str(e)) from e
