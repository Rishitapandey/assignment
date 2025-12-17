from pydantic import BaseModel, Field
from typing import Dict, Optional, List
from app.models.result import SubjectScore


class ResultResponse(BaseModel):
    """Response schema for user result"""
    user_id: str
    test_id: str
    total_score: int
    total_questions: int
    correct_answers: int
    wrong_answers: int
    rank: Optional[int] = None
    percentile: Optional[float] = None
    subject_scores: Dict[str, SubjectScore] = {}


class LeaderboardEntry(BaseModel):
    """Single entry in leaderboard"""
    rank: int
    user_id: str
    total_score: int
    percentile: float


class LeaderboardResponse(BaseModel):
    """Response schema for leaderboard"""
    test_id: str
    total_participants: int
    leaderboard: List[LeaderboardEntry]
    page: int = 1
    page_size: int = 100

