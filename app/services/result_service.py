from typing import List, Dict, Optional
from datetime import datetime
import uuid
import asyncio
import numpy as np
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.result import Result, SubjectScore
from app.models.submission import Submission
from app.database import get_database


class ResultService:
    """
    Service for computing and managing test results.
    Handles rank and percentile calculations at scale.
    """
    
    def __init__(self):
        self._db: Optional[AsyncIOMotorDatabase] = None
        self._submissions_collection = None
        self._results_collection = None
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
    def results_collection(self):
        """Lazy collection access"""
        if self._results_collection is None:
            self._results_collection = self.db.results
        return self._results_collection
    
    @property
    def questions_collection(self):
        """Lazy collection access"""
        if self._questions_collection is None:
            self._questions_collection = self.db.questions
        return self._questions_collection
    
    async def compute_user_result(
        self,
        user_id: str,
        test_id: str,
        force_recompute: bool = False
    ) -> Result:
        """
        Compute result for a single user.
        Can be called during exam or after exam ends.
        """
        # Check if result already exists
        if not force_recompute:
            existing = await self.results_collection.find_one({
                "user_id": user_id,
                "test_id": test_id
            })
            if existing:
                return Result(**existing)
        
        # Get all submissions for this user
        cursor = self.submissions_collection.find({
            "user_id": user_id,
            "test_id": test_id
        })
        submissions = await cursor.to_list(length=None)
        
        if not submissions:
            raise ValueError(f"No submissions found for user {user_id} in test {test_id}")
        
        # Calculate aggregate scores
        total_score = sum(sub["marks_obtained"] for sub in submissions)
        total_questions = len(submissions)
        correct_answers = sum(1 for sub in submissions if sub["is_correct"])
        wrong_answers = total_questions - correct_answers
        
        # Calculate subject-wise scores
        subject_scores: Dict[str, SubjectScore] = {}
        
        # Get question details to map to subjects
        question_ids = [sub["question_id"] for sub in submissions]
        questions_cursor = self.questions_collection.find({
            "question_id": {"$in": question_ids}
        })
        questions = {q["question_id"]: q for q in await questions_cursor.to_list(length=None)}
        
        # Group by subject
        subject_stats: Dict[str, Dict] = {}
        for sub in submissions:
            question = questions.get(sub["question_id"])
            if not question:
                continue
            
            subject = question["subject"]
            if subject not in subject_stats:
                subject_stats[subject] = {
                    "total": 0,
                    "correct": 0,
                    "wrong": 0,
                    "marks": 0
                }
            
            subject_stats[subject]["total"] += 1
            if sub["is_correct"]:
                subject_stats[subject]["correct"] += 1
            else:
                subject_stats[subject]["wrong"] += 1
            subject_stats[subject]["marks"] += sub["marks_obtained"]
        
        # Create SubjectScore objects
        for subject, stats in subject_stats.items():
            subject_scores[subject] = SubjectScore(
                subject=subject,
                total_questions=stats["total"],
                correct_answers=stats["correct"],
                wrong_answers=stats["wrong"],
                marks_obtained=stats["marks"]
            )
        
        # Create result
        result_id = f"result_{uuid.uuid4().hex[:12]}"
        result = Result(
            result_id=result_id,
            user_id=user_id,
            test_id=test_id,
            total_score=total_score,
            total_questions=total_questions,
            correct_answers=correct_answers,
            wrong_answers=wrong_answers,
            subject_scores=subject_scores,
            computed_at=datetime.utcnow()
        )
        
        # Upsert result
        await self.results_collection.update_one(
            {"user_id": user_id, "test_id": test_id},
            {"$set": result.model_dump()},
            upsert=True
        )
        
        return result
    
    async def compute_all_results(self, test_id: str) -> int:
        """
        Compute results for all users in a test.
        This is optimized for batch processing.
        Returns number of results computed.
        """
        # Get all unique user_ids who submitted
        pipeline = [
            {"$match": {"test_id": test_id}},
            {"$group": {"_id": "$user_id"}},
            {"$project": {"user_id": "$_id", "_id": 0}}
        ]
        
        cursor = self.submissions_collection.aggregate(pipeline)
        user_ids = [doc["user_id"] async for doc in cursor]
        
        # Compute result for each user
        count = 0
        for user_id in user_ids:
            await self.compute_user_result(user_id, test_id, force_recompute=True)
            count += 1
        
        return count
    
    async def compute_ranks_and_percentiles(self, test_id: str) -> int:
        """
        Compute ranks and percentiles for all users in a test.
        This uses efficient algorithms for large datasets.
        Returns number of results updated.
        """
        # Get all results sorted by score (descending)
        cursor = self.results_collection.find(
            {"test_id": test_id}
        ).sort("total_score", -1)
        
        results = await cursor.to_list(length=None)
        
        if not results:
            return 0
        
        total_users = len(results)
        scores = [r["total_score"] for r in results]
        
        # Compute percentiles using numpy for efficiency
        # Percentile = (Number of people below you / Total people) * 100
        score_to_percentile = {}
        unique_scores = sorted(set(scores), reverse=True)
        
        for score in unique_scores:
            # Count users with score less than this
            users_below = sum(1 for s in scores if s < score)
            percentile = (users_below / total_users) * 100
            score_to_percentile[score] = percentile
        
        # Assign ranks and percentiles
        rank = 1
        updates = []
        
        for i, result in enumerate(results):
            score = result["total_score"]
            
            # Handle ties: same rank for same score
            if i > 0 and results[i-1]["total_score"] != score:
                rank = i + 1
            
            percentile = score_to_percentile[score]
            
            # Compute subject-wise percentiles
            subject_percentiles = {}
            if "subject_scores" in result:
                for subject, subj_score in result["subject_scores"].items():
                    # Get all scores for this subject
                    subject_scores_list = []
                    for r in results:
                        if "subject_scores" in r and subject in r["subject_scores"]:
                            subject_scores_list.append(
                                r["subject_scores"][subject]["marks_obtained"]
                            )
                    
                    if subject_scores_list:
                        subj_mark = subj_score["marks_obtained"]
                        users_below = sum(1 for s in subject_scores_list if s < subj_mark)
                        subj_percentile = (users_below / len(subject_scores_list)) * 100
                        subject_percentiles[subject] = subj_percentile
            
            # Update result
            updates.append({
                "filter": {"result_id": result["result_id"]},
                "update": {
                    "$set": {
                        "rank": rank,
                        "percentile": percentile,
                        **{f"subject_scores.{subj}.percentile": pct
                           for subj, pct in subject_percentiles.items()}
                    }
                }
            })
        
        # Bulk update
        if updates:
            bulk_ops = [
                self.results_collection.update_one(
                    update["filter"],
                    update["update"]
                )
                for update in updates
            ]
            await asyncio.gather(*bulk_ops)
        
        return len(updates)
    
    async def get_user_result(
        self,
        user_id: str,
        test_id: str
    ) -> Optional[Result]:
        """Get result for a specific user"""
        result_doc = await self.results_collection.find_one({
            "user_id": user_id,
            "test_id": test_id
        })
        
        if not result_doc:
            return None
        
        return Result(**result_doc)
    
    async def get_leaderboard(
        self,
        test_id: str,
        page: int = 1,
        page_size: int = 100
    ) -> tuple[List[Result], int]:
        """
        Get leaderboard for a test with pagination.
        Returns (results, total_count)
        """
        skip = (page - 1) * page_size
        
        # Get total count
        total_count = await self.results_collection.count_documents({"test_id": test_id})
        
        # Get paginated results
        cursor = self.results_collection.find(
            {"test_id": test_id}
        ).sort("rank", 1).skip(skip).limit(page_size)
        
        results = await cursor.to_list(length=page_size)
        return [Result(**r) for r in results], total_count

