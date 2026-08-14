# RAG — Chat con tus PDFs

Aplicación **RAG** (Retrieval-Augmented Generation) para chatear con documentos PDF privados (en este caso, PDFs de la familia Kennedy). Combina **LangChain + OpenAI** para generar respuestas basadas en el contenido de los PDFs, indexados en **PostgreSQL con pgvector**.

```
back_end/       Versión inicial (scaffold LangServe + notebooks + loader de datos) — incompleta
back_end_two/   Versión 2 funcional (API + cadena RAG + frontend React)
requirements.txt  Dependencias de la versión 1 (frozen)
```

---

## Arquitectura (versión funcional: `back_end_two/`)

1. Los **PDFs** se suben a `back_end_two/pdf-documents/`.
2. El script `rag-data-loader/rag_load_and_process.py` los lee, los divide en *chunks* semánticos y genera **embeddings** con OpenAI, guardándolos en **PGVector** (colección `collection164`).
3. La cadena RAG (`app/rag_chain.py`) recupera los fragmentos relevantes con un **MultiQueryRetriever**, los pasa a GPT-4 como contexto y responde. El **historial del chat** se guarda en SQLite/PostgreSQL (`pdf_rag_history`).
4. El **frontend React** muestra la conversación en streaming (SSE) e incluye subida/procesado de PDFs.

```
back_end_two/
  app/
    server.py       API FastAPI (subida, procesado, cadena LangServe /rag)
    rag_chain.py    Cadena RAG (PGVector + MultiQueryRetriever + historial)
  rag-data-loader/
    rag_load_and_process.py   Carga y vectoriza los PDFs
  pdf-documents/    PDFs a indexar
  frontend/         UI React (TypeScript + Tailwind)
  Dockerfile        Imagen Docker del backend
```

---

## Requisitos

- Python 3.11 (`back_end_two` usa Poetry con `python >=3.11,<3.12`)
- Node.js (para el frontend React)
- PostgreSQL en ejecución con la extensión **pgvector**
- Clave de API de OpenAI (`OPENAI_API_KEY`)

### Preparar PostgreSQL

Crear la base de datos de vectores con la extensión `vector` (ejemplo, adapta usuario/contraseña):

```sql
CREATE ROLE "database164" WITH PASSWORD 'sm4rtn3xt' LOGIN;
CREATE DATABASE "database164" WITH OWNER = "database164";
\c "database164"
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS hstore SCHEMA public;
```

Además, la cadena usa una base `pdf_rag_history` para el historial de conversación (crearla con el usuario `postgres`/`postgres` según la cadena de conexión de `app/rag_chain.py`, o ajusta esa cadena).

### Variables de entorno

Crear `.env` en `back_end_two/` (la cadena y el loader hacen `load_dotenv()`):

```
OPENAI_API_KEY=tu_clave_openai
```

Opcional (trazado en LangSmith):

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=tu_clave_langsmith
LANGCHAIN_PROJECT=mi-proyecto
```

---

## Instalación y ejecución

### 1. Backend (`back_end_two/`)

```bash
cd back_end_two
poetry install
poetry run uvicorn app.server:app --reload --port 8000
```

API en `http://localhost:8000` (docs en `/docs`).

### 2. Frontend (`back_end_two/frontend/`)

```bash
cd back_end_two/frontend
npm install
npm start
```

UI en `http://localhost:3000`.

### 3. Flujo de uso

1. En la UI, sube PDFs con **Upload PDFs** (o copia los ficheros directamente a `back_end_two/pdf-documents/`).
2. Pulsa **Load and Process PDFs** para indexarlos en PGVector (ejecuta `rag_load_and_process.py`).
3. Escribe una pregunta en el chat y pulsa **Send**. Las respuestas se muestran en streaming junto a las **fuentes** de los PDFs consultados.

### Endpoints del API

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/` | Redirige a `/docs` |
| `POST` | `/upload` | Sube uno o varios PDFs a `pdf-documents/` (multipart, campo `files`) |
| `POST` | `/load-and-process-pdfs` | Ejecuta el script que carga y vectoriza los PDFs |
| `POST` | `/rag/invoke` | Invoca la cadena RAG (LangServe). Body: `{ "input": { "question": "..." }, "config": { "configurable": { "sessionId": "..." } } }` |
| `POST` | `/rag/stream` | Ídem en streaming (SSE), usado por el frontend |
| `GET` | `/rag/static/{archivo}` | Sirve los PDFs subidos para su descarga |

---

## Versión inicial — `back_end/`

Scaffold generado con LangServe. **No implementa ninguna cadena**: `app/server.py` usa `add_routes(app, NotImplemented)`, por lo que solo sirve como base de desarrollo.

Incluye notebooks (partes 1–5) en `ipynb_checkpoints/` y el loader `rag-data-loader/rag-data-loader.py` (carga PDFs → SemanticChunker → PGVector `collection164`).

```bash
cd back_end
uv sync                 # o: pip install -r ../requirements.txt
uv run langchain serve  # o: uvicorn app.server:app --reload --port 8000
```

### Docker (ambas versiones)

```bash
cd back_end          # o back_end_two
docker build -t rag-app .
docker run -e OPENAI_API_KEY=$OPENAI_API_KEY -p 8080:8080 rag-app
```

---

## Notas / pendientes

- `back_end_two/rag-data-loader/rag_load_and_process.py` tiene una **ruta absoluta hardcodeada** (`/Users/juliocolomer/...`); debe apuntar a la carpeta local de PDFs (p. ej. `os.path.abspath("../pdf-documents")`) para que funcione en tu máquina.
- `back_end_two/app/rag_chain.py` y el loader usan cadenas de conexión fijas a `localhost:5432` (`database164` y `pdf_rag_history`); ajusta usuario/contraseña/base según tu PostgreSQL.
- El Dockerfile de `back_end_two` contiene un typo (`COPY ./package[s] ./packages`) que impide construir la imagen tal cual.
- El `rag_chain.py` de `back_end_two` depende de `pydantic < 2` (ver `pyproject.toml`).
- No committear `.env` con claves reales; usa placeholders o variables de entorno.
