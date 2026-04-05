# Financial Document Management API

FastAPI backend for financial document uploads, RBAC, and RAG (embeddings in Qdrant, cross-encoder reranking).

## Stack

- **API:** FastAPI, Uvicorn  
- **Database:** PostgreSQL (SQLAlchemy)  
- **Vectors:** Qdrant  
- **ML:** Sentence Transformers (embeddings + reranker)

## Requirements

- Python 3.11+ (local run)  
- Docker and Docker Compose (containerized run)

## Run with Docker

From the project root:

```bash
docker compose up --build
```

- API: [http://localhost:8000](http://localhost:8000)  
- Docs: [http://localhost:8000/docs](http://localhost:8000/docs)  
- Qdrant dashboard (optional): [http://localhost:6333/dashboard](http://localhost:6333/dashboard)

Set a strong `SECRET_KEY` when not only testing locally:

```bash
set SECRET_KEY=your-secret   # Windows CMD
# or
$env:SECRET_KEY="your-secret" # PowerShell
docker compose up --build
```

Compose provisions PostgreSQL, Qdrant, persistent volumes for the DB, vectors, uploads, and Hugging Face model cache.

## Run locally (without Docker)

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Start PostgreSQL and Qdrant, or point env vars at your instances.

3. Copy `.env` from your own template and set at least `DATABASE_URL`, `SECRET_KEY`, and `QDRANT_URL` (see configuration below).

4. Start the app:

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

First RAG use may download embedding and reranker models (see `app/core/config.py` defaults).

## Configuration

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | JWT signing key |
| `ACCESS_TOKEN_EXPIRE_HOURS` | Token lifetime (default: 2) |
| `QDRANT_URL` | Qdrant HTTP URL |
| `QDRANT_COLLECTION` | Collection name for vectors |
| `EMBEDDING_MODEL` | Hugging Face embedding model id |
| `RERANKER_MODEL` | Cross-encoder model id |
| `UPLOAD_DIR` | Directory for uploaded files |

## API overview

| Area | Prefix | Notes |
|------|--------|--------|
| Auth | `/auth` | Register, login (JWT) |
| Users / Roles | `/users`, `/roles` | User and role management |
| Documents | `/documents` | Upload and search metadata (PDF/DOCX supported) |
| RAG | `/rag` | Index documents, semantic search, context chunks |

All protected routes expect `Authorization: Bearer <token>` from `/auth/login`.

## Project layout

```
app/
  main.py          # FastAPI app + routers
  api/             # Route handlers
  core/            # Config, DB, security
  models/          # SQLAlchemy models
  rag/             # Chunking, embeddings, Qdrant, reranking
  schemas/         # Pydantic models
  services/        # Auth logic
  utils/           # Dependencies, role based system
```
