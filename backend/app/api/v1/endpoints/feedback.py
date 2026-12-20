from fastapi import APIRouter, HTTPException, Depends
from app.api.v1.schemas.feedback import (
    FeedbackRequestSchema,
    FeedbackResponseSchema,
    FeedbackListResponseSchema,
)
from app.application.services.feedback_service import FeedbackService
from app.api.dependencies import get_feedback_service
import uuid
from datetime import datetime, timezone

router = APIRouter()

@router.post("/", response_model=FeedbackResponseSchema)
async def submit_feedback(
    request: FeedbackRequestSchema,
    feedback_service: FeedbackService = Depends(get_feedback_service),
) -> FeedbackResponseSchema:
    """
    Submit user feedback.
    
    This endpoint accepts feedback from users and stores it in the feedback collection.
    """
    try:
        feedback_id = str(uuid.uuid4())
        current_time = datetime.now(timezone.utc)
        
        feedback_data = {
            "id": feedback_id,
            "name": request.name,
            "email": request.email,
            "feedback_type": request.feedback_type,
            "message": request.message,
            "created_at": current_time,
        }
        
        from app.application.dtos import FeedbackDTO
        feedback_dto = FeedbackDTO(**feedback_data)
        
        saved_feedback = await feedback_service.save_feedback(feedback_dto)
        
        return FeedbackResponseSchema(
            id=saved_feedback.id,
            name=saved_feedback.name,
            email=saved_feedback.email,
            feedback_type=saved_feedback.feedback_type,
            message=saved_feedback.message,
            created_at=saved_feedback.created_at.isoformat(),
            status_message="Feedback submitted successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to submit feedback: {str(e)}"
        )

@router.get("/", response_model=FeedbackListResponseSchema)
async def get_all_feedback(
    feedback_service: FeedbackService = Depends(get_feedback_service),
) -> FeedbackListResponseSchema:
    """
    Get all feedback submissions.
    
    This endpoint returns all feedback stored in the feedback collection.
    """
    try:
        feedback_list = await feedback_service.get_all_feedback()
        
        response_feedback = []
        for feedback in feedback_list:
            response_feedback.append(
                FeedbackResponseSchema(
                    id=feedback.id,
                    name=feedback.name,
                    email=feedback.email,
                    feedback_type=feedback.feedback_type,
                    message=feedback.message,
                    created_at=feedback.created_at.isoformat(),
                    status_message="Feedback retrieved successfully"
                )
            )
        
        return FeedbackListResponseSchema(
            feedback=response_feedback,
            total_count=len(response_feedback)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve feedback: {str(e)}"
        )
