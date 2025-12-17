from typing import Optional
from datetime import datetime
import uuid
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.submission import Submission
from app.models.test import Question
from app.database import get_database


class SubmissionService:
    """Service for handling user submissions"""
    
    def __init__(self):
        self._db: Optional[AsyncIOMotorDatabase] = None
        self._submissions_collection = None
        self._questions_collection = None
    
    @property
    def db(self) -> AsyncIOMotorDatabase:
        """Lazy database access"""
        if self._db is None:
            self._db = get_database()
        return self._db
    
    @property
    def submissions_collection(self):
        """Lazy collection access"""
        if self._submissions_collection is None:
            self._submissions_collection = self.db.submissions
        return self._submissions_collection
    
    @property
    def questions_collection(self):
        """Lazy collection access"""
        if self._questions_collection is None:
            self._questions_collection = self.db.questions
        return self._questions_collection
    
    async def submit_answer(
        self,
        user_id: str,
        test_id: str,
        question_id: str,
        submitted_answer: str
    ) -> Submission:
        """
        Submit an answer and store it efficiently.
        This is optimized for high-volume writes.
        """
        # Get question details to check correctness
        question_doc = await self.questions_collection.find_one({
            "question_id": question_id,
            "test_id": test_id
        })
        
        if not question_doc:
            raise ValueError(f"Question {question_id} not found for test {test_id}")
        
        question = Question(**question_doc)
        
        # Check if answer is correct
        is_correct = submitted_answer.strip().upper() == question.correct_answer.strip().upper()
        
        # Calculate marks
        marks_obtained = question.marks if is_correct else question.negative_marks
        
        # Create submission document
        submission_id = f"sub_{uuid.uuid4().hex[:12]}"
        submission = Submission(
            submission_id=submission_id,
            user_id=user_id,
            test_id=test_id,
            question_id=question_id,
            submitted_answer=submitted_answer,
            is_correct=is_correct,
            marks_obtained=marks_obtained,
            submitted_at=datetime.utcnow()
        )
        
        # Insert submission (MongoDB handles high-volume writes efficiently)
        try:
            await self.submissions_collection.insert_one(submission.model_dump())
        except Exception as e:
            # Check if it's a duplicate key error
            if "duplicate" in str(e).lower() or "E11000" in str(e):
                raise ValueError("Answer already submitted for this question")
            raise
        
        return submission
    
    async def get_user_submissions(
        self,
        user_id: str,
        test_id: str
    ) -> list[Submission]:
        """Get all submissions for a user in a test"""
        cursor = self.submissions_collection.find({
            "user_id": user_id,
            "test_id": test_id
        })
        submissions = await cursor.to_list(length=None)
        return [Submission(**sub) for sub in submissions]
    
    async def check_duplicate_submission(
        self,
        user_id: str,
        test_id: str,
        question_id: str
    ) -> bool:
        """Check if user has already submitted an answer for this question"""
        existing = await self.submissions_collection.find_one({
            "user_id": user_id,
            "test_id": test_id,
            "question_id": question_id
        })
        return existing is not None

