from fastapi import APIRouter, HTTPException, status, Query
from app.schemas.result import ResultResponse, LeaderboardResponse, LeaderboardEntry
from app.services.result_service import ResultService
from typing import Optional

router = APIRouter(prefix="/results", tags=["Results"])
result_service = ResultService()


@router.get("/user/{user_id}/test/{test_id}", response_model=ResultResponse)
async def get_user_result(user_id: str, test_id: str):
    """
    Get result for a specific user in a test.
    Returns overall score, rank, percentile, and subject-wise breakdown.
    """
    result = await result_service.get_user_result(user_id, test_id)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Result not found for user {user_id} in test {test_id}"
        )
    
    return ResultResponse(
        user_id=result.user_id,
        test_id=result.test_id,
        total_score=result.total_score,
        total_questions=result.total_questions,
        correct_answers=result.correct_answers,
        wrong_answers=result.wrong_answers,
        rank=result.rank,
        percentile=result.percentile,
        subject_scores=result.subject_scores
    )


@router.post("/compute/{test_id}", status_code=status.HTTP_202_ACCEPTED)
async def compute_results(test_id: str, include_ranks: bool = Query(True, description="Compute ranks and percentiles")):
    """
    Compute results for all users in a test.
    This triggers batch computation of scores, ranks, and percentiles.
    
    Note: For large tests (1M+ users), this should be run as a background job.
    """
    try:
        # Compute all user results
        count = await result_service.compute_all_results(test_id)
        
        # Compute ranks and percentiles if requested
        if include_ranks:
            updated = await result_service.compute_ranks_and_percentiles(test_id)
            return {
                "message": f"Results computed for {count} users. Ranks and percentiles updated for {updated} users.",
                "test_id": test_id,
                "users_processed": count
            }
        
        return {
            "message": f"Results computed for {count} users.",
            "test_id": test_id,
            "users_processed": count
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error computing results: {str(e)}"
        )


@router.get("/leaderboard/{test_id}", response_model=LeaderboardResponse)
async def get_leaderboard(
    test_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(100, ge=1, le=1000, description="Results per page")
):
    """
    Get leaderboard for a test with pagination.
    Returns ranked list of users sorted by score (highest first).
    """
    try:
        results, total_count = await result_service.get_leaderboard(
            test_id=test_id,
            page=page,
            page_size=page_size
        )
        
        leaderboard_entries = [
            LeaderboardEntry(
                rank=result.rank or 0,
                user_id=result.user_id,
                total_score=result.total_score,
                percentile=result.percentile or 0.0
            )
            for result in results
        ]
        
        return LeaderboardResponse(
            test_id=test_id,
            total_participants=total_count,
            leaderboard=leaderboard_entries,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching leaderboard: {str(e)}"
        )

