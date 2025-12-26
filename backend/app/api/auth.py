"""
Authentication API Endpoints

Handles user registration, login, and authentication.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.database import get_db
from ..models.user import User
from ..schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from ..core.jwt_handler import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user account
    
    - **email**: Must be valid email format
    - **username**: 3-50 characters, letters/numbers/hyphens/underscores only
    - **password**: Minimum 8 characters
    
    Returns JWT token + user info
    """
    import traceback
    try:
        # Check if email already exists
        existing_user = db.query(User).filter(User.email == request.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Check if username already exists
        existing_username = db.query(User).filter(User.username == request.username).first()
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Hash the password
        hashed_password = hash_password(request.password)
        
        # Create new user
        new_user = User(
            email=request.email,
            username=request.username,
            password_hash=hashed_password,
            is_active=True,
            created_at=datetime.utcnow()
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # Create JWT token
        access_token = create_access_token(data={"user_id": new_user.id})
        
        # Prepare user response
        user_data = {
            "id": new_user.id,
            "email": new_user.email,
            "username": new_user.username,
            "total_sessions": new_user.total_sessions,
            "all_time_accuracy": new_user.all_time_accuracy,
            "all_time_avg_wpm": new_user.all_time_avg_wpm,
            "created_at": new_user.created_at.isoformat()
        }
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=user_data
        )
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        tb = traceback.format_exc()
        print(f"Registration Error: {tb}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}\n{tb}"
        )


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login with email and password
    
    Returns JWT token + user info if credentials are valid
    """
    # Find user by email
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact support."
        )
    
    # Create JWT token
    access_token = create_access_token(data={"user_id": user.id})
    
    # Prepare user response
    user_data = {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "total_sessions": user.total_sessions,
        "all_time_accuracy": user.all_time_accuracy,
        "all_time_avg_wpm": user.all_time_avg_wpm,
        "created_at": user.created_at.isoformat()
    }
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=user_data
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user's information
    
    Requires valid JWT token in Authorization header
    """
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        total_sessions=current_user.total_sessions,
        all_time_accuracy=current_user.all_time_accuracy,
        all_time_avg_wpm=current_user.all_time_avg_wpm,
        created_at=current_user.created_at.isoformat()
    )
