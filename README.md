Model6.4Agent
================

Financial Analyst LLM agent (FastAPI backend + simple frontend) used for the GenAI training module.

Contents
- `Backend/` — FastAPI backend, agents, RAG, and data scripts
- `frontend/` — Minimal static UI for chat and index

Quickstart (local)

1. Create a Python 3.12 virtual environment and activate it:

```bash
cd Model6.4Agent/Backend
python3.12 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

3. Create and edit `.env` (copy from `.env.template` if present) and set:
- `OPENAI_API_KEY`
- `TAVILY_API_KEY`
- Optional: `DATA_DIR`, `VECTOR_DB_DIR`

```bash
cp .env.template .env
nano .env
```

4. Run the backend (development):

```bash
uvicorn entrypoints.app:app --reload --host 0.0.0.0 --port 8000
```

5. Visit the chat UI in a browser: `http://localhost:8000/chat`

Tests

```bash
# from Backend/
pytest -q
```

CI (GitHub Actions)

A minimal CI workflow is included in `.github/workflows/ci.yml` to run tests on push and pull requests.

Deployment

See `Backend/deploy/README.md` for deployment notes and a sample `systemd` service and nginx configuration.

License & Notes

This repository contains sample data and scripts for training/demo purposes. Do not commit secret keys or private data into the repository.
