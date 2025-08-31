from fastapi import APIRouter, HTTPException, Depends
from app.api.v1.schemas.projects import (
    ProblemSpacesRequestSchema,
    ProblemSpacesResponseSchema,
)
from app.application.services.project_service import ProjectService
from app.api.dependencies import get_project_service

router = APIRouter()


@router.post("/problem-spaces", response_model=ProblemSpacesResponseSchema)
async def get_problem_spaces(
    request: ProblemSpacesRequestSchema,
    project_service: ProjectService = Depends(get_project_service),
) -> ProblemSpacesResponseSchema:
    """
    Get problem spaces matched to developer preferences.

    This endpoint returns a list of problem spaces that match the developer's
    skill level, available time, project preferences, and goals.
    """
    try:
        return await project_service.get_problem_spaces(
            developer_profile=request.developer_profile,
            search_filters=request.search_filters,
            pagination=request.pagination,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve problem spaces: {str(e)}"
        )
