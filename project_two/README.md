# project_two — PDF CRUD App

Aplicación full stack de gestión de PDFs: un backend FastAPI que guarda los ficheros en **AWS S3** y el registro en **PostgreSQL**, y un frontend Next.js.

```
pdf-fastapi-backend/            Backend FastAPI (S3 + PostgreSQL)
pdf-vercel-frontend/pdf-app/    Frontend Next.js 14
```

---

## 1. Backend — `pdf-fastapi-backend/`

API REST construida con FastAPI, SQLAlchemy y Alembic. Al subir un PDF, el fichero se almacena en un bucket S3 y se guarda la URL en la base de datos.

### Requisitos

- Python 3.x
- PostgreSQL en ejecución
- Cuenta de AWS con un bucket S3
- Creamos el entorno con `venv` + `pip` (proyecto con `requirements.txt`)

### Configuración

No hay `.env` incluido; crearlo en `pdf-fastapi-backend/`:

```
DATABASE_HOST=localhost
DATABASE_NAME=pdfapp
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_PORT=5432

AWS_KEY=TU_CLAVE_AWS
AWS_SECRET=TU_SECRETO_AWS
AWS_S3_BUCKET=pdf-basic-app     # valor por defecto en config.py
```

### Instalación y ejecución

```bash
cd pdf-fastapi-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

alembic upgrade head            # crea la tabla "pdfs"
uvicorn main:app --reload
```

API en `http://localhost:8000` (docs interactivas en `/docs`).

### Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/pdfs` | Crea un registro de PDF (`{ "name", "selected", "file" }`) |
| `POST` | `/pdfs/upload` | Sube un archivo PDF al bucket S3 y crea su registro |
| `GET` | `/pdfs` | Lista PDFs (filtro opcional `?selected=true/false`) |
| `GET` | `/pdfs/{id}` | Obtiene un PDF por id |
| `PUT` | `/pdfs/{id}` | Actualiza un PDF |
| `DELETE` | `/pdfs/{id}` | Elimina un PDF |

### Estructura

```
alembic/            Migraciones de base de datos (tabla "pdfs")
main.py             Arranque de FastAPI + configuración CORS
config.py           Configuración (variables de entorno + cliente S3)
database.py         Conexión a PostgreSQL (SQLAlchemy)
models.py           Modelo PDF
schemas.py          Esquemas Pydantic (PDFRequest / PDFResponse)
crud.py             Operaciones CRUD + subida a S3
routers/pdfs.py     Rutas del API
```

---

## 2. Frontend — `pdf-vercel-frontend/pdf-app/`

Frontend Next.js 14 (Pages Router) que consume la API del backend: listar, crear, editar, seleccionar, ver y eliminar PDFs.

### Ejecución

```bash
cd pdf-vercel-frontend/pdf-app
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Abre `http://localhost:3000`.

La variable `NEXT_PUBLIC_API_URL` debe apuntar a la URL base del backend (sin prefijo de ruta).

---

## Notas

- Para el despliegue en Vercel, define `NEXT_PUBLIC_API_URL` apuntando a la URL pública del backend.
- No committear `.env` con claves reales; usa placeholders o variables de entorno.
