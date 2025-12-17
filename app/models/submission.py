from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class Submission(BaseModel):
    """User submission for a single question"""
    submission_id: str = Field(..., description="Unique submission identifier")
    user_id: str = Field(..., description="User who submitted")
    test_id: str = Field(..., description="Test identifier")
    question_id: str = Field(..., description="Question identifier")
    submitted_answer: str = Field(..., description="Answer submitted by user")
    is_correct: bool = Field(..., description="Whether the answer is correct")
    marks_obtained: int = Field(..., description="Marks obtained for this question")
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "submission_id": "sub_001",
                "user_id": "user_12345",
                "test_id": "test_2024_001",
                "question_id": "q_001",
                "submitted_answer": "A",
                "is_correct": True,
                "marks_obtained": 5
            }
        }

