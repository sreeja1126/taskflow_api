from pydantic import BaseModel, EmailStr, Field
from typing import Optional

# What we require when a user registers a new account
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters long")

# What we use when fetching a user safely out of MongoDB internally
class UserInDB(BaseModel):
    id: str = Field(..., alias="_id")
    email: EmailStr
    hashed_password: str

    class Config:
        populate_by_name = True