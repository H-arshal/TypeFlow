"""
Direct test for exercises API to see the actual error
"""
import sys
sys.path.insert(0, 'app')

from models.database import SessionLocal
from models.user import Exercise

def test_exercise_creation():
    db = SessionLocal()
    try:
        # Test creating an exercise
        exercise = Exercise(
            text="Test exercise",
            difficulty_level="medium",
            word_count=2,
            char_count=13
        )
        db.add(exercise)
        db.commit()
        db.refresh(exercise)
        
        print(f"✅ Exercise created successfully: {exercise.id}")
        print(f"   Text: {exercise.text}")
        print(f"   Target keys: {exercise.target_keys}")
        
        # Test querying
        exercises = db.query(Exercise).all()
        print(f"\n✅ Found {len(exercises)} exercises in database")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = test_exercise_creation()
    sys.exit(0 if success else 1)
