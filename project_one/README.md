# project_one — Full Stack To Do App

Aplicación full stack de lista de tareas (To Do):

```
back/     Backend FastAPI + PostgreSQL (API REST)
front/    Frontend Next.js 16 (Pages Router, JavaScript)
```

| Carpeta | Stack | Función |
|---------|-------|---------|
| `back/` | Python 3.14, FastAPI, SQLAlchemy, Alembic, PostgreSQL | API REST CRUD de tareas |
| `front/` | Next.js 16.2, React 19, lodash | UI de la lista de tareas |

---

## 1. Backend — `back/`

API REST construida con FastAPI y SQLAlchemy sobre PostgreSQL, con migraciones de Alembic.

### Requisitos

- Python >= 3.14
- PostgreSQL en ejecución
- Proyecto gestionado con `uv` (existe `uv.lock`)

### Configuración

El archivo `.env` ya existe en `back/`:

```
DATABASE_HOST=localhost
DATABASE_NAME=frontback
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_PORT=5432
SQLALCHEMY_URL=postgresql
APP_NAME="Full Stack To Do App"
```

### Crear la base de datos

Con el contenedor de PostgreSQL en marcha:

```bash
docker exec -it co_postgres /bin/bash
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE ROLE "frontback" WITH PASSWORD 'sm4rtn3xt';
    ALTER ROLE "frontback" WITH LOGIN;
    CREATE DATABASE "frontback" WITH OWNER = "frontback";
    \c "frontback"
    CREATE EXTENSION hstore SCHEMA public;
EOSQL
```

### Instalación y ejecución

```bash
cd back
uv sync                        # instala dependencias (pyproject.toml)
uv run alembic upgrade head    # aplica la migración y crea la tabla "todos"
uv run uvicorn main:app --reload
```

La API queda en `http://localhost:8000` (docs interactivas en `/docs`).

### Endpoints

Todas las rutas usan el prefijo `/ednpoint` (typo existente en `routers/endpoint.py`).

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Comprueba que el backend responde ("Hello World") |
| `GET` | `/ednpoint/todos` | Lista todas las tareas (filtro opcional `?completed=true/false`) |
| `POST` | `/ednpoint/todos` | Crea una tarea (`{ "name", "completed" }`) |
| `GET` | `/ednpoint/todos/{id}` | Obtiene una tarea por id |
| `PUT` | `/ednpoint/todos/{id}` | Actualiza una tarea |
| `DELETE` | `/ednpoint/todos/{id}` | Elimina una tarea |

### Estructura

```
main.py                    Arranque de FastAPI, CORS y handler de errores
config/
  config.py                Configuración (pydantic-settings) desde .env
  alembic.ini, alembic/    Migraciones de base de datos (tabla "todos")
database/
  database.py              Conexión a PostgreSQL (SQLAlchemy)
  models.py                Modelo ToDo
  schema.py                Esquemas Pydantic (ToDoRequest / ToDoResponse)
routers/
  endpoint.py              Rutas del API
service/
  service_crud.py          Lógica de negocio (CRUD)
```

---

## 2. Frontend — `front/`

Frontend Next.js 16 (Pages Router, JavaScript) que consume la API del backend para listar, crear, editar y eliminar tareas.

### Configuración

El archivo `.env` de `front/` define la URL del backend **incluyendo el prefijo** `/ednpoint`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000/ednpoint
```

### Ejecución

```bash
cd front
npm install
npm run dev
```

Abre `http://localhost:3000`.

El frontend llama a `NEXT_PUBLIC_API_URL + /todos`, `/todos/{id}`... por eso la variable debe apuntar al backend con el prefijo `/ednpoint`.

### Estructura

```
pages/
  index.js                 Página principal ("Full Stack Book To Do")
components/
  layout.js                Cabecera "To Do"
  todo.js                  Fila de tarea (checkbox, texto, eliminar)
  todo-list.js             Lista de tareas + fetch a la API
styles/                    CSS modules
```

---

## Notas

- El prefijo `/ednpoint` es un typo en `routers/endpoint.py`; los frontends ya lo contemplan en `NEXT_PUBLIC_API_URL`.
- No committear `.env` con claves reales; usa placeholders o variables de entorno.
