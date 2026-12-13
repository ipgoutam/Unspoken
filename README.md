# Unspoken

**Two players. Different perspectives. A better understanding of each other.**

Unspoken is a multiplayer social game platform with 30 friendship-focused games supporting **Same Device** and **Online** play.

## Tech Stack
- **Frontend:** React, Vite, React Router, Lucide React, Motion, Vitest, React Testing Library
- **Backend:** Python 3.12, FastAPI, Pydantic, Async SQLAlchemy 2.0, PostgreSQL, Alembic, Pytest, HTTPX
- **Infrastructure:** Docker & Docker Compose

## Quick Start (Local)

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Docker Compose
```bash
cp .env.example .env
docker compose up --build
```
