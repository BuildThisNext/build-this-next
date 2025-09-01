from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import get_process_user_submission_use_case
from app.api.v1.schemas.user_submissions import (
    UserProblemSpaceSubmission,
    UserSubmissionResponse,
)
from app.application.use_cases.user_submissions.process_user_submission_use_case import (
    ProcessUserSubmissionUseCase,
)

router = APIRouter()


@router.post("/submit", response_model=UserSubmissionResponse)
async def submit_problem_space(
    submission: UserProblemSpaceSubmission,
    use_case: ProcessUserSubmissionUseCase = Depends(
        get_process_user_submission_use_case
    ),
):
    """
    Submit a user-defined problem space for processing and storage.
    The system will evaluate content safety and value, then save to Firestore if approved.
    """
    try:
        problem_space = await use_case.execute(submission)
        if problem_space:
            return {
                "success": True,
                "problem_space_id": problem_space.problem_space_id,
                "message": "Problem space successfully processed and saved.",
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to process problem space. Please check your submission and try again.",
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
