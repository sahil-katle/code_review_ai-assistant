# AI Code Review Assistant (FastAPI)

An **LLM-augmented code review service** that:
- Analyzes uploaded source code archives (zip) or raw files.
- Runs **static analysis (ruff + custom heuristics)**.
- Optionally calls an **LLM** for human-like review suggestions (if `OPENAI_API_KEY` is provided).
- Stores results in **SQLite** and exposes them via REST APIs.
- Optional GitHub integration (webhook) to review Pull Requests if `GITHUB_TOKEN` is set.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# Copy and edit environment
cp .env.example .env

# Run dev server
uvicorn app.main:app --reload
```

Open API docs: http://127.0.0.1:8000/docs

## Environment

Create a `.env` file:
```
OPENAI_API_KEY=            # optional (enables LLM summaries)
MODEL_NAME=gpt-4o-mini     # optional (used if OPENAI_API_KEY is set)
DATABASE_URL=sqlite:///./review.db
GITHUB_TOKEN=              # optional for PR review
```

## API Overview

- `POST /reviews/upload` — upload a zip of a repo (or multiple files) to analyze
- `GET  /reviews/{review_id}` — fetch a review summary + findings
- `GET  /reviews/{review_id}/findings` — list all findings
- `POST /github/webhook` — (optional) GitHub webhook for PR events

## What it Does

- **Static checks** via `ruff` and some custom heuristics (e.g., missing docstrings, overly long functions, giant files).
- **Security and quality hints** (basic) e.g., plaintext secrets, weak exception handling.
- **LLM review** (optional) to generate natural-language suggestions and a concise summary.

## Tech

- FastAPI, Pydantic, SQLAlchemy (SQLite)
- Ruff for linting
- Optional OpenAI LLM summary
- Dockerfile provided for deployment

## Example cURL

```bash
curl -X POST "http://127.0.0.1:8000/reviews/upload" \
  -F "archive=@/path/to/your/repo.zip"
```

## Testing

```bash
pytest -q
```
