from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class User(BaseModel):
    """User model for exam takers"""
    user_id: str = Field(..., description="Unique user identifier")
    email: Optional[str] = None
    name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_12345",
                "email": "user@example.com",
                "name": "John Doe"
            }
        }

