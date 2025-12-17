from pydantic import BaseModel, Field
from typing import Dict, Optional


class PredictionRequest(BaseModel):
    """Request schema for prediction"""
    user_id: str = Field(..., description="Mock test user identifier")
    test_id: str = Field(..., description="Mock test identifier")
    total_score: int = Field(..., description="Total score obtained in mock test")
    subject_scores: Dict[str, int] = Field(default_factory=dict, description="Subject-wise scores")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "mock_user_001",
                "test_id": "mock_test_2025_001",
                "total_score": 425,
                "subject_scores": {
                    "quantitative_aptitude": 150,
                    "verbal_ability": 140,
                    "data_interpretation": 135
                }
            }
        }


class PredictionResponse(BaseModel):
    """Response schema for prediction"""
    user_id: str
    test_id: str
    predicted_rank: Optional[int] = None
    predicted_percentile: Optional[float] = None
    predicted_subject_percentiles: Dict[str, float] = Field(default_factory=dict)
    base_test_id: str
    confidence_score: Optional[float] = Field(None, description="Confidence in prediction (0-1)")

