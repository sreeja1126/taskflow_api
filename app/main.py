from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import connect_to_mongo, close_mongo_connection


from app.api.routes import auth, tasks , websockets

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    yield 
    await close_mongo_connection()

app = FastAPI(title="TaskFlow API", lifespan=lifespan)

# Register the routers
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["Tasks"])
app.include_router(websockets.router, tags=["WebSockets"])

@app.get("/")
async def root():
    return {"message": "TaskFlow API is running perfectly!"}