from fastapi import APIRouter, HTTPException, status
from app.schemas.prediction import PredictionRequest, PredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/predict", tags=["Predictions"])
prediction_service = PredictionService()


@router.post("", response_model=PredictionResponse)
async def predict_result(request: PredictionRequest):
    """
    Predict rank and percentile for a mock test taker.
    
    This endpoint compares the mock test user's score with the distribution
    from the real exam (base test) to predict:
    - Predicted Rank
    - Predicted Percentile
    - Predicted Subject-wise Percentiles
    
    Approach:
    - Finds the base real exam that the mock test is modeled after
    - Compares mock user's score with real exam score distribution
    - Predicts position in distribution
    """
    try:
        prediction = await prediction_service.predict_result(
            user_id=request.user_id,
            mock_test_id=request.test_id,
            total_score=request.total_score,
            subject_scores=request.subject_scores
        )
        
        return PredictionResponse(**prediction)
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error predicting result: {str(e)}"
        )


@router.get("/distribution/{base_test_id}")
async def get_distribution(base_test_id: str):
    """
    Get score distribution statistics for a base test.
    Useful for understanding the distribution before making predictions.
    """
    try:
        distribution = await prediction_service.get_base_test_distribution(base_test_id)
        
        if not distribution:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No results found for base test {base_test_id}"
            )
        
        return distribution
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching distribution: {str(e)}"
        )

