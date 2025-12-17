from typing import Dict, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class SubjectScore(BaseModel):
    """Subject-wise score breakdown"""
    subject: str = Field(..., description="Subject name")
    total_questions: int = Field(default=0, description="Total questions in this subject")
    correct_answers: int = Field(default=0, description="Number of correct answers")
    wrong_answers: int = Field(default=0, description="Number of wrong answers")
    marks_obtained: int = Field(default=0, description="Total marks obtained")
    percentile: Optional[float] = Field(None, description="Subject-wise percentile")
    
    class Config:
        json_schema_extra = {
            "example": {
                "subject": "quantitative_aptitude",
                "total_questions": 34,
                "correct_answers": 28,
                "wrong_answers": 6,
                "marks_obtained": 134,
                "percentile": 95.5
            }
        }


class Result(BaseModel):
    """Final result for a user in a test"""
    result_id: str = Field(..., description="Unique result identifier")
    user_id: str = Field(..., description="User identifier")
    test_id: str = Field(..., description="Test identifier")
    total_score: int = Field(default=0, description="Total marks obtained")
    total_questions: int = Field(default=0, description="Total questions attempted")
    correct_answers: int = Field(default=0, description="Total correct answers")
    wrong_answers: int = Field(default=0, description="Total wrong answers")
    rank: Optional[int] = Field(None, description="Overall rank")
    percentile: Optional[float] = Field(None, description="Overall percentile")
    subject_scores: Dict[str, SubjectScore] = Field(default_factory=dict, description="Subject-wise scores")
    computed_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "result_id": "result_001",
                "user_id": "user_12345",
                "test_id": "test_2024_001",
                "total_score": 450,
                "total_questions": 100,
                "correct_answers": 90,
                "wrong_answers": 10,
                "rank": 1250,
                "percentile": 98.75,
                "subject_scores": {}
            }
        }

