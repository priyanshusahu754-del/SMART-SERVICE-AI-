# SmartService AI – Intelligent Customer Service Solution Selector

An enterprise SaaS platform that helps customer service managers classify incoming customer queries, determine whether each query should be handled by an **AI Chatbot**, **Rule-Based Automation**, or **Human Support**, generate style-adapted responses, and manage critical escalations.

## Architecture & Tech Stack

- **Frontend:** React.js, Vite, Tailwind CSS, Lucide React, Recharts
- **Backend:** Python, FastAPI, Pydantic v2, SQLAlchemy ORM
- **Database:** PostgreSQL (production) / SQLite (zero-config local default)
- **AI & Governance:** Google Gemini API (`GEMINI_API_KEY`) with automatic **Rule-Based Fallback Engine** and mandatory backend business-rule overrides for security, fraud, and payment disputes.

## Quick Start (Local Development)

### 1. Environment Configuration
Copy `.env.example` to `.env` in the project root (optional for local SQLite + Rule-Based Fallback; required if enabling PostgreSQL or Gemini API):

```bash
cp .env.example .env
```

To use PostgreSQL via Docker:
```bash
docker compose up -d
# Then set DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/smartservice_ai" in .env
```

### 2. Run the Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- Swagger API Docs: `http://127.0.0.1:8000/docs`
- On first startup, tables are created automatically and seeded with 16 industry scenarios and 12 clearly marked demo records (`is_demo=True`).

### 3. Run the Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests to `http://127.0.0.1:8000`.

## Running Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
