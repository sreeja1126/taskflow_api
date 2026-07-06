from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from datetime import datetime

from app.core.database import db_config
from app.models.task import TaskCreate, TaskUpdate
from app.api.dependencies import get_current_user

router = APIRouter()

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, current_user: dict = Depends(get_current_user)):
    """Creates a new task tied strictly to the logged-in user."""
    
    task_dict = task.model_dump()
    # Inject the exact user ID and timestamps before saving
    task_dict["user_id"] = current_user["_id"]
    task_dict["created_at"] = datetime.utcnow()
    task_dict["updated_at"] = datetime.utcnow()
    
    new_task = await db_config.db["tasks"].insert_one(task_dict)
    return {"message": "Task created", "task_id": str(new_task.inserted_id)}

@router.get("/", response_model=List[dict])
async def get_all_tasks(current_user: dict = Depends(get_current_user)):
    """Retrieves all tasks belonging ONLY to the logged-in user."""
    
    # Data Isolation: We only search for tasks matching the current_user's ID
    cursor = db_config.db["tasks"].find({"user_id": current_user["_id"]})
    tasks = await cursor.to_list(length=100)
    
    # Convert MongoDB ObjectIds to strings so FastAPI can return them as JSON
    for task in tasks:
        task["_id"] = str(task["_id"])
        task["user_id"] = str(task["user_id"])
        
    return tasks

@router.get("/{task_id}", response_model=dict)
async def get_task(task_id: str, current_user: dict = Depends(get_current_user)):
    """Retrieves a specific task, ensuring the user owns it."""
    
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Invalid Task ID")
        
    # Data Isolation: Match BOTH the task ID and the user ID
    task = await db_config.db["tasks"].find_one({
        "_id": ObjectId(task_id),
        "user_id": current_user["_id"]
    })
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    task["_id"] = str(task["_id"])
    task["user_id"] = str(task["user_id"])
    return task

@router.put("/{task_id}", response_model=dict)
async def update_task(task_id: str, task_update: TaskUpdate, current_user: dict = Depends(get_current_user)):
    """Updates a task, checking ownership before modifying."""
    
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Invalid Task ID")
        
    # Drop empty fields so we only update what the user actually sent
    update_data = {k: v for k, v in task_update.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No valid fields provided for update")
        
    update_data["updated_at"] = datetime.utcnow()
    
    # Data Isolation: The update will silently fail if the user_id doesn't match
    result = await db_config.db["tasks"].update_one(
        {"_id": ObjectId(task_id), "user_id": current_user["_id"]},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found or not authorized")
        
    return {"message": "Task updated successfully"}

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str, current_user: dict = Depends(get_current_user)):
    """Deletes a task securely."""
    
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Invalid Task ID")
        
    result = await db_config.db["tasks"].delete_one({
        "_id": ObjectId(task_id),
        "user_id": current_user["_id"]
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found or not authorized")