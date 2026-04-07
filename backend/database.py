import os
from motor.motor_asyncio import AsyncIOMotorClient

# Using local mongodb by default, or an environment variable if provided
MONGO_DETAILS = os.getenv("MONGO_URI", "mongodb://localhost:27017")

client = AsyncIOMotorClient(MONGO_DETAILS)
database = client.todolist

todo_collection = database.get_collection("todos")

# Helper to format return
def todo_helper(todo) -> dict:
    return {
        "id": str(todo["_id"]),
        "title": todo["title"],
        "completed": todo["completed"],
    }
