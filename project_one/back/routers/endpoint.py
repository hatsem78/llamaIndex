from typing import List
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from database.database import SessionLocal
from database.schema import ToDoResponse, ToDoRequest
from service.service_crud import CRUD

router = APIRouter(
    prefix="/ednpoint",
    tags=["endpoint"],
    responses={404: {"description": "Not found"}},
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/todos", response_model=List[ToDoResponse])
def read_todos(completed: bool = None, db: Session = Depends(get_db)):
    return CRUD().read_todos(db, completed)


@router.post("/todos", response_model=ToDoResponse)
def create_todo(todo: ToDoRequest, db: Session = Depends(get_db)):
    return CRUD().create_todo(db, todo)


@router.get("/todos/{id}", response_model=ToDoResponse)
def read_todo(id: int, db: Session = Depends(get_db)):
    db_todo = CRUD().read_todo(db, id)
    if db_todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")
    return db_todo


@router.put("/todos/{id}", response_model=ToDoResponse)
def update_todo(id: int, todo: ToDoRequest, db: Session = Depends(get_db)):
    db_todo = CRUD().update_todo(db, id, todo)
    if db_todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")
    return db_todo


@router.delete("/todos/{id}")
def delete_todo(id: int, db: Session = Depends(get_db)):
    result = CRUD().delete_todo(db, id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")
    return {"detail": "ToDo deleted successfully"}
