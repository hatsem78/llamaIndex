### Crear el proyect con uv
    
    uv init back_end
    cd back_end
Agregar dependencias:

    uv add fastapi
    uv add "uvicorn[standard]"
    uv add alembic
    uv add pytest 
    uv add requests
    uv add pydantic_settings
    uv add psycopg2-binary
    uv tool install flake8
    uv add boto3
    uv add python-multipart

### Cambiar el main.py

Cambiar el contenido de main.py por:

    from functools import lru_cache
    from typing import Union

    from fastapi import FastAPI, Depends
    from fastapi.responses import PlainTextResponse
    from starlette.exceptions import HTTPException as StarletteHTTPException
    from fastapi.middleware.cors import CORSMiddleware


    app = FastAPI()

    # CORS configuration, needed for frontend development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


    # global http exception handler, to handle errors
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request, exc):
        print(f"{repr(exc)}")
        return PlainTextResponse(str(exc.detail), status_code=exc.status_code)

    @app.get("/")
    def read_root():
        # print the app_name configuration
        return "Hello World"


    @app.get("/items/{item_id}")
    def read_item(item_id: int, q: Union[str, None] = None):
        return {"item_id": item_id, "q": q}

es lo minimo y dispensable para arrancar FastApi, para probar si funciona

    uv run uvicorn main:app --reload --port 8003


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
    SQLALCHEMY_URL=postgresql
    APP_NAME="Full Stack To Do App"
    AWS_KEY=tu-clave-aws
    AWS_SECRET=tu-secreto-aws
mkdir -p config && touch config/config.py
    cd config
    crear touch config.py, crear la clase
    
    import boto3
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    # Database settings
    DATABASE_HOST: str
    DATABASE_NAME: str
    DATABASE_USER: str
    DATABASE_PASSWORD: str
    DATABASE_PORT: int

    # App settings
    app_name: str = "Full Stack PDF CRUD App"

    # AWS settings
    AWS_KEY: str
    AWS_SECRET: str
    AWS_S3_BUCKET: str = "pdf-basic-app-julio-012726"

    def get_s3_client(self):
        """Create and return an S3 client instance"""
        return boto3.client(
            's3',
            aws_access_key_id=self.AWS_KEY,
            aws_secret_access_key=self.AWS_SECRET
        )


    @lru_cache
    def get_settings() -> Settings:
        """
        Create and cache a Settings instance.
        This ensures settings are loaded only once.
        """
        return Settings()

### Migración base de datos Alembic
    crear la configuración inicial
    cd config
    alembic init alembic

Edit alembic/env.py, para tener acceso a las credenciales de la base de datos en su archivo .env, 
agregue las siguientes líneas:
    
    from dotenv import load_dotenv
    load_dotenv()
Y ahora inserta la siguiente línea después de la línea 13:
    
    config.set_main_option("sqlalchemy.url", f"{os.environ['DATABASE_USER']}://{os.environ['DATABASE_USER']}:{os.environ['DATABASE_PASSWORD']}@{os.environ['DATABASE_HOST']}:{os.environ['DATABASE_PORT']}/{os.environ['DATABASE_NAME']}")
en el archivo comentar alembic.ini

    comentar
    ;sqlalchemy.url = driver://user:pass@localhost/dbname
    Crear una tabla todos 
    alembic revision -m "create todos table"

Comprueba las actualizaciones en alambic/versions. 
Edita el archivo alambic/versions/xxx_create_todos_table.py para definir el esquema de la nueva tabla.

    def upgrade() -> None:
    op.create_table(
        'pdfs',
        sa.Column('id', sa.BigInteger, primary_key=True),
        sa.Column('name', sa.Text, nullable=False),
        sa.Column('file', sa.Text, nullable=False),
        sa.Column('selected', sa.Boolean, nullable=False, default=False)
    )


    def downgrade() -> None:
        """Downgrade schema."""
        op.execute("pdfs;")
Ejecutar la migración 
    
    alembic upgrade head

### Create the schema.py file in the root directory of the backend to set up the schemas
    
    Este código en el archivo schema.py define la estructura de los datos utilizados en tu aplicación, específicamente para trabajar con elementos de la lista de tareas pendientes. Utiliza Pydantic, una biblioteca de Python que ayuda a validar y serializar datos. Analicemos
    mkdir -p database && touch database/schema.py

    from pydantic import BaseModel

    class PDFRequest(BaseModel):
        name: str
        selected: bool
        file: str
    
    
    class PDFResponse(BaseModel):
        id: int
        name: str
        selected: bool
        file: str
    
        model_config = {
            "from_attributes": True
        }

## Crea el archivo models.py en el directorio raíz del backend para definir la estructura de un elemento "to-do" en la base de datos.

    tocuh database/database.py
    touch database/models.py
    
    from sqlalchemy import Boolean, Column, LargeBinary, Integer, Text
    from database import Base
    
    class PDF(Base):
        __tablename__ = "pdfs"
    
        id = Column(Integer, primary_key=True, index=True)
        name = Column(Text)
        file = Column(Text)
        selected = Column(Boolean, default=False)

### Crea el archivo service_crud.py del backend para gestionar las operaciones CRUD principales.

    from typing import Any

    from sqlalchemy.orm import Session
    from fastapi import UploadFile, HTTPException
    from botocore.exceptions import NoCredentialsError, BotoCoreError
    
    from config.config import Settings
    from database.models import PDF
    from database.schema import PDFRequest


    class CRUD(Settings):
        def __init__(self, **values: Any):
            # TODO document why this method is empty
            super().__init__(**values)
    
        def create_pdf(self, db: Session, pdf: PDFRequest):
            db_pdf = PDF(name=pdf.name, selected=pdf.selected, file=pdf.file)
            db.add(db_pdf)
            db.commit()
            db.refresh(db_pdf)
            return db_pdf
    
        def read_pdfs(self, db: Session, selected: bool = None):
            if selected is None:
                return db.query(PDF).all()
            else:
                return db.query(PDF).filter(PDF.selected == selected).all()
    
        def read_pdf(self, db: Session, id: int):
            return db.query(PDF).filter(PDF.id == id).first()
    
        def update_pdf(self, db: Session, id: int):
            db_pdf = db.query(PDF).filter(PDF.id == id).first()
            if db_pdf is None:
                return None
            update_data = {'exclude_unset': True}
            for key, value in update_data.items():
                setattr(db_pdf, key, value)
            db.commit()
            db.refresh(db_pdf)
            return db_pdf
    
        def delete_pdf(self, db: Session, id: int):
            db_pdf = db.query(PDF).filter(PDF.id == id).first()
            if db_pdf is None:
                return None
            db.delete(db_pdf)
            db.commit()
            return True
    
        def upload_pdf(self, db: Session, file: UploadFile, file_name: str):
            s3_client = Settings.get_s3_client()
            BUCKET_NAME = Settings().AWS_S3_BUCKET
    
            try:
                s3_client.upload_fileobj(
                    file.file,
                    BUCKET_NAME,
                    file_name
                )
                file_url = f'https://{BUCKET_NAME}.s3.amazonaws.com/{file_name}'
    
                db_pdf = PDF(name=file.filename, selected=False, file=file_url)
                db.add(db_pdf)
                db.commit()
                db.refresh(db_pdf)
                return db_pdf
            except NoCredentialsError:
                raise HTTPException(status_code=500, detail="Error in AWS credentials")

### Crear los endpoint

    mkdir -p routers/ && touch routers/endpoint.py 