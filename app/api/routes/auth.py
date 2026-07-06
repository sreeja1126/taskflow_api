from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user import UserCreate
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.database import db_config

router = APIRouter()

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register_user(user: UserCreate):
    # 1. Check if user already exists in the database
    existing_user = await db_config.db["users"].find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    # 2. Hash the password for security
    hashed_pwd = get_password_hash(user.password)
    
    # 3. Create the user dictionary to insert into MongoDB
    user_dict = {"email": user.email, "hashed_password": hashed_pwd}
    
    # 4. Insert the new user into the database
    new_user = await db_config.db["users"].insert_one(user_dict)
    
    return {"message": "User created successfully", "user_id": str(new_user.inserted_id)}

@router.post("/login")
async def login_user(form_data: OAuth2PasswordRequestForm = Depends()):
    # 1. Find user by email (OAuth2 uses 'username' for the first field)
    user = await db_config.db["users"].find_one({"email": form_data.username})
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
        
    # 2. Verify the typed password against the hashed password in the DB
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
        
    # 3. Generate the JWT Token for the user
    # We store the user's MongoDB ObjectId as a string in the "sub" (subject) field
    access_token = create_access_token(data={"sub": str(user["_id"])})
    
    return {"access_token": access_token, "token_type": "bearer"}