### `Activate env`
    source .venv/bin/activate 

### create data Base
    
    intro docker:
    docker exec -it co_postgres /bin/bash
    create database

    psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
        CREATE ROLE "frontback" WITH PASSWORD 'sm4rtn3xt';
        ALTER ROLE "frontback" WITH LOGIN;
        CREATE DATABASE "frontback" WITH OWNER = "frontback";
        \c "frontback"
        CREATE EXTENSION hstore SCHEMA public;
    EOSQL

## Migrate database

crear touch .env en la raiz del proyecto agregar las siguentes variables:
        
    DATABASE_HOST=localhost
    DATABASE_NAME=frontback
    DATABASE_USER=postgres
    DATABASE_PASSWORD=postgres
    DATABASE_PORT=5432
    APP_NAME="Full Stack To Do App"
    
mkdir config
    cd config
    crear touch config.py, crear la clase
    from pydantic_settings import BaseSettings    
    
    class Settings(BaseSettings):
        DATABASE_HOST: str
        DATABASE_NAME: str
        DATABASE_USER: str
        DATABASE_PASSWORD: str
        DATABASE_PORT: int
        app_name: str = "Full Stack To Do App"

    class Config:
        env_file = ".env"
        extra = "ignore"

    Initialize Alembic 
    After the initial check, close the app and set the database migrations
    alembic init alembic
    alembic upgrade head

    Edit alembic/env.py

    Para tener acceso a las credenciales de la base de datos en su archivo .env, agregue las siguientes líneas:

    from dotenv import load_dotenv
    load_dotenv()

    Y ahora inserta la siguiente línea después de la línea 13:
    config.set_main_option("sqlalchemy.url", f"{os.environ['DATABASE_USER']}://{os.environ['DATABASE_USER']}:{os.environ['DATABASE_PASSWORD']}@{os.environ['DATABASE_HOST']}:{os.environ['DATABASE_PORT']}/{os.environ['DATABASE_NAME']}")
    en el archivo comentar alembic.ini
    ;sqlalchemy.url = driver://user:pass@localhost/dbname
    Crear una tabla todos 
    alembic revision -m "create todos table"

    Comprueba las actualizaciones en alambic/versions. Edita el archivo alambic/versions/xxx_create_todos_table.py para definir el esquema de la nueva tabla.

Se debe editar xxx_create_todos_table.py
    
    def upgrade() -> None:
    op.create_table(
        'todos',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.text, nullable=False),
        sa.Column('completed', sa.bool),
    )

    def downgrade() -> None:
        """Downgrade schema."""
        op.execute("drop table todos;")
para ejecutar la migración 
    alembic upgrade head

### Create the schema.py file in the root directory of the backend to set up the schemas
    
    Este código en el archivo schema.py define la estructura de los datos utilizados en tu aplicación, específicamente para trabajar con elementos de la lista de tareas pendientes. Utiliza Pydantic, una biblioteca de Python que ayuda a validar y serializar datos. Analicemos
    touch schema.py

    from pydantic import BaseModel

    class ToDoRequest(BaseModel):
        name: str
        completed: bool

    class ToDoResponse(BaseModel):
        name: str
        completed: bool
        id: int

        class Config:
            orm_mode = True

## Crea el archivo models.py en el directorio raíz del backend para definir la estructura de un elemento "to-do" en la base de datos.
    touch models.py
    from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
    from sqlalchemy.orm import relationship
    from database import Base

    class ToDo(Base):
        __tablename__ = "todos"

        id = Column(Integer, primary_key=True, index=True)
        name = Column(String)
        completed = Column(Boolean, default=False)

### Crea el archivo service_crud.py del backend para gestionar las operaciones CRUD principales.

    mkdir -p service && touch service/service_crud.py

    from sqlalchemy.orm import Session
    class CRUD:
        def __init__(self):
            pass

        def read_todos(self, db: Session, completed: bool):
            if completed is None:
                return db.query(models.ToDo).all()
            else:
                return db.query(models.ToDo).filter(models.ToDo.completed == completed).all() 


        def create_todo(self, db: Session, todo: schemas.ToDoRequest):
            db_todo = models.ToDo(name=todo.name, completed=todo.completed)
            db.add(db_todo)
            db.commit()
            db.refresh(db_todo)
            return db_todo

        def read_todo(self, db: Session, id: int):
            return db.query(models.ToDo).filter(models.ToDo.id == id).first()

        def update_todo(self, db: Session, id: int, todo: schemas.ToDoRequest):
            db_todo = db.query(models.ToDo).filter(models.ToDo.id == id).first()
            if db_todo is None:
                return None
            db.query(models.ToDo).filter(models.ToDo.id == id).update({'name': todo.name, 'completed': todo.completed})
            db.commit()
            db.refresh(db_todo)
            return db_todo

        def delete_todo(self, db: Session, id: int):
            db_todo = db.query(models.ToDo).filter(models.ToDo.id == id).first()
            if db_todo is None:
                return None
            db.query(models.ToDo).filter(models.ToDo.id == id).delete()
            db.commit()
            return True

### Crear el archivo database.py 
    mkdir -p database && touch database/database.py 
    
    import os
    from sqlalchemy import create_engine
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # SQLALCHEMY_DATABASE_URL = f"postgresql://{os.environ['DATABASE_USER']}:@{os.environ['DATABASE_HOST']}/{os.environ['DATABASE_NAME']}"
    
    user = os.environ['DATABASE_USER']
    password = os.environ['DATABASE_PASSWORD']
    host = os.environ['DATABASE_HOST']
    port = os.environ['DATABASE_PORT']
    db_name = os.environ['DATABASE_NAME']
    sqlalchemy_url = os.environ['SQLALCHEMY_URL']
    
    SQLALCHEMY_DATABASE_URL = f"{sqlalchemy_url}://{user}:{password}@{host}:{port}/{db_name}"
    
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    Base = declarative_base()

### Crear el archivo models.py
    touch database/models.py 

    from sqlalchemy import Boolean, Column, Integer, String
    from back.routers.database import Base
    
    class ToDo(Base):
        __tablename__ = "todos"
    
        id = Column(Integer, primary_key=True, index=True)
        name = Column(String)
        completed = Column(Boolean, default=False)

## Crea el archivo routers/endpoint.py con el conjunto de rutas API para gestionar las tareas pendientes.
    
    mkdir -p routers/ && touch routers/endpoint.py 

    from typing import List
    from sqlalchemy.orm import Session
    from fastapi import APIRouter, Depends, HTTPException, status
    import schemas
    import crud
    from database import SessionLocal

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

    @router.get("/todos", response_model=List[schemas.ToDoResponse])
    def read_todos(completed: bool = None, db: Session = Depends(get_db)):
        return crud.CRUD().read_todos(db, completed)

    @router.post("/todos", response_model=schemas.ToDoResponse)
    def create_todo(todo: schemas.ToDoRequest, db: Session = Depends(get_db)):
        return crud.CRUD().create_todo(db, todo)

    @router.get("/todos/{id}", response_model=schemas.ToDoResponse)
    def read_todo(id: int, db: Session = Depends(get_db)):
        db_todo = crud.CRUD().read_todo(db, id)
        if db_todo is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")
        return db_todo  

    @router.put("/todos/{id}", response_model=schemas.ToDoResponse)
    def update_todo(id: int, todo: schemas.ToDoRequest, db: Session = Depends(get_db)):
        db_todo = crud.CRUD().update_todo(db, id, todo)
        if db_todo is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")
        return db_todo

    @router.delete("/todos/{id}")
    def delete_todo(id: int, db: Session = Depends(get_db)):    
        result = crud.CRUD().delete_todo(db, id)
        if result is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")
        return {"detail": "ToDo deleted successfully"}


## Loading backend
    
    uvicorn main:app --reload 
    uvicorn main:app --reload 