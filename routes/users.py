from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Dict, Any
import string

from models.user import UserResponse
from models.token import Token
from models.user import UserCreate
from utils.file_handlers import load_users, save_users, save_analysis, get_next_user_id
from dependencies.auth import get_current_active_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """Create a new user (public endpoint)"""
    users = load_users()
    
    # Check if email already exists
    for existing_user in users.values():
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    # Validate text
    text = user.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    if len(text) > 200:
        raise HTTPException(status_code=400, detail="Text cannot exceed 200 characters")
    
    # Get next user ID
    user_id = get_next_user_id(users)
    
    # Create user (for now, store plain password - in production, hash it)
    # Note: In a real app, you'd hash the password here too
    user_data = {
        "name": user.name,
        "email": user.email,
        "hashed_password": "temp_placeholder",  # This should be hashed in production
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

@router.get("")
async def get_all_users(
    limit: int = Query(10, gt=0, description="Number of users to return"),
    offset: int = Query(0, ge=0, description="Number of users to skip"),
    sort: str = Query("asc", regex="^(asc|desc)$", description="Sort order"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """Get all users (protected endpoint)"""
    users = load_users()
    
    users_list = [
        {"user_id": user_id, "name": user_data["name"], "email": user_data["email"], "text": user_data["text"]}
        for user_id, user_data in users.items()
    ]
    
    reverse_order = True if sort == "desc" else False
    users_list = sorted(users_list, key=lambda x: x["user_id"], reverse=reverse_order)
    
    paginated_users = users_list[offset: offset + limit]
    return paginated_users

@router.get("/{userid}")
async def get_single_user(
    userid: int,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """Get a single user by ID (protected endpoint)"""
    users = load_users()
    
    if userid not in users:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users[userid]
    return {
        "user_id": userid,
        "name": user_data["name"],
        "email": user_data["email"],
        "text": user_data["text"]
    }

@router.post("/{userid}/analyses", status_code=201)
async def add_new_analysis(
    userid: int,
    text_data: Dict[str, str],
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """Add a new analysis for a user (protected endpoint)"""
    users = load_users()
    
    if userid not in users:
        raise HTTPException(status_code=404, detail="User not found")
    
    text = text_data.get("text", "").strip()
    
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    if len(text) > 200:
        raise HTTPException(status_code=400, detail="Text cannot exceed 200 characters")
    
    word_count = len(text.split())
    uppercase_count = sum(1 for char in text if char.isupper())
    special_char_count = sum(1 for char in text if char in string.punctuation)
    
    analysis_id = len(users[userid]["analyses"]) + 1
    
    analysis = {
        "analysis_id": analysis_id,
        "text": text,
        "word_count": word_count,
        "uppercase_count": uppercase_count,
        "special_char_count": special_char_count
    }
    
    users[userid]["analyses"].append(analysis)
    save_users(users)
    save_analysis({"user_id": userid, **analysis})
    
    return analysis

@router.delete("/{userid}")
async def delete_user(
    userid: int,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """Delete a user (protected endpoint)"""
    users = load_users()
    
    if userid not in users:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if user is deleting themselves
    if current_user["user_id"] != userid:
        raise HTTPException(
            status_code=403, 
            detail="You can only delete your own account"
        )
    
    del users[userid]
    save_users(users)
    
    return {"message": f"User {userid} deleted successfully"}

@router.get("/analyze/{userid}")
async def analyze_user_text(
    userid: int,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """Analyze a user's text and create analysis (protected endpoint)"""
    users = load_users()
    
    if userid not in users:
        raise HTTPException(status_code=404, detail="User not found")
    
    text = users[userid]["text"].strip()
    if not text:
        raise HTTPException(status_code=400, detail="User text is empty")
    if len(text) > 200:
        raise HTTPException(status_code=400, detail="Text cannot exceed 200 characters")
    
    word_count = len(text.split())
    uppercase_count = sum(1 for char in text if char.isupper())
    special_char_count = sum(1 for char in text if char in string.punctuation)
    
    analysis_id = len(users[userid]["analyses"]) + 1
    analysis = {
        "analysis_id": analysis_id,
        "text": text,
        "word_count": word_count,
        "uppercase_count": uppercase_count,
        "special_char_count": special_char_count
    }
    
    users[userid]["analyses"].append(analysis)
    save_users(users)
    save_analysis({"user_id": userid, **analysis})
    
    return analysis

@router.get("/{userid}/analyses")
async def get_user_analyses(
    userid: int,
    limit: int = Query(10, gt=0, description="Number of analyses to return"),
    offset: int = Query(0, ge=0, description="Number of analyses to skip"),
    sort: str = Query("asc", regex="^(asc|desc)$", description="Sort order"),
    min_words: int = Query(0, ge=0, description="Minimum word count filter"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """Get analyses for a user (protected endpoint)"""
    users = load_users()
    
    if userid not in users:
        raise HTTPException(status_code=404, detail="User not found")
    
    analyses = users[userid]["analyses"]
    
    filtered_analyses = [
        analysis for analysis in analyses
        if analysis["word_count"] >= min_words
    ]
    
    if not filtered_analyses:
        raise HTTPException(status_code=404, detail="No analyses found for this user")
    
    reverse_order = True if sort == "desc" else False
    sorted_analyses = sorted(
        filtered_analyses,
        key=lambda x: x["analysis_id"],
        reverse=reverse_order
    )
    
    paginated_analyses = sorted_analyses[offset: offset + limit]
    
    return paginated_analyses