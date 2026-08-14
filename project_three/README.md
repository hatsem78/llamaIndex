# project_three — PDF CRUD App (refactor)

Versión refactorizada del **PDF CRUD App**: un único backend FastAPI con una estructura de carpetas limpia (config, database, routers, service), logging y migraciones de Alembic. Los ficheros se guardan en **AWS S3** y los registros en **PostgreSQL**.

```
back_end/   Backend FastAPI
```

---

## Backend — `back_end/`

API REST de PDFs con arquitectura en capas.

### Requisitos

- Python 3.14+ (según `pyproject.toml`)
- PostgreSQL en ejecución
- Cuenta de AWS con un bucket S3
- Proyecto gestionado con `uv` (existe `uv.lock`)

### Configuración

Crear/ajustar el `.env` en `back_end/` (hay uno de ejemplo ya presente):

```
DATABASE_HOST=localhost
DATABASE_NAME=frontback
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_PORT=5432
SQLALCHEMY_URL=postgresql
APP_NAME="Full Stack To Do App"

AWS_KEY=tu-clave-aws
AWS_SECRET=tu-secreto-aws
AWS_S3_BUCKET=pdf-basic-app     # valor por defecto en config/config.py
```

> **IMPORTANTE:** reemplaza `tu-clave-aws` y `tu-secreto-aws` con credenciales reales.

### Instalación y ejecución

```bash
cd back_end
uv sync                       # instala dependencias
uv run alembic upgrade head   # aplica migraciones (tabla "pdfs")
uv run python main.py         # arranca en http://localhost:8003
```

O directamente con uvicorn:

```bash
uv run uvicorn main:app --reload --port 8003
```

API en `http://localhost:8003` (docs interactivas en `/docs`).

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
main.py                 Arranque de FastAPI, CORS y logging
config/
  config.py             Configuración (pydantic-settings) + cliente S3 + logger
  alembic/              Migraciones (tabla "pdfs")
database/
  database.py           Conexión a PostgreSQL
  models.py             Modelo PDF
  schema.py             Esquemas Pydantic (PDFRequest / PDFResponse)
routers/
  endpoint.py           Rutas del API
service/
  service_crud.py       Lógica de negocio (CRUD + subida a S3)
```

---

## Notas / pendientes

- **Bug conocido:** en `service/service_crud.py` la subida a S3 usa `Settings().AWS_S3_BUCKETT` (typo). El nombre correcto de la variable es `AWS_S3_BUCKET`; mientras no se corrija, el endpoint `/pdfs/upload` fallará con `AttributeError`.
- No committear `.env` con claves reales; usa placeholders o variables de entorno.
