from typing import Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.result import Result
from app.database import get_database


class PredictionService:
    """
    Service for predicting ranks and percentiles for mock test takers
    based on real exam result distributions.
    """
    
    def __init__(self):
        self._db: Optional[AsyncIOMotorDatabase] = None
        self._results_collection = None
        self._tests_collection = None
    
    @property
    def db(self) -> AsyncIOMotorDatabase:
        """Lazy database access"""
        if self._db is None:
            self._db = get_database()
        return self._db
    
    @property
    def results_collection(self):
        """Lazy collection access"""
        if self._results_collection is None:
            self._results_collection = self.db.results
        return self._results_collection
    
    @property
    def tests_collection(self):
        """Lazy collection access"""
        if self._tests_collection is None:
            self._tests_collection = self.db.tests
        return self._tests_collection
    
    async def predict_result(
        self,
        user_id: str,
        mock_test_id: str,
        total_score: int,
        subject_scores: Dict[str, int]
    ) -> Dict:
        """
        Predict rank and percentile for a mock test taker.
        
        Approach:
        1. Find the base real exam that this mock test is modeled after
        2. Get the score distribution from the real exam
        3. Compare mock user's score with real exam distribution
        4. Predict rank and percentile based on position in distribution
        """
        # Get mock test details to find base test
        mock_test = await self.tests_collection.find_one({"test_id": mock_test_id})
        
        if not mock_test:
            raise ValueError(f"Mock test {mock_test_id} not found")
        
        base_test_id = mock_test.get("base_test_id")
        if not base_test_id:
            raise ValueError(f"Mock test {mock_test_id} has no base_test_id")
        
        # Get all results from base real exam
        cursor = self.results_collection.find(
            {"test_id": base_test_id}
        ).sort("total_score", -1)
        
        base_results = await cursor.to_list(length=None)
        
        if not base_results:
            raise ValueError(f"No results found for base test {base_test_id}")
        
        # Build score distribution
        base_scores = [r["total_score"] for r in base_results]
        total_participants = len(base_scores)
        
        # Find position in distribution
        # Count how many users scored less than mock user
        users_below = sum(1 for score in base_scores if score < total_score)
        users_above = sum(1 for score in base_scores if score > total_score)
        users_equal = sum(1 for score in base_scores if score == total_score)
        
        # Predict rank (1-indexed, lower is better)
        # If user's score matches existing scores, assign average rank
        if users_equal > 0:
            # Average rank for tied scores
            predicted_rank = users_above + 1 + (users_equal - 1) / 2
        else:
            predicted_rank = users_above + 1
        
        # Predict percentile
        # Percentile = (Users below / Total users) * 100
        predicted_percentile = (users_below / total_participants) * 100
        
        # Predict subject-wise percentiles
        predicted_subject_percentiles = {}
        
        for subject, mock_subj_score in subject_scores.items():
            # Get all subject scores from base exam
            base_subject_scores = []
            for result in base_results:
                if "subject_scores" in result and subject in result["subject_scores"]:
                    base_subject_scores.append(
                        result["subject_scores"][subject]["marks_obtained"]
                    )
            
            if base_subject_scores:
                users_below_subj = sum(1 for s in base_subject_scores if s < mock_subj_score)
                subj_percentile = (users_below_subj / len(base_subject_scores)) * 100
                predicted_subject_percentiles[subject] = subj_percentile
        
        # Calculate confidence score
        # Higher confidence if score is in middle range (more data points)
        # Lower confidence if score is at extremes
        score_range = max(base_scores) - min(base_scores)
        if score_range > 0:
            score_position = (total_score - min(base_scores)) / score_range
            # Confidence is higher in middle range (0.3 to 0.7)
            if 0.3 <= score_position <= 0.7:
                confidence = 0.9
            elif 0.1 <= score_position <= 0.9:
                confidence = 0.7
            else:
                confidence = 0.5
        else:
            confidence = 0.5
        
        return {
            "user_id": user_id,
            "test_id": mock_test_id,
            "predicted_rank": int(predicted_rank),
            "predicted_percentile": round(predicted_percentile, 2),
            "predicted_subject_percentiles": {
                k: round(v, 2) for k, v in predicted_subject_percentiles.items()
            },
            "base_test_id": base_test_id,
            "confidence_score": round(confidence, 2)
        }
    
    async def get_base_test_distribution(self, base_test_id: str) -> Dict:
        """
        Get score distribution statistics for a base test.
        Useful for understanding the distribution before making predictions.
        """
        cursor = self.results_collection.find(
            {"test_id": base_test_id}
        ).sort("total_score", -1)
        
        results = await cursor.to_list(length=None)
        
        if not results:
            return {}
        
        scores = [r["total_score"] for r in results]
        
        return {
            "total_participants": len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
            "median_score": sorted(scores)[len(scores) // 2],
            "p25_score": sorted(scores)[len(scores) // 4],
            "p75_score": sorted(scores)[3 * len(scores) // 4],
            "mean_score": sum(scores) / len(scores)
        }

