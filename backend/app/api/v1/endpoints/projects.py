from fastapi import APIRouter, HTTPException, Depends, Query
from app.api.v1.schemas.projects import (
    ProblemSpacesRequestSchema,
    ProblemSpacesResponseSchema,
    ClaimProblemSpaceResponseSchema,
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
            developer_profile=request.developer_profile.to_domain(),
            search_filters=request.search_filters,
            pagination=request.pagination,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve problem spaces: {str(e)}"
        )


@router.post("/problem-spaces/claim", response_model=ClaimProblemSpaceResponseSchema)
async def claim_problem_space(
    problem_space_id: str = Query(..., description="The ID of the problem space to claim"),
    project_service: ProjectService = Depends(get_project_service),
) -> ClaimProblemSpaceResponseSchema:
    """
    Claim a problem space by moving it from problem-spaces to claimed collection.

    This endpoint takes a problem space ID as a query parameter and moves the corresponding document
    from the problem-spaces collection to the claimed collection.
    """
    try:
        return await project_service.claim_problem_space(problem_space_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to claim problem space: {str(e)}"
        )
