# Study Pack Backend (FastAPI)

Minimal FastAPI backend for the Study Pack MVP.

Features:
- User registration and JWT authentication
- File upload (PDF / text)
- Text extraction and storage (SQLite via SQLModel)
- On-demand inference using Hugging Face transformers (summarization + question generation)

Quick start (macOS / zsh):

1. Create a virtualenv and activate it

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Start the app

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Notes:
- Transformer models will be downloaded on first run and require internet.
- For local dev we use SQLite; switch to PostgreSQL in production.
