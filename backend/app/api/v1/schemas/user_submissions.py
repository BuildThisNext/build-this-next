from pydantic import BaseModel, Field
from typing import List


class UserProblemSpaceSubmission(BaseModel):
    """Schema for user-submitted problem space."""
    
    title: str = Field(..., min_length=10, max_length=3000, description="Problem space title")
    description: str = Field(..., min_length=50, max_length=3000, description="Detailed problem description")
    functional_requirements: List[str] = Field(..., min_length=1, max_length=20, description="List of functional requirements")
    target_users: List[str] = Field(..., min_length=1, max_length=10, description="Target user groups")
    pain_points: List[str] = Field(..., min_length=1, max_length=15, description="Specific pain points users face")


class UserSubmissionResponse(BaseModel):
    """Response schema for user submission processing."""
    
    success: bool
    problem_space_id: str
    message: str


class UserSubmissionValidationResponse(BaseModel):
    """Response schema for user submission validation."""
    
    is_valid: bool
    safety_approved: bool
    safety_score: float
    message: str
