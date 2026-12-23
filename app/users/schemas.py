from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    id: int
    username: str
    created_at: datetime

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserMe(UserOut):
    email: EmailStr

class UserShort(BaseModel):
    id: int
    username: str