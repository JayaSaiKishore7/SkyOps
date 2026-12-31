# SkyOps AI

A multi-agent airline assistant built with Python, FastAPI, LangGraph, RAG, PostgreSQL and Qdrant.

## Project Status

Phase 1: Airline Backend — database, EU261 rules and API in progress.

## Technology Stack

- Python, FastAPI, SQLAlchemy
- LangChain, LangGraph
- PostgreSQL, Qdrant
- Streamlit, Docker, Pytest

## Project Structure

- `apps/` — dashboard application (Streamlit, Phase 5)
- `src/` — core application code
- `database/` — database schema and seed data
- `data/` — documents and generated data
- `tests/` — automated tests and evaluations
- `scripts/` — utility scripts
- `docs/` — technical documentation

## Setup

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Run the API

Start PostgreSQL first (`docker compose up -d`), then from the project root:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn src.api.main:app --reload
```

Open the interactive docs at http://127.0.0.1:8000/docs and try
`GET /flights/{flight_number}/eligibility` with `AF7300`.

If port 8000 is already in use, add `--port 8001` and open http://127.0.0.1:8001/docs instead.

Run the tests (they use an in-memory SQLite database, not PostgreSQL):

```powershell
python -m pytest
```
