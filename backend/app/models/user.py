from sqlalchemy import Column, String, DateTime, Integer, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)  # Bcrypt hashed password
    is_active = Column(Boolean, default=True)  # For account deactivation
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Stats
    total_sessions = Column(Integer, default=0)
    all_time_accuracy = Column(Float, default=0.0)
    all_time_avg_wpm = Column(Float, default=0.0)
    
    # Skill profile (JSON for flexibility)
    skill_profile = Column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<User {self.username}>"


class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    
    # Session stats
    total_keystrokes = Column(Integer, default=0)
    accuracy = Column(Float, default=0.0)  # 0-1
    avg_wpm = Column(Float, default=0.0)
    avg_latency_ms = Column(Float, default=0.0)
    
    # Error patterns
    error_count = Column(Integer, default=0)
    error_keys = Column(JSON, nullable=True)  # { 'a': 5, 'b': 3 }

    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Session {self.id}>"


class Keystroke(Base):
    __tablename__ = "keystrokes"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, index=True, nullable=False)
    user_id = Column(String, index=True, nullable=False)
    
    # Timing
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    inter_key_latency = Column(Integer, default=0)  # milliseconds
    
    # Character data
    expected_char = Column(String(1), nullable=False)
    typed_char = Column(String(1), nullable=False)
    correct = Column(Boolean, default=False)
    
    # Context
    position_in_word = Column(Integer, default=0)
    word_length = Column(Integer, default=0)
    position_in_exercise = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Keystroke {self.expected_char}→{self.typed_char}>"


class Exercise(Base):
    __tablename__ = "exercises"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    text = Column(String(500), nullable=False)
    difficulty_level = Column(String(20), default="medium")  # easy, medium, hard
    word_count = Column(Integer, default=0)
    char_count = Column(Integer, default=0)
    target_keys = Column(JSON, nullable=True)  # Keys this exercise focuses on

    
    created_at = Column(DateTime, default=datetime.utcnow)
    used_count = Column(Integer, default=0)  # For recommendations
    
    def __repr__(self):
        return f"<Exercise {self.id}>"
