from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import random
import logging

from ..models.database import get_db
from ..models.user import User, Exercise
from ..schemas.keystroke import ExerciseResponse
from ..utils.paragraph_loader import load_paragraphs, get_difficulty_stats
from ..ml.skill_model import PerKeySkillModel

router = APIRouter()
logger = logging.getLogger(__name__)


# Fallback sample exercises (used if paragraphs.txt not available)
SAMPLE_EXERCISES = [
    "The quick brown fox jumps over the lazy dog",
    "Practice makes perfect in typing skills",
    "Fast and accurate typing improves productivity",
    "Machine learning adapts to your typing patterns",
    "Consistent practice leads to better results",
    "Focus on accuracy before speed",
    "Type with all ten fingers for efficiency",
    "Regular breaks prevent typing fatigue",
    "Good posture enhances typing comfort",
    "Track your progress to stay motivated"
]


@router.get("/random", response_model=ExerciseResponse)
async def get_random_exercise(
    difficulty: str = "medium",
    db: Session = Depends(get_db)
):
    """
    Get a random exercise
    
    Returns a random exercise filtered by difficulty level.
    Difficulty options: 'easy', 'medium', 'hard'
    """
    # Try to get from database first
    exercises = db.query(Exercise)\
        .filter_by(difficulty_level=difficulty)\
        .all()
    
    if exercises:
        exercise = random.choice(exercises)
        exercise.used_count += 1
        db.commit()
    else:
        # Fallback: use sample exercises if database is empty for this difficulty
        logger.warning(f"No exercises found for difficulty '{difficulty}', using fallback")
        text = random.choice(SAMPLE_EXERCISES)
        exercise = Exercise(
            text=text,
            difficulty_level="medium",  # Fallback is always medium
            word_count=len(text.split()),
            char_count=len(text)
        )
        db.add(exercise)
        db.commit()
        db.refresh(exercise)
    
    return ExerciseResponse(
        id=exercise.id,
        text=exercise.text,
        difficulty_level=exercise.difficulty_level,
        word_count=exercise.word_count,
        char_count=exercise.char_count
    )


@router.post("/seed", status_code=status.HTTP_201_CREATED)
async def seed_exercises(
    force: bool = False,
    db: Session = Depends(get_db)
):
    """
    Seed the database with exercises from paragraphs.txt
    
    This loads all paragraphs from the dataset file and classifies them
    by difficulty based on character length:
    - Easy: ≤100 characters
    - Medium: 101-300 characters  
    - Hard: >300 characters
    
    Args:
        force: If True, clears existing exercises and reseeds
    """
    # Check if exercises already exist
    existing = db.query(Exercise).count()
    
    if existing > 0 and not force:
        return {
            "status": "skipped",
            "message": f"Database already has {existing} exercises. Use ?force=true to reseed."
        }
    
    # If force, delete existing exercises
    if force and existing > 0:
        db.query(Exercise).delete()
        db.commit()
        logger.info(f"Deleted {existing} existing exercises for reseed")
    
    # Load paragraphs from file
    paragraphs = load_paragraphs()
    
    if not paragraphs:
        # Fallback to sample exercises
        logger.warning("No paragraphs loaded from file, using fallback samples")
        paragraphs = [
            (text, "medium", len(text.split()), len(text))
            for text in SAMPLE_EXERCISES
        ]
    
    # Batch insert for performance
    batch_size = 1000
    created = 0
    
    for i in range(0, len(paragraphs), batch_size):
        batch = paragraphs[i:i + batch_size]
        
        exercises = [
            Exercise(
                text=text,
                difficulty_level=difficulty,
                word_count=word_count,
                char_count=char_count
            )
            for text, difficulty, word_count, char_count in batch
        ]
        
        db.bulk_save_objects(exercises)
        db.commit()
        created += len(exercises)
        
        if created % 5000 == 0:
            logger.info(f"Seeded {created} exercises...")
    
    # Get final stats
    stats = get_difficulty_stats(paragraphs)
    
    logger.info(f"Seeded {created} exercises from paragraphs.txt")
    
    return {
        "status": "success",
        "count": created,
        "difficulty_breakdown": {
            "easy": stats["easy"],
            "medium": stats["medium"],
            "hard": stats["hard"]
        },
        "message": f"Created {created} exercises from paragraphs.txt"
    }


@router.get("/list", response_model=List[ExerciseResponse])
async def list_exercises(
    difficulty: str = None,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    List available exercises
    
    Optionally filter by difficulty level.
    """
    query = db.query(Exercise)
    
    if difficulty:
        query = query.filter_by(difficulty_level=difficulty)
    
    exercises = query.limit(limit).all()
    
    return [
        ExerciseResponse(
            id=ex.id,
            text=ex.text,
            difficulty_level=ex.difficulty_level,
            word_count=ex.word_count,
            char_count=ex.char_count
        )
        for ex in exercises
    ]


@router.get("/stats")
async def get_exercise_stats(db: Session = Depends(get_db)):
    """
    Get statistics about available exercises
    
    Returns counts per difficulty level and total.
    """
    total = db.query(Exercise).count()
    
    if total == 0:
        return {
            "status": "empty",
            "message": "No exercises in database. Run POST /api/exercises/seed to load them.",
            "total": 0
        }
    
    # Count by difficulty
    easy = db.query(Exercise).filter_by(difficulty_level="easy").count()
    medium = db.query(Exercise).filter_by(difficulty_level="medium").count()
    hard = db.query(Exercise).filter_by(difficulty_level="hard").count()
    
    # Get average lengths
    avg_chars = db.query(func.avg(Exercise.char_count)).scalar() or 0
    avg_words = db.query(func.avg(Exercise.word_count)).scalar() or 0
    
    return {
        "status": "loaded",
        "total": total,
        "by_difficulty": {
            "easy": easy,
            "medium": medium,
            "hard": hard
        },
        "averages": {
            "characters": round(avg_chars, 1),
            "words": round(avg_words, 1)
        }
    }


@router.delete("/clear")
async def clear_exercises(db: Session = Depends(get_db)):
    """
    Clear all exercises from the database
    
    Use this to reset and reseed with fresh data.
    """
    count = db.query(Exercise).count()
    
    if count == 0:
        return {
            "status": "empty",
            "message": "No exercises to clear"
        }
    
    db.query(Exercise).delete()
    db.commit()
    
    logger.info(f"Cleared {count} exercises from database")
    
    return {
        "status": "success",
        "count": count,
        "message": f"Deleted {count} exercises"
    }


@router.get("/adaptive", response_model=ExerciseResponse)
async def get_adaptive_exercise(
    user_id: str,
    difficulty: str = "medium",
    db: Session = Depends(get_db)
):
    """
    Get an adaptive exercise targeting user weaknesses.
    
    1. Identifies top 5 weakest keys from User's Bayesian skill profile.
    2. Searches for exercises containing these keys.
    3. Scores exercises based on weak key density.
    4. Returns the best one.
    """
    # 1. Get user and skill profile
    user = db.query(User).filter_by(id=user_id).first()
    if not user or not user.skill_profile:
        # Fallback to random if no profile exists
        logger.info(f"No skill profile for user {user_id}, falling back to random")
        return await get_random_exercise(difficulty, db)
    
    skill_model = PerKeySkillModel.from_dict(user.skill_profile.get("per_key_skill", {}))
    weak_keys_with_scores = skill_model.get_weakest_keys(n=3) # Get top 3 to ensure we find content
    
    if not weak_keys_with_scores:
        return await get_random_exercise(difficulty, db)
    
    weak_keys = [k for k, _ in weak_keys_with_scores]
    
    # 2. Query for exercises containing any of the weak keys
    # To keep it performant, we limit the search
    candidates = db.query(Exercise).filter(
        Exercise.difficulty_level == difficulty,
        Exercise.text.op('~')(f"[{''.join(weak_keys).replace(' ', '')}]") # Regex for any of the keys
    ).order_by(func.random()).limit(50).all()
    
    if not candidates:
        logger.info("No targeted candidates found, falling back to random")
        return await get_random_exercise(difficulty, db)
    
    # 3. Score candidates by density of ALL weak keys
    best_exercise = None
    best_score = -1.0
    
    top_5_weak_keys = [k for k, _ in skill_model.get_weakest_keys(n=5)]
    
    for ex in candidates:
        # Simple density score: (count of weak keys) / (total chars)
        content = ex.text.lower()
        match_count = sum(content.count(k.lower()) for k in top_5_weak_keys)
        score = match_count / len(content)
        
        if score > best_score:
            best_score = score
            best_exercise = ex
            
    if best_exercise:
        best_exercise.used_count += 1
        db.commit()
        return ExerciseResponse(
            id=best_exercise.id,
            text=best_exercise.text,
            difficulty_level=best_exercise.difficulty_level,
            word_count=best_exercise.word_count,
            char_count=best_exercise.char_count
        )
    
    return await get_random_exercise(difficulty, db)
