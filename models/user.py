from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    text: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserInDB(UserBase):
    user_id: int
    hashed_password: str
    text: str
    analyses: List[Dict[str, Any]] = []

class UserResponse(UserBase):
    user_id: int
    text: str
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None