from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_match_problem_spaces_use_case, get_project_service
from app.api.v1.schemas.projects import (
    ClaimProblemSpaceResponseSchema,
    ProblemSpacesRequestSchema,
    ProblemSpacesResponseSchema,
)
from app.application.services.project_service import ProjectService
from app.application.use_cases.projects.match_problem_spaces_use_case import (
    MatchProblemSpacesUseCase,
)

router = APIRouter()


NO_MATCHES = (
    "No problem spaces found matching your criteria. "
    "Try adjusting your skill level, project duration, or goals."
)


@router.post(
    "/problem-spaces",
    responses={
        404: {"description": "No Problem Space fits the Developer Profile"},
        500: {"description": "Matching failed"},
    },
)
async def get_problem_spaces(
    request: ProblemSpacesRequestSchema,
    use_case: MatchProblemSpacesUseCase = Depends(get_match_problem_spaces_use_case),
) -> ProblemSpacesResponseSchema:
    """Problem Spaces matched to a Developer Profile."""
    filters = request.search_filters
    try:
        result = await use_case.execute(
            profile=request.developer_profile.to_domain(),
            industry_tags=filters.industry_tags if filters else None,
            page=request.pagination.page,
            limit=request.pagination.limit,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve problem spaces: {e!s}"
        ) from e
    if result.total_count == 0:
        raise HTTPException(status_code=404, detail=NO_MATCHES)
    return ProblemSpacesResponseSchema.from_result(result)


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
