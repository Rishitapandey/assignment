"""
Utility functions for creating MongoDB indexes.
Indexes are critical for performance at scale.
"""
from app.database import get_database


async def create_indexes():
    """
    Create all necessary indexes for optimal query performance.
    
    Indexing Strategy:
    1. Submissions: Index on (user_id, test_id) for user result queries
    2. Submissions: Index on (test_id, question_id) for question analytics
    3. Submissions: Unique index on (user_id, test_id, question_id) to prevent duplicates
    4. Results: Index on (test_id, rank) for leaderboard queries
    5. Results: Index on (user_id, test_id) for user result lookup
    6. Questions: Index on (test_id, subject) for subject-wise queries
    """
    db = get_database()
    
    # Submissions collection indexes
    submissions = db.submissions
    
    # Compound index for user submissions lookup
    await submissions.create_index([("user_id", 1), ("test_id", 1)])
    
    # Compound index for test-wide queries
    await submissions.create_index([("test_id", 1), ("question_id", 1)])
    
    # Unique index to prevent duplicate submissions
    await submissions.create_index(
        [("user_id", 1), ("test_id", 1), ("question_id", 1)],
        unique=True
    )
    
    # Index on submission time for time-based queries
    await submissions.create_index([("submitted_at", -1)])
    
    # Results collection indexes
    results = db.results
    
    # Compound index for leaderboard queries (sorted by rank)
    await results.create_index([("test_id", 1), ("rank", 1)])
    
    # Compound index for user result lookup
    await results.create_index([("user_id", 1), ("test_id", 1)], unique=True)
    
    # Index on total_score for percentile calculations
    await results.create_index([("test_id", 1), ("total_score", -1)])
    
    # Questions collection indexes
    questions = db.questions
    
    # Index for test questions lookup
    await questions.create_index([("test_id", 1)])
    
    # Compound index for subject-wise queries
    await questions.create_index([("test_id", 1), ("subject", 1)])
    
    # Unique index on question_id per test
    await questions.create_index([("test_id", 1), ("question_id", 1)], unique=True)
    
    # Tests collection indexes
    tests = db.tests
    
    # Index on test_id
    await tests.create_index([("test_id", 1)], unique=True)
    
    # Index for finding base tests
    await tests.create_index([("base_test_id", 1)])
    
    print("✅ All indexes created successfully")

