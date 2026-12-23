# OpenLingo School — Duolingo-Style Parent & Student Learning Portal

An open-source, self-hostable full-stack learning portal built with **Next.js (App Router, TypeScript, Tailwind CSS, TanStack Query)**, **FastAPI (Python 3, Pydantic, Async SQLAlchemy, Alembic)**, and **PostgreSQL**.

Parents upload school textbooks, syllabi, term dates, and milestones to generate structured subjects, chapters, topics, and practice questions; curate and approve/swap video resources (such as Mathantics for math and beginner-friendly concept videos for other subjects); manage weekly study pacing; and track mastery without punitive pressure. Students follow a visual skill path with bite-sized multi-modal lessons, spaced-repetition reviews, XP, streaks with streak savers, milestone badges, parent-defined rewards, and opt-in weekly/mastery leagues.

## Quick Start (Docker Compose)

```bash
docker compose up --build
```

- **Frontend:** http://localhost:3000
- **Backend API & OpenAPI Docs:** http://localhost:8000/docs
- **PostgreSQL:** `localhost:5432` (`openlingo` / `openlingo` / `openlingo_db`)

## Local Development Without Docker

### 1. Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="postgresql+asyncpg://openlingo:openlingo@localhost:5432/openlingo_db"
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

### 2. Frontend
```bash
cd frontend
npm install
export NEXT_PUBLIC_API_URL="http://localhost:8000/api/v1"
npm run dev
```

## Key Features & Architecture

- **Clean Service Layers (`backend/app/services/`):**
  - `curriculum_parser.py`: Extracts chapters, topics, learning objectives, and initial practice checks from uploaded syllabus/textbook content (with PDF text support via `pypdf` and fallback structured parsing).
  - `video_curator.py`: Suggests candidate videos (prioritizing Mathantics for math and accessible concept channels for science/humanities), supports approval, URL/ID swap, start/end timestamps, and broken-link flagging.
  - `scheduler.py`: Maps topics, review nodes, and buffer days into weekly study plans based on daily minute budgets and subject priorities.
- **Role-Based Access & Ownership Checks:** Endpoints enforce `parent` vs. `student` roles and family/ownership checks.
- **Seed Data:** Includes seeded Parent (`parent@openlingo.local`) and Student (`leo@openlingo.local`) accounts, Mathematics & Biology subjects, chapters, topics, video resources (including `pending_review`, `approved`, `swapped`, and `broken` examples), a charted weekly plan, mastery states, gamification profile, and rewards.
