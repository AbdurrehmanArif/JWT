from fastapi import APIRouter, HTTPException, status, Depends
from datetime import timedelta
from typing import Dict

from models.user import UserLogin, TokenResponse, UserCreate, UserResponse
from models.token import Token
from utils.security import verify_password, create_access_token, get_password_hash
from utils.file_handlers import load_users, save_users, get_next_user_id
from config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    """Register a new user"""
    users = load_users()
    
    # Check if email already exists
    for existing_user in users.values():
        if existing_user["email"] == user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Validate text
    text = user.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    if len(text) > 200:
        raise HTTPException(status_code=400, detail="Text cannot exceed 200 characters")
    
    # Get next user ID
    user_id = get_next_user_id(users)
    
    # Hash password and create user
    hashed_password = get_password_hash(user.password)
    
    user_data = {
        "name": user.name,
        "email": user.email,
        "hashed_password": hashed_password,
        "text": text,
        "analyses": []
    }
    
    users[user_id] = user_data
    save_users(users)
    
    return {
        "user_id": user_id,
        "name": user.name,
        "email": user.email,
        "text": text
    }

@router.post("/login", response_model=TokenResponse)
async def login(user_credentials: UserLogin):
    """Login and get access token"""
    users = load_users()
    
    # Find user by email
    user_id = None
    user_data = None
    
    for uid, data in users.items():
        if data["email"] == user_credentials.email:
            user_id = uid
            user_data = data
            break
    
    if not user_id or not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify password
    if not verify_password(user_credentials.password, user_data["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_data["email"], "user_id": user_id},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }