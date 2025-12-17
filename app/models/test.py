from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class Subject(str, Enum):
    """19 possible subjects for questions"""
    QUANTITATIVE_APTITUDE = "quantitative_aptitude"
    DATA_INTERPRETATION = "data_interpretation"
    LOGICAL_REASONING = "logical_reasoning"
    VERBAL_ABILITY = "verbal_ability"
    READING_COMPREHENSION = "reading_comprehension"
    GEOMETRY = "geometry"
    ALGEBRA = "algebra"
    ARITHMETIC = "arithmetic"
    MODERN_MATHS = "modern_maths"
    VOCABULARY = "vocabulary"
    GRAMMAR = "grammar"
    PARA_JUMBLES = "para_jumbles"
    SENTENCE_CORRECTION = "sentence_correction"
    CRITICAL_REASONING = "critical_reasoning"
    ANALYTICAL_REASONING = "analytical_reasoning"
    DATA_SUFFICIENCY = "data_sufficiency"
    PERMUTATION_COMBINATION = "permutation_combination"
    PROBABILITY = "probability"
    TIME_SPEED_DISTANCE = "time_speed_distance"


class Question(BaseModel):
    """Question model"""
    question_id: str = Field(..., description="Unique question identifier")
    test_id: str = Field(..., description="Test this question belongs to")
    subject: Subject = Field(..., description="Subject tag for the question")
    correct_answer: str = Field(..., description="Correct answer option")
    marks: int = Field(default=5, description="Marks for correct answer")
    negative_marks: int = Field(default=-1, description="Marks for wrong answer")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "question_id": "q_001",
                "test_id": "test_2024_001",
                "subject": "quantitative_aptitude",
                "correct_answer": "A",
                "marks": 5,
                "negative_marks": -1
            }
        }


class Test(BaseModel):
    """Test model"""
    test_id: str = Field(..., description="Unique test identifier")
    test_name: str = Field(..., description="Name of the test")
    duration_minutes: int = Field(default=180, description="Test duration in minutes")
    total_questions: int = Field(..., description="Total number of questions")
    start_time: datetime = Field(..., description="Test start time")
    end_time: datetime = Field(..., description="Test end time")
    is_real_exam: bool = Field(default=True, description="Whether this is a real exam or mock")
    base_test_id: Optional[str] = Field(None, description="For mock tests, reference to real exam")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "test_id": "test_2024_001",
                "test_name": "CAT 2024",
                "duration_minutes": 180,
                "total_questions": 100,
                "start_time": "2024-11-24T09:00:00Z",
                "end_time": "2024-11-24T12:00:00Z",
                "is_real_exam": True
            }
        }

