"""
Script to seed sample data for testing.
This creates a sample test with questions and allows testing the API.
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
from app.config import settings
from app.models.test import Test, Question, Subject
import random


async def seed_data():
    """Seed sample test and questions"""
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.mongodb_db_name]
    
    # Create a sample test
    test_id = "test_2024_001"
    test = Test(
        test_id=test_id,
        test_name="CAT 2024 Sample Test",
        duration_minutes=180,
        total_questions=100,
        start_time=datetime.utcnow() - timedelta(days=30),
        end_time=datetime.utcnow() - timedelta(days=30, hours=-3),
        is_real_exam=True
    )
    
    await db.tests.update_one(
        {"test_id": test_id},
        {"$set": test.model_dump()},
        upsert=True
    )
    
    print(f"✅ Created test: {test_id}")
    
    # Create sample questions
    subjects = list(Subject)
    questions = []
    
    for i in range(1, 101):
        question_id = f"q_{i:03d}"
        subject = random.choice(subjects)
        correct_answer = random.choice(["A", "B", "C", "D"])
        
        question = Question(
            question_id=question_id,
            test_id=test_id,
            subject=subject.value,
            correct_answer=correct_answer,
            marks=5,
            negative_marks=-1
        )
        
        questions.append(question.model_dump())
    
    # Insert questions in batches
    await db.questions.insert_many(questions)
    print(f"✅ Created {len(questions)} questions")
    
    # Create a mock test
    mock_test_id = "mock_test_2025_001"
    mock_test = Test(
        test_id=mock_test_id,
        test_name="CAT 2025 Mock Test",
        duration_minutes=180,
        total_questions=100,
        start_time=datetime.utcnow(),
        end_time=datetime.utcnow() + timedelta(hours=3),
        is_real_exam=False,
        base_test_id=test_id
    )
    
    await db.tests.update_one(
        {"test_id": mock_test_id},
        {"$set": mock_test.model_dump()},
        upsert=True
    )
    
    print(f"✅ Created mock test: {mock_test_id}")
    
    client.close()
    print("✅ Seeding complete!")


if __name__ == "__main__":
    asyncio.run(seed_data())

