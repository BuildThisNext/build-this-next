from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_project_service
from app.api.v1.schemas.projects import (
    ClaimProblemSpaceResponseSchema,
    ProblemSpacesRequestSchema,
    ProblemSpacesResponseSchema,
)
from app.application.services.project_service import ProjectService

router = APIRouter()


@router.post("/problem-spaces", responses={500: {"description": "Matching failed"}})
async def get_problem_spaces(
    request: ProblemSpacesRequestSchema,
    project_service: ProjectService = Depends(get_project_service),
) -> ProblemSpacesResponseSchema:
    """Problem Spaces matched to a Developer Profile."""
    try:
        return await project_service.get_problem_spaces(
            developer_profile=request.developer_profile.to_domain(),
            search_filters=request.search_filters,
            pagination=request.pagination,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve problem spaces: {e!s}"
        ) from e


@router.post(
    "/problem-spaces/claim",
    responses={
        404: {"description": "Problem Space not found"},
        500: {"description": "Claim failed"},
    },
)
async def claim_problem_space(
    problem_space_id: str = Query(..., description="The ID of the problem space to claim"),
    project_service: ProjectService = Depends(get_project_service),
) -> ClaimProblemSpaceResponseSchema:
    """Claim a Problem Space so it is no longer offered."""
    try:
        return await project_service.claim_problem_space(problem_space_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to claim problem space: {e!s}") from e
