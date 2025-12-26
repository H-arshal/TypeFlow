from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from datetime import datetime
import logging

from ..models.database import get_db
from ..models.user import User, Session as DBSession, Keystroke
from ..schemas.keystroke import (
    KeystrokeBatchCreate,
    SessionStats,
    WeakestKeysResponse,
    SkillProfileResponse,
    KeySkillDetail
)
from ..ml import PerKeySkillModel, BigramDifficultyModel

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/batch", status_code=status.HTTP_201_CREATED)
async def ingest_keystroke_batch(
    batch: KeystrokeBatchCreate,
    db: Session = Depends(get_db)
):
    """
    Ingest a batch of keystroke events from frontend
    
    This endpoint receives keystroke data in batches and stores them in the database.
    It also updates the session statistics.
    """
    try:
        session_id = batch.session_id
        user_id = batch.user_id
        keystrokes = batch.keystrokes
        
        if not keystrokes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empty keystroke batch"
            )
        
        # Get or create session
        db_session = db.query(DBSession).filter_by(id=session_id).first()
        if not db_session:
            db_session = DBSession(
                id=session_id,
                user_id=user_id,
                started_at=datetime.utcnow(),
                total_keystrokes=0
            )
            db.add(db_session)
            logger.info(f"Created new session: {session_id}")
        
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
                correct=ks.correct
            )
            db.add(keystroke)
        
        # Update session keystroke count
        if db_session.total_keystrokes is None:
            db_session.total_keystrokes = 0
        db_session.total_keystrokes += len(keystrokes)
        
        # === ML Model Integration ===
        # Load or create user's skill models
        user = db.query(User).filter_by(id=user_id).first()
        if not user:
            # Create user if doesn't exist (shouldn't happen normally)
            logger.warning(f"User {user_id} not found during batch ingest, skipping ML update")
        else:
            # Load existing skill profile or create new
            skill_profile = user.skill_profile or {}
            
            # Initialize models from stored state
            skill_model = PerKeySkillModel.from_dict(
                skill_profile.get("per_key_skill", {})
            )
            bigram_model = BigramDifficultyModel.from_dict(
                skill_profile.get("bigram_difficulty", {})
            )
            
            # Update models with new keystrokes
            prev_char = None
            for ks in keystrokes:
                # Update per-key skill
                skill_model.update(
                    key=ks.expected_char,
                    correct=ks.correct,
                    latency_ms=ks.inter_key_latency
                )
                
                # Update bigram difficulty (if we have previous char)
                if prev_char is not None:
                    bigram_model.update(
                        prev_char=prev_char,
                        curr_char=ks.expected_char,
                        correct=ks.correct,
                        latency_ms=ks.inter_key_latency
                    )
                
                prev_char = ks.expected_char
            
            # Save updated models back to user profile
            user.skill_profile = {
                "per_key_skill": skill_model.to_dict(),
                "bigram_difficulty": bigram_model.to_dict(),
                "last_updated": datetime.utcnow().isoformat()
            }
            
            logger.info(
                f"Updated skill models for user {user_id}: "
                f"overall_skill={skill_model.get_overall_skill():.2f}"
            )
        
        db.commit()
        logger.info(f"Ingested {len(keystrokes)} keystrokes for session {session_id}")
        
        return {
            "status": "success",
            "count": len(keystrokes),
            "session_id": session_id,
            "message": f"Ingested {len(keystrokes)} keystrokes"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error ingesting keystrokes: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest keystrokes: {str(e)}"
        )


@router.get("/session/{session_id}/stats", response_model=SessionStats)
async def get_session_stats(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get aggregated statistics for a typing session
    
    Returns accuracy, WPM, average latency, and other metrics.
    """
    keystrokes = db.query(Keystroke)\
        .filter_by(session_id=session_id)\
        .order_by(Keystroke.timestamp)\
        .all()
    
    if not keystrokes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found or no keystrokes recorded"
        )
    
    total = len(keystrokes)
    correct = sum(1 for ks in keystrokes if ks.correct)
    accuracy = (correct / total * 100) if total > 0 else 0
    
    # Calculate average latency
    latencies = [ks.inter_key_latency for ks in keystrokes if ks.inter_key_latency > 0]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    
    # Calculate WPM (assuming average 5 characters per word)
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


@router.post("/session/{session_id}/end")
async def end_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    End a typing session and compute final statistics
    
    Updates the session record with final stats and marks it as ended.
    """
    db_session = db.query(DBSession).filter_by(id=session_id).first()
    
    if not db_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Mark session as ended
    db_session.ended_at = datetime.utcnow()
    
    # Get all keystrokes for this session
    keystrokes = db.query(Keystroke).filter_by(session_id=session_id).all()
    
    if keystrokes:
        correct = sum(1 for ks in keystrokes if ks.correct)
        db_session.accuracy = correct / len(keystrokes) if keystrokes else 0
        db_session.error_count = len(keystrokes) - correct
        
        latencies = [ks.inter_key_latency for ks in keystrokes if ks.inter_key_latency > 0]
        db_session.avg_latency_ms = sum(latencies) / len(latencies) if latencies else 0
        
        if len(keystrokes) >= 2:
            duration = (keystrokes[-1].timestamp - keystrokes[0].timestamp).total_seconds()
            db_session.avg_wpm = (len(keystrokes) / 5) / (duration / 60) if duration > 0 else 0
    
    db.commit()
    logger.info(f"Session {session_id} ended. Accuracy: {db_session.accuracy:.2%}")
    
    return {
        "status": "completed",
        "session_id": session_id,
        "accuracy": round(db_session.accuracy * 100, 2),
        "avg_wpm": round(db_session.avg_wpm, 2),
        "total_keystrokes": db_session.total_keystrokes
    }


@router.get("/user/{user_id}/weakest-keys", response_model=WeakestKeysResponse)
async def get_weakest_keys(
    user_id: str,
    top_k: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get the most problematic keys for a user using ML skill model
    
    Uses Bayesian skill estimation to identify keys with lowest proficiency.
    """
    # Get user and their skill profile
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Load skill model from user profile
    skill_profile = user.skill_profile or {}
    skill_model = PerKeySkillModel.from_dict(
        skill_profile.get("per_key_skill", {})
    )
    
    # Get weakest keys from ML model
    weakest_keys_with_scores = skill_model.get_weakest_keys(n=top_k)
    
    if not weakest_keys_with_scores:
        # No data yet, fallback to empty
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User has no typing data yet"
        )
    
    # Extract just the keys (discard scores for response)
    weakest = [key for key, _ in weakest_keys_with_scores]
    
    # Count total observations
    total_observations = sum(
        skill.n for skill in skill_model.key_skills.values()
    )
    
    return WeakestKeysResponse(
        user_id=user_id,
        weakest_keys=weakest,
        total_observations=total_observations
    )


@router.get("/user/{user_id}/skill-profile", response_model=SkillProfileResponse)
async def get_skill_profile(
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed skill profile for a user
    
    Returns comprehensive ML-based analysis of typing proficiency including:
    - Overall skill score
    - Per-key skill breakdown with accuracy and latency
    - Weakest and strongest keys
    - Most difficult character transitions (bigrams)
    """
    # Get user and their skill profile
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Load models from user profile
    skill_profile = user.skill_profile or {}
    skill_model = PerKeySkillModel.from_dict(
        skill_profile.get("per_key_skill", {})
    )
    bigram_model = BigramDifficultyModel.from_dict(
        skill_profile.get("bigram_difficulty", {})
    )
    
    # Check if user has any data
    if not skill_model.key_skills:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User has no typing data yet"
        )
    
    # Build per-key skills dictionary
    per_key_skills = {}
    for key, skill in skill_model.key_skills.items():
        per_key_skills[key] = KeySkillDetail(
            skill=skill.combined_skill(),
            accuracy=skill.accuracy_score(),
            observations=skill.n,
            avg_latency_ms=skill.mu
        )
    
    # Get top/bottom keys
    weakest_keys_list = skill_model.get_weakest_keys(n=10)
    strongest_keys_list = skill_model.get_strongest_keys(n=10)
    
    weakest_keys = [key for key, _ in weakest_keys_list]
    strongest_keys = [key for key, _ in strongest_keys_list]
    
    # Get hardest bigrams
    hardest_bigrams_list = bigram_model.get_hardest_bigrams(n=10)
    hardest_bigrams = [bigram for bigram, _ in hardest_bigrams_list]
    
    # Calculate total observations
    total_observations = sum(skill.n for skill in skill_model.key_skills.values())
    
    return SkillProfileResponse(
        user_id=user_id,
        overall_skill=skill_model.get_overall_skill(),
        total_observations=total_observations,
        per_key_skills=per_key_skills,
        weakest_keys=weakest_keys,
        strongest_keys=strongest_keys,
        hardest_bigrams=hardest_bigrams
    )

