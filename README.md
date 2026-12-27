# CareerPilot — Sprint 0

AI job-hunt autopilot. FastAPI backend + "Nothing style" Next.js frontend (black, white, orange accents, dotted separators, ultra-clean UI).

## Stack

- **Backend:** FastAPI, SQLModel (SQLite for Sprint 0), Pydantic v2
- **Frontend:** Next.js 14 (App Router), Tailwind CSS, TypeScript, Lucide icons
- **Theme:** Nothing-inspired — `#000000` background, `#ffffff` text, `#ff8c00` accent, dotted borders, card surfaces `#0a0a0a`

## Folder layout

```
careerpilot/
├── backend/        # FastAPI app
└── frontend/       # Next.js app
```

## Run it

### 1. Backend

```bash
# From the project root
python3 -m venv backend/.venv
source backend/.venv/bin/activate        # Windows: backend\.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Backend runs on `http://localhost:8000`.
- `GET /docs` — interactive API docs
- `POST /ingest` — seeds mock jobs (Greenhouse/Lever stubs ready to wire)
- `GET /jobs/matched` — jobs ranked vs your profile
- `GET /profile`, `PUT /profile` — your resume/preferences

### 2. Frontend

```bash
cd careerpilot/frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:3000`.

Open `http://localhost:3000` → Dashboard → save your profile → view matched jobs → `/jobs` feed.

## Sprint 0 scope (done)

- Job ingestion from mock data (swap in real Greenhouse/Lever/Workable APIs later)
- Deterministic match scoring (skills, roles, location/remote, salary)
- Dashboard: today's mission, top matches, profile editor
- Job Feed: ranked list, match pills, explanation tags, dotted Nothing-style cards
- Audit-friendly API structure ready for Playwright auto-apply + Gmail integration (Sprint 1+)

## Next steps (Sprint 1+)

- Playwright-assisted application filler with screenshot audit log
- Gmail/Outlook API integration + reply classification
- Daily digest email + capacity-based planner from your availability
- Safe auto-apply mode with daily caps and kill switch
- Eval suite: golden set of JDs to prove match quality
