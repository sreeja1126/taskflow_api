from fastapi import APIRouter, Depends, status, HTTPException
from typing import List
from app.models.task import TaskCreate, Task  # Assuming you have these models
from app.api.dependencies import get_current_user
from app.core.database import db_config
from app.api.routes.websockets import manager
from bson import ObjectId

router = APIRouter()

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, current_user: dict = Depends(get_current_user)):
    # Convert Pydantic model to a dictionary
    task_dict = task.model_dump()
    
    # Attach the logged-in user's ID
    task_dict["user_id"] = str(current_user["_id"])
    
    # Insert into MongoDB
    new_task = await db_config.db["tasks"].insert_one(task_dict)
    
    # Fetch the created task to return it
    created_task = await db_config.db["tasks"].find_one({"_id": new_task.inserted_id})
    created_task["_id"] = str(created_task["_id"])
    
    # Broadcast this new task to all connected WebSocket screens!
    await manager.broadcast({
        "event": "task_created",
        "data": created_task
    })
    
    return created_task

@router.get("/")
async def get_tasks(current_user: dict = Depends(get_current_user)):
    # Get all tasks for this specific user
    cursor = db_config.db["tasks"].find({"user_id": str(current_user["_id"])})
    tasks = await cursor.to_list(length=100)
    
    # Convert ObjectIds to strings
    for task in tasks:
        task["_id"] = str(task["_id"])
        
    return tasks