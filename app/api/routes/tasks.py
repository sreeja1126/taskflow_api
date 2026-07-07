from fastapi import APIRouter, Depends, status, HTTPException
from typing import List
from app.models.task import TaskCreate, Task, TaskUpdate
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

@router.get("/stats/summary")
async def get_task_stats(current_user: dict = Depends(get_current_user)):
    """
    MongoDB Aggregation Pipeline: Groups tasks by status to provide analytical insights.
    """
    pipeline = [
        # Step 1: Filter tasks belonging only to the logged-in user
        {"$match": {"user_id": str(current_user["_id"])}},
        
        # Step 2: Group by the 'status' field and count the occurrences
        {"$group": {
            "_id": "$status",
            "total_tasks": {"$sum": 1}
        }},
        
        # Step 3: Sort by count in descending order
        {"$sort": {"total_tasks": -1}}
    ]
    
    # Execute the aggregation pipeline
    cursor = db_config.db["tasks"].aggregate(pipeline)
    stats = await cursor.to_list(length=100)
    
    return {"analytics": stats}
        
    return tasks

@router.put("/{task_id}")
async def update_task(task_id: str, task_update: TaskUpdate, current_user: dict = Depends(get_current_user)):
    # Remove None values so we only update fields that were actually provided
    update_data = {k: v for k, v in task_update.model_dump().items() if v is not None}
    
    if len(update_data) >= 1:
        update_result = await db_config.db["tasks"].update_one(
            {"_id": ObjectId(task_id), "user_id": str(current_user["_id"])},
            {"$set": update_data}
        )
        
        if update_result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Task not found or no changes made")
            
    # Fetch the newly updated task to return and broadcast
    updated_task = await db_config.db["tasks"].find_one({"_id": ObjectId(task_id)})
    
    if updated_task:
        updated_task["_id"] = str(updated_task["_id"])
        
        # Broadcast the update to the live feed
        await manager.broadcast({
            "event": "task_updated",
            "data": updated_task
        })
        return updated_task
        
    raise HTTPException(status_code=404, detail="Task not found")

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str, current_user: dict = Depends(get_current_user)):
    delete_result = await db_config.db["tasks"].delete_one(
        {"_id": ObjectId(task_id), "user_id": str(current_user["_id"])}
    )
    
    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
        
    # Broadcast the deletion to the live feed
    await manager.broadcast({
        "event": "task_deleted",
        "data": {"task_id": task_id}
    })
    
    return None