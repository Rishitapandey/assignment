from fastapi import APIRouter, HTTPException, status
from app.schemas.submission import SubmitAnswerRequest, SubmitAnswerResponse
from app.services.submission_service import SubmissionService
from datetime import datetime

router = APIRouter(prefix="/submit-answer", tags=["Submissions"])
submission_service = SubmissionService()


@router.post("", response_model=SubmitAnswerResponse, status_code=status.HTTP_201_CREATED)
async def submit_answer(request: SubmitAnswerRequest):
    """
    Submit an answer for a question.
    
    This endpoint efficiently stores user submissions with:
    - Automatic correctness checking
    - Marks calculation (correct: +5, wrong: -1)
    - Duplicate submission prevention
    - Optimized for high-volume writes
    """
    try:
        # Check for duplicate submission
        is_duplicate = await submission_service.check_duplicate_submission(
            request.user_id,
            request.test_id,
            request.question_id
        )
        
        if is_duplicate:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Answer already submitted for this question"
            )
        
        # Submit answer
        submission = await submission_service.submit_answer(
            user_id=request.user_id,
            test_id=request.test_id,
            question_id=request.question_id,
            submitted_answer=request.submitted_answer
        )
        
        return SubmitAnswerResponse(
            submission_id=submission.submission_id,
            is_correct=submission.is_correct,
            marks_obtained=submission.marks_obtained,
            message="Answer submitted successfully",
            submitted_at=submission.submitted_at
        )
    
    except ValueError as e:
        error_msg = str(e)
        # Check if it's a duplicate error
        if "already submitted" in error_msg.lower() or "duplicate" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_msg
        )
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        # Check for MongoDB duplicate key error
        if "duplicate" in error_msg.lower() or "E11000" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Answer already submitted for this question"
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error submitting answer: {error_msg}"
        )

