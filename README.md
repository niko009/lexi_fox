# LexiFox

Technical monorepo for LexiFox MVP 0.1.

## Scope
- Telegram Mini App frontend
- FastAPI backend monolith
- PostgreSQL database
- documentation in `docs/`

## Repo Areas
- `apps/web` - Vite + React + TypeScript Mini App
- `apps/api` - FastAPI backend monolith
- `infra` - local Docker/Postgres support
- `docs` - product and technical documentation

## Current State
- backend MVP flow is implemented through `Task 021`
- frontend onboarding, lesson flow, lesson summary, and fallback handling are implemented through `Task 025`
- `Task 026` deploy prep is documented here

## Local Development

### Quick control scripts
```powershell
.\scripts\start.ps1
.\scripts\status.ps1
.\scripts\stop.ps1
```

Or use the unified controller:
```powershell
.\scripts\system.ps1 start
.\scripts\system.ps1 status
.\scripts\system.ps1 stop
.\scripts\system.ps1 restart
```

What these scripts manage:
- `postgres` via `docker-compose`
- backend `uvicorn` process on `127.0.0.1:8000`
- frontend `vite` dev server on `127.0.0.1:5173`

Runtime files:
- PIDs: `runtime/api.pid`, `runtime/web.pid`
- logs: `runtime/logs/`

### 1. Start PostgreSQL
```powershell
docker-compose up -d
```

Local DB endpoint:
- host: `localhost`
- port: `15432`
- database: `lexifox`
- user: `lexifox`
- password: `lexifox`

### 2. Backend setup
```powershell
cd apps/api
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Backend local URL:
- `http://127.0.0.1:8000`

### 3. Frontend setup
```powershell
cd apps/web
npm install
npm run dev
```

Frontend local URL:
- `http://127.0.0.1:5173`

### 4. Local env
Copy `.env.example` into real env files before running:
- backend: `apps/api/.env`
- frontend: `apps/web/.env`

Minimum backend env:
- `DATABASE_URL`
- `TELEGRAM_BOT_TOKEN`
- `APP_ENV`

Optional provider env:
- `GEMINI_API_KEY`
- `OPENROUTER_API_KEY`
- `ZAI_API_KEY`
- `WHISPER_API_KEY`

Minimum frontend env:
- `VITE_API_BASE_URL`

## Build Commands

### Frontend build
```powershell
cd apps/web
npm run build
```

### Backend smoke start
```powershell
cd apps/api
uvicorn app.main:app
```

### Database migration
```powershell
cd apps/api
alembic upgrade head
```

## Deploy Checklist

### Supabase
1. Create a PostgreSQL project.
2. Copy the pooled or direct connection string into backend `DATABASE_URL`.
3. Ensure the database is reachable from Render.
4. Run `alembic upgrade head` against Supabase before first real user session.

### Render
Use one web service for the backend.

Build command:
```text
pip install -r requirements.txt
```

Start command:
```text
alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Working directory:
```text
apps/api
```

Required backend env on Render:
- `DATABASE_URL`
- `TELEGRAM_BOT_TOKEN`
- `APP_ENV=production`
- one LLM provider key:
  - `GEMINI_API_KEY`, or
  - `OPENROUTER_API_KEY`
  - `ZAI_API_KEY`
- optional STT provider key:
  - `WHISPER_API_KEY`

Notes:
- backend remains a single monolith
- no worker, no queue, no second API service
- Render owns all provider-to-backend calls

### Vercel
Use one frontend project pointing to `apps/web`.

Framework preset:
- `Vite`

Build command:
```text
npm run build
```

Output directory:
```text
dist
```

Required frontend env on Vercel:
- `VITE_API_BASE_URL=https://<your-render-service-domain>/api`

Notes:
- frontend must call backend only through `VITE_API_BASE_URL`
- Telegram production session must open the deployed Vercel Mini App URL

## First Deploy Order
1. Create Supabase database and save `DATABASE_URL`.
2. Deploy backend to Render with env vars.
3. Run backend migrations with `alembic upgrade head`.
4. Verify `GET /health` and `GET /api/health`.
5. Deploy frontend to Vercel with `VITE_API_BASE_URL` pointing to Render.
6. Open the deployed Mini App and verify:
   - onboarding
   - lesson of the day
   - TTS
   - STT
   - AI dialogue
   - lesson completion
   - progress summary

## Rollback Notes
- if a frontend deploy fails, redeploy the previous Vercel build
- if a backend deploy fails before migrations run, fix Render config and redeploy
- if a migration fails, stop and fix the migration before exposing the app to users

## References
- `docs/PROJECT_STRUCTURE.md`
- `docs/DATABASE_SCHEMA.sql`
- `docs/IMPLEMENTATION_PLAN.md`
