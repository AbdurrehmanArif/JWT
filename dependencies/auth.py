from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from typing import Dict, Any
from utils.security import decode_token
from models.token import TokenPayload
from models.user import UserInDB
from utils.file_handlers import load_users

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    """Get the current authenticated user from token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = decode_token(token)
        email: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        
        if email is None or user_id is None:
            raise credentials_exception
        
        token_data = TokenPayload(sub=email, user_id=user_id)
    except (JWTError, ValueError):
        raise credentials_exception
    
    users = load_users()
    
    if token_data.user_id not in users:
        raise credentials_exception
    
    user_data = users[token_data.user_id]
    
    # Verify email matches
    if user_data["email"] != token_data.sub:
        raise credentials_exception
    
    return {"user_id": token_data.user_id, **user_data}

async def get_current_active_user(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get current active user (can add more checks here like email verification)"""
    return current_user