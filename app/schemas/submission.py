from pydantic import BaseModel, Field
from datetime import datetime


class SubmitAnswerRequest(BaseModel):
    """Request schema for submitting an answer"""
    user_id: str = Field(..., description="User identifier")
    test_id: str = Field(..., description="Test identifier")
    question_id: str = Field(..., description="Question identifier")
    submitted_answer: str = Field(..., description="Answer submitted by user")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_12345",
                "test_id": "test_2024_001",
                "question_id": "q_001",
                "submitted_answer": "A"
            }
        }


class SubmitAnswerResponse(BaseModel):
    """Response schema for submission"""
    submission_id: str
    is_correct: bool
    marks_obtained: int
    message: str
    submitted_at: datetime

