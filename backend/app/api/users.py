from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from ..models.database import get_db
from ..models.user import User, Session as DBSession
from ..schemas.keystroke import UserCreate, UserResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/create", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new user account
    
    Email and username must be unique.
    """
    # Check if user already exists
    existing = db.query(User).filter(
        (User.email == user.email) | (User.username == user.username)
    ).first()
    
    if existing:
        if existing.email == user.email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken"
            )
    
    # Create new user
    new_user = User(
        email=user.email,
        username=user.username
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    logger.info(f"Created new user: {new_user.username} ({new_user.id})")
    
    return UserResponse(
        id=new_user.id,
        email=new_user.email,
        username=new_user.username,
        created_at=new_user.created_at,
        total_sessions=new_user.total_sessions,
        all_time_accuracy=new_user.all_time_accuracy,
        all_time_avg_wpm=new_user.all_time_avg_wpm
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Get user profile by ID
    """
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        created_at=user.created_at,
        total_sessions=user.total_sessions,
        all_time_accuracy=user.all_time_accuracy,
        all_time_avg_wpm=user.all_time_avg_wpm
    )


@router.get("/{user_id}/stats")
async def get_user_stats(
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed user statistics including session history
    """
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get all user sessions
    sessions = db.query(DBSession).filter_by(user_id=user_id).all()
    
    # Calculate aggregate stats
    if sessions:
        total_accuracy = sum(s.accuracy for s in sessions if s.accuracy)
        total_wpm = sum(s.avg_wpm for s in sessions if s.avg_wpm)
        completed_sessions = len([s for s in sessions if s.ended_at])
        
        avg_accuracy = total_accuracy / completed_sessions if completed_sessions > 0 else 0
        avg_wpm = total_wpm / completed_sessions if completed_sessions > 0 else 0
    else:
        avg_accuracy = 0
        avg_wpm = 0
    
    # Recent sessions
    recent_sessions = sorted(sessions, key=lambda s: s.started_at, reverse=True)[:5]
    
    return {
        "user_id": user_id,
        "username": user.username,
        "total_sessions": len(sessions),
        "completed_sessions": len([s for s in sessions if s.ended_at]),
        "average_accuracy": round(avg_accuracy * 100, 2),
        "average_wpm": round(avg_wpm, 2),
        "recent_sessions": [
            {
                "id": s.id,
                "accuracy": round(s.accuracy * 100, 2) if s.accuracy else 0,
                "wpm": round(s.avg_wpm, 2) if s.avg_wpm else 0,
                "keystrokes": s.total_keystrokes,
                "started_at": s.started_at.isoformat(),
                "ended_at": s.ended_at.isoformat() if s.ended_at else None
            }
            for s in recent_sessions
        ]
    }
