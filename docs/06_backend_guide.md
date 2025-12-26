# Backend Implementation Guide - Phase 1

## 📊 Database Models (SQLAlchemy)

### Step 1: Database Connection

**backend/app/models/database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool
from ..core.config import settings
import logging

logger = logging.getLogger(__name__)

# Create engine
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=NullPool,  # Better for concurrent connections
    echo=True  # Log SQL queries
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependency for FastAPI endpoints"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize all database tables"""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
```

### Step 2: User Model

**backend/app/models/user.py**

```python
from sqlalchemy import Column, String, DateTime, Integer, Float, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Stats
    total_sessions = Column(Integer, default=0)
    all_time_accuracy = Column(Float, default=0.0)
    all_time_avg_wpm = Column(Float, default=0.0)
    
    # Skill profile (JSON for flexibility)
    skill_profile = Column(JSON, nullable=True)
    
    # Relationships
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    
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
    error_keys = Column(JSON, default={})  # { 'a': 5, 'b': 3 }
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    keystrokes = relationship("Keystroke", back_populates="session", cascade="all, delete-orphan")
    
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
    correct = Column(Integer, default=0)  # Boolean stored as 0/1
    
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
    target_keys = Column(JSON, default=[])  # Keys this exercise focuses on
    
    created_at = Column(DateTime, default=datetime.utcnow)
    used_count = Column(Integer, default=0)  # For recommendations
    
    def __repr__(self):
        return f"<Exercise {self.id}>"
```

### Step 3: Pydantic Schemas

**backend/app/schemas/keystroke.py**

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class KeystrokeCreate(BaseModel):
    timestamp: int
    expected_char: str
    typed_char: str
    inter_key_latency: int
    position_in_word: int
    word_length: int
    correct: bool

class KeystrokeBatchCreate(BaseModel):
    session_id: str
    user_id: str
    keystrokes: List[KeystrokeCreate]

class SessionStats(BaseModel):
    session_id: str
    total_keystrokes: int
    accuracy: float  # 0-100
    avg_latency_ms: float
    estimated_wpm: float
    duration_seconds: float

class UserStats(BaseModel):
    user_id: str
    total_sessions: int
    all_time_accuracy: float
    all_time_avg_wpm: float
    weakest_keys: List[str]
    improvement_rate: float
```

---

## 🎯 API Endpoints - Phase 1

### Keystrokes API

**backend/app/api/keystrokes.py**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from datetime import datetime, timedelta
import json

from ..models.database import get_db
from ..models.user import User, Session as DBSession, Keystroke
from ..schemas.keystroke import KeystrokeBatchCreate, SessionStats
from ..ml.skill_model import PerKeySkillModel

router = APIRouter()

@router.post("/batch")
async def ingest_keystroke_batch(
    batch: KeystrokeBatchCreate,
    db: Session = Depends(get_db)
):
    """
    Ingest a batch of keystroke events from frontend
    """
    try:
        session_id = batch.session_id
        user_id = batch.user_id
        keystrokes = batch.keystrokes
        
        if not keystrokes:
            raise HTTPException(status_code=400, detail="Empty keystroke batch")
        
        # Get or create session
        db_session = db.query(DBSession).filter_by(id=session_id).first()
        if not db_session:
            db_session = DBSession(
                id=session_id,
                user_id=user_id,
                started_at=datetime.utcnow()
            )
            db.add(db_session)
        
        # Store keystrokes
        for ks in keystrokes:
            keystroke = Keystroke(
                session_id=session_id,
                user_id=user_id,
                timestamp=datetime.fromtimestamp(ks.timestamp / 1000),
                expected_char=ks.expected_char,
                typed_char=ks.typed_char,
                inter_key_latency=ks.inter_key_latency,
                position_in_word=ks.position_in_word,
                word_length=ks.word_length,
                correct=1 if ks.correct else 0
            )
            db.add(keystroke)
        
        db.session.total_keystrokes += len(keystrokes)
        db.commit()
        
        return {
            "status": "success",
            "count": len(keystrokes),
            "session_id": session_id
        }
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}/stats", response_model=SessionStats)
async def get_session_stats(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get aggregated statistics for a session"""
    keystrokes = db.query(Keystroke)\
        .filter_by(session_id=session_id)\
        .all()
    
    if not keystrokes:
        raise HTTPException(status_code=404, detail="Session not found")
    
    total = len(keystrokes)
    correct = sum(ks.correct for ks in keystrokes)
    accuracy = (correct / total * 100) if total > 0 else 0
    
    latencies = [ks.inter_key_latency for ks in keystrokes if ks.inter_key_latency > 0]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    
    if len(keystrokes) >= 2:
        duration = (keystrokes[-1].timestamp - keystrokes[0].timestamp).total_seconds()
    else:
        duration = 0
    
    wpm = (total / 5) / (duration / 60) if duration > 0 else 0
    
    return SessionStats(
        session_id=session_id,
        total_keystrokes=total,
        accuracy=round(accuracy, 2),
        avg_latency_ms=round(avg_latency, 2),
        estimated_wpm=round(wpm, 2),
        duration_seconds=round(duration, 2)
    )


@router.get("/user/{user_id}/weakest-keys")
async def get_weakest_keys(
    user_id: str,
    top_k: int = 10,
    db: Session = Depends(get_db)
):
    """Get top K most problematic keys for a user"""
    keystrokes = db.query(Keystroke)\
        .filter_by(user_id=user_id)\
        .all()
    
    if not keystrokes:
        raise HTTPException(status_code=404, detail="User has no typing data")
    
    # Build skill model from stored keystrokes
    skill_model = PerKeySkillModel(user_id)
    for ks in keystrokes:
        skill_model.update_key(ks.typed_char, bool(ks.correct))
    
    weakest = skill_model.get_weakest_keys(top_k)
    
    return {
        "user_id": user_id,
        "weakest_keys": weakest,
        "total_observations": len(keystrokes)
    }


@router.post("/session/{session_id}/end")
async def end_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """End a typing session and compute final stats"""
    db_session = db.query(DBSession).filter_by(id=session_id).first()
    
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db_session.ended_at = datetime.utcnow()
    
    # Get session keystrokes
    keystrokes = db.query(Keystroke).filter_by(session_id=session_id).all()
    
    if keystrokes:
        correct = sum(ks.correct for ks in keystrokes)
        db_session.accuracy = correct / len(keystrokes) if keystrokes else 0
        db_session.error_count = len(keystrokes) - correct
        
        latencies = [ks.inter_key_latency for ks in keystrokes if ks.inter_key_latency > 0]
        db_session.avg_latency_ms = sum(latencies) / len(latencies) if latencies else 0
        
        duration = (keystrokes[-1].timestamp - keystrokes[0].timestamp).total_seconds()
        db_session.avg_wpm = (len(keystrokes) / 5) / (duration / 60) if duration > 0 else 0
    
    db.commit()
    
    return {
        "status": "completed",
        "session_id": session_id,
        "accuracy": round(db_session.accuracy * 100, 2),
        "avg_wpm": round(db_session.avg_wpm, 2)
    }
```

### Users API

**backend/app/api/users.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.database import get_db
from ..models.user import User

router = APIRouter()

@router.post("/create")
async def create_user(
    email: str,
    username: str,
    db: Session = Depends(get_db)
):
    """Create a new user"""
    # Check if user exists
    existing = db.query(User).filter(
        (User.email == email) | (User.username == username)
    ).first()
    
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")
    
    user = User(email=email, username=username)
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "created_at": user.created_at
    }

@router.get("/{user_id}")
async def get_user(
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get user profile"""
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "total_sessions": user.total_sessions,
        "all_time_accuracy": user.all_time_accuracy,
        "all_time_avg_wpm": user.all_time_avg_wpm
    }

@router.get("/{user_id}/stats")
async def get_user_stats(
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed user statistics"""
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    sessions = db.query(Session).filter_by(user_id=user_id).all()
    total_accuracy = sum(s.accuracy for s in sessions) / len(sessions) if sessions else 0
    total_wpm = sum(s.avg_wpm for s in sessions) / len(sessions) if sessions else 0
    
    return {
        "user_id": user_id,
        "username": user.username,
        "total_sessions": len(sessions),
        "average_accuracy": round(total_accuracy * 100, 2),
        "average_wpm": round(total_wpm, 2),
        "recent_sessions": [
            {
                "id": s.id,
                "accuracy": round(s.accuracy * 100, 2),
                "wpm": round(s.avg_wpm, 2),
                "started_at": s.started_at
            }
            for s in sessions[-5:]
        ]
    }
```

---

## 🧠 ML Core - Bayesian Skill Model

**backend/app/ml/skill_model.py** (implementation provided in implementation_guide.md)

Key methods:
- `update_key(key, correct)` - Update Bayesian posterior
- `predict_error_probability(key)` - Get P(error) for a key
- `get_weakest_keys(top_k)` - Get most difficult keys
- `get_improvement_rate(key)` - Estimate learning curve

---

## 🚀 Running the Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from app.models.database import init_db; init_db()"

# Run server
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for Swagger UI with all endpoints!

---

## ✅ Testing the API

```bash
# Create user
curl -X POST "http://localhost:8000/api/users/create?email=user1@example.com&username=user1"

# Submit keystroke batch
curl -X POST "http://localhost:8000/api/keystrokes/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess-123",
    "user_id": "user-123",
    "keystrokes": [
      {
        "timestamp": 1702637000000,
        "expected_char": "a",
        "typed_char": "a",
        "inter_key_latency": 45,
        "position_in_word": 0,
        "word_length": 5,
        "correct": true
      }
    ]
  }'

# Get session stats
curl "http://localhost:8000/api/keystrokes/session/sess-123/stats"

# Get user weakest keys
curl "http://localhost:8000/api/keystrokes/user/user-123/weakest-keys?top_k=10"
```

---

## 🔄 Next Steps (Week 2)

1. **Exercise Generator**: Create function to generate exercises targeting weak keys
2. **Session Management**: Implement exercise selection and difficulty adjustment
3. **Frontend Integration**: Connect React UI to these endpoints
4. **Data Validation**: Add more robust input validation
5. **Logging & Monitoring**: Add structured logging
6. **Testing**: Write unit tests for skill model

