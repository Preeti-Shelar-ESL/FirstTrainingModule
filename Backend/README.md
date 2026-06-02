# Backend

Backend for the Financial Analyst Agent

## Overview

This backend is a FastAPI service for the Model6.4Agent financial analyst workload. It exposes a single query endpoint that forwards user prompts to a LangChain-powered ReAct agent.

## Files

- `entrypoints/app.py` — FastAPI application entrypoint.
- `src/config.py` — pydantic settings loader for environment variables.
- `src/database_queries.py` — SQLite helpers for client portfolios and market data.
- `src/rag.py` — RAG pipeline helpers for policy PDFs and FAISS retrieval.
- `src/agents.py` — agent initialization, tool registration, and invocation.
- `src/schemas.py` — request/response models.
- `.env.template` — required environment variables.

## Setup

1. Copy `.env.template` to `.env` and populate keys:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
DATA_DIR=./data
VECTOR_DB_DIR=./vector_db
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Generate sample data and policy documents:

```bash
python scripts/setup_sample_data.py
```

This creates:

- `data/meridian_wealth.db`
- `data/policy_documents/investment_policy.txt`
- `data/policy_documents/compliance_guidelines.txt`

If you want to use PDF policy documents instead, place them under `data/policy_documents/`.

## Run

```bash
uvicorn entrypoints.app:app --reload --host 0.0.0.0 --port 8000
```

## Frontend

Once the service is running, open:

```text
http://localhost:8000/
```

This page provides a Lab 6.4 UI for submitting prompts to the financial analyst agent and viewing the response and tools used.

## API

### POST `/query`

Request body:

```json
{
  "prompt": "Prepare a quarterly briefing for Client CLT-001...",
  "client_id": "CLT-001",
  "use_web_search": true
}
```

Response body:

```json
{
  "query": "...",
  "answer": "...",
  "tools_used": ["portfolio_lookup", "policy_retriever", "tavily_search"]
}
```
