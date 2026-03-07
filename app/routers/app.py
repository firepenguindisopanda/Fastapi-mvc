from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import select
from app.database import SessionDep
from app.models import *
from app.auth import *
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from fastapi import status
from pydantic import BaseModel
from . import templates

app_router = APIRouter()


class TodoCreate(BaseModel):
    title: str
    description: str = ""


@app_router.get("/app", response_class=HTMLResponse)
async def app(request: Request, user: AuthDep, db: SessionDep):
    return templates.TemplateResponse(
        request=request, name="app.html", context={"user": user}
    )


@app_router.get("/todos", response_class=HTMLResponse)
async def todos(request: Request, user: AuthDep, db: SessionDep):
    todos = db.exec(select(Todo).where(Todo.user_id == user.id)).all()
    return templates.TemplateResponse(
        request=request, name="todos.html", context={"user": user, "todos": todos}
    )


@app_router.post("/todos")
async def create_todo(
    request: Request, todo: TodoCreate, user: AuthDep, db: SessionDep
):
    new_todo = Todo(title=todo.title, description=todo.description, user_id=user.id)  # type: ignore
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    return {"success": True, "todo": new_todo}


@app_router.post("/todos/{todo_id}/toggle")
async def toggle_todo(request: Request, todo_id: int, user: AuthDep, db: SessionDep):
    todo = db.get(Todo, todo_id)
    if not todo or todo.user_id != user.id:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.completed = not todo.completed
    db.commit()
    return {"success": True}


@app_router.delete("/todos/{todo_id}")
async def delete_todo(request: Request, todo_id: int, user: AuthDep, db: SessionDep):
    todo = db.get(Todo, todo_id)
    if not todo or todo.user_id != user.id:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return {"success": True}
