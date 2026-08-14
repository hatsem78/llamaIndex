# python_ai

Repositorio de proyectos de Python + IA. Contiene cuatro proyectos independientes, cada uno con su propio `README.md` con instrucciones de uso, instalación, endpoints y estructura:

| Proyecto | Descripción | Documentación |
|----------|-------------|---------------|
| **project_one** | Proyecto de aprendizaje full stack: App ToDo (FastAPI + Next.js) y App PDF CRUD con AWS S3 + notebooks | [`project_one/README.md`](project_one/README.md) |
| **project_two** | App PDF CRUD: backend FastAPI (S3 + PostgreSQL) + frontend Next.js 14 | [`project_two/README.md`](project_two/README.md) |
| **project_three** | App PDF CRUD refactorizada: backend FastAPI en capas, puerto 8003 | [`project_three/README.md`](project_three/README.md) |
| **RAG** | Chat RAG sobre PDFs (LangChain + OpenAI + PGVector) con frontend React | [`RAG/README.md`](RAG/README.md) |

---

## Resumen por proyecto

### project_one

Proyecto de aprendizaje "full stack" con dos aplicaciones y notebooks:

- **App ToDo** — backend FastAPI (`back/`) con CRUD de tareas bajo el prefijo `/ednpoint`, y dos frontends equivalentes: `front/` (Next.js Pages Router, JavaScript) y `frontend/` (Next.js App Router, TypeScript + Tailwind). Requiere `NEXT_PUBLIC_API_URL` apuntando al backend.
- **App PDF CRUD** — `048-pdfapp-backend/` (FastAPI + PostgreSQL + AWS S3, Poetry) y `049-pdfapp-frontendd/` (Next.js 16).
- **Notebooks** — `049-pdfapp-notebooks/`: guías paso a paso (EN/ES) del desarrollo del PDF App (S3, backend, boto3, frontend).

### project_two

App full stack de gestión de PDFs:

- `pdf-fastapi-backend/` — FastAPI + PostgreSQL + AWS S3, CRUD de PDFs (`/pdfs`) con `requirements.txt` + Alembic.
- `pdf-vercel-frontend/pdf-app/` — Frontend Next.js 14 que consume la API.

### project_three

Versión refactorizada del PDF CRUD App en un único backend FastAPI con arquitectura en capas (`config/`, `database/`, `routers/`, `service/`), logging, Alembic y ejecución en el puerto 8003. Pendiente: bug en `service_crud.py` (`AWS_S3_BUCKETT`).

### RAG

Chat con tus PDFs mediante RAG (Retrieval-Augmented Generation):

- `back_end/` — Scaffold LangServe (incompleto) + notebooks + loader de datos.
- `back_end_two/` — Versión funcional: API FastAPI (subida de PDFs, `/upload`, `/load-and-process-pdfs`), cadena LangServe `/rag` (MultiQueryRetriever + PGVector + historial) y frontend React con chat en streaming.
- Requiere PostgreSQL con **pgvector** y `OPENAI_API_KEY`.

---

## Notas comunes

- Los frontends consumen el backend mediante la variable `NEXT_PUBLIC_API_URL` (ver README de cada proyecto).
- No committear archivos `.env` con claves reales; usa placeholders o variables de entorno. Si trabajas en este repo, revisa que los `.env` existentes no contengan secretos.
