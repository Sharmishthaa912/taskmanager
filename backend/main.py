from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from database import todo_collection, todo_helper
from models import TodoSchema, UpdateTodoModel
from bson import ObjectId

app = FastAPI(title="Todo List API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/todos")
async def get_todos():
    todos = []
    async for todo in todo_collection.find():
        todos.append(todo_helper(todo))
    return todos

@app.post("/api/todos")
async def add_todo(todo: TodoSchema):
    todo_dict = {"title": todo.title, "completed": todo.completed}
    new_todo = await todo_collection.insert_one(todo_dict)
    created_todo = await todo_collection.find_one({"_id": new_todo.inserted_id})
    return todo_helper(created_todo)

@app.put("/api/todos/{id}")
async def update_todo_data(id: str, req: dict = Body(...)):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid ID")
    
    update_data = {k: v for k, v in req.items() if k in ["title", "completed"]}
    if len(update_data) >= 1:
        update_result = await todo_collection.update_one(
            {"_id": ObjectId(id)}, {"$set": update_data}
        )
        if update_result.modified_count == 1:
            updated_todo = await todo_collection.find_one({"_id": ObjectId(id)})
            if updated_todo:
                return todo_helper(updated_todo)
    
    existing_todo = await todo_collection.find_one({"_id": ObjectId(id)})
    if existing_todo:
        return todo_helper(existing_todo)
    raise HTTPException(status_code=404, detail="Todo not found")

@app.delete("/api/todos/{id}")
async def delete_todo_data(id: str):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid ID")
    delete_result = await todo_collection.delete_one({"_id": ObjectId(id)})
    if delete_result.deleted_count == 1:
        return {"status": "success"}
    raise HTTPException(status_code=404, detail="Todo not found")
