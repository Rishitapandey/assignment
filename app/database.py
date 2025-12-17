from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from typing import Optional

class MongoDB:
    client: Optional[AsyncIOMotorClient] = None

db = MongoDB()

async def connect_to_mongo():
    """Create database connection"""
    db.client = AsyncIOMotorClient(settings.mongodb_url)
    # Test connection
    await db.client.admin.command('ping')
    print("Connected to MongoDB")

async def close_mongo_connection():
    """Close database connection"""
    if db.client:
        db.client.close()
        print("Disconnected from MongoDB")

def get_database():
    """Get database instance"""
    if db.client is None:
        raise RuntimeError("Database not connected. Ensure connect_to_mongo() is called during startup.")
    return db.client[settings.mongodb_db_name]

