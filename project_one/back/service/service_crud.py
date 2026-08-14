from sqlalchemy.orm import Session

from database.models import ToDo
from database.schema import ToDoRequest


class CRUD:
    def __init__(self):
        pass

    def read_todos(self, db: Session, completed: bool):
        if completed is None:
            return db.query(ToDo).all()
        else:
            return db.query(ToDo).filter(ToDo.completed == completed).all()

    def create_todo(self, db: Session, todo: ToDoRequest):
        db_todo = ToDo(name=todo.name, completed=todo.completed)
        db.add(db_todo)
        db.commit()
        db.refresh(db_todo)
        return db_todo

    def read_todo(self, db: Session, id: int):
        return db.query(ToDo).filter(ToDo.id == id).first()

    def update_todo(self, db: Session, id: int, todo: ToDoRequest):
        db_todo = db.query(ToDo).filter(ToDo.id == id).first()
        if db_todo is None:
            return None
        db.query(ToDo).filter(ToDo.id == id).update({'name': todo.name, 'completed': todo.completed})
        db.commit()
        db.refresh(db_todo)
        return db_todo

    def delete_todo(self, db: Session, id: int):
        db_todo = db.query(ToDo).filter(ToDo.id == id).first()
        if db_todo is None:
            return None
        db.query(ToDo).filter(ToDo.id == id).delete()
        db.commit()
        return True
