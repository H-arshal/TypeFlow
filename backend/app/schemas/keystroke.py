from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class KeystrokeCreate(BaseModel):
    """Schema for a single keystroke event"""
    timestamp: int = Field(..., description="Timestamp in milliseconds")
    expected_char: str = Field(..., max_length=1, description="Expected character")
    typed_char: str = Field(..., max_length=1, description="Typed character")
    inter_key_latency: int = Field(default=0, description="Time since last keystroke in ms")
    position_in_word: int = Field(default=0, description="Position in current word")
    word_length: int = Field(default=0, description="Length of current word")
    correct: bool = Field(..., description="Whether keystroke was correct")


class KeystrokeBatchCreate(BaseModel):
    """Schema for batch keystroke submission"""
    session_id: str = Field(..., description="Session identifier")
    user_id: str = Field(..., description="User identifier")
    keystrokes: List[KeystrokeCreate] = Field(..., description="List of keystroke events")

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "sess-123",
                "user_id": "user-456",
                "keystrokes": [
                    {
                        "timestamp": 1702637000000,
                        "expected_char": "a",
                        "typed_char": "a",
                        "inter_key_latency": 45,
                        "position_in_word": 0,
                        "word_length": 5,
                        "correct": True
                    }
                ]
            }
        }


class SessionStats(BaseModel):
    """Schema for session statistics"""
    session_id: str
    total_keystrokes: int
    accuracy: float = Field(..., description="Accuracy percentage (0-100)")
    avg_latency_ms: float
    estimated_wpm: float
    duration_seconds: float


class UserCreate(BaseModel):
    """Schema for creating a new user"""
    email: str = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "username": "typingpro"
            }
        }


class UserResponse(BaseModel):
    """Schema for user data response"""
    id: str
    email: str
    username: str
    created_at: datetime
    total_sessions: int
    all_time_accuracy: float
    all_time_avg_wpm: float


class ExerciseResponse(BaseModel):
    """Schema for exercise data"""
    id: str
    text: str
    difficulty_level: str
    word_count: int
    char_count: int


class WeakestKeysResponse(BaseModel):
    """Schema for weakest keys analysis"""
    user_id: str
    weakest_keys: List[str]
    total_observations: int


class KeySkillDetail(BaseModel):
    """Detailed skill information for a single key"""
    skill: float = Field(..., description="Combined skill score (0-1)")
    accuracy: float = Field(..., description="Accuracy score (0-1)")
    observations: int = Field(..., description="Number of keystrokes observed")
    avg_latency_ms: float = Field(..., description="Average latency in milliseconds")


class SkillProfileResponse(BaseModel):
    """Complete skill profile for a user"""
    user_id: str
    overall_skill: float = Field(..., description="Overall typing skill (0-1)")
    total_observations: int
    per_key_skills: dict[str, KeySkillDetail] = Field(..., description="Skill breakdown per key")
    weakest_keys: List[str] = Field(..., description="Keys with lowest skill")
    strongest_keys: List[str] = Field(..., description="Keys with highest skill")
    hardest_bigrams: List[str] = Field(default_factory=list, description="Most difficult character pairs")
