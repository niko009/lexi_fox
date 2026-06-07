---
title: Project Structure
status: active
updated: 2026-06-02
---

# Project Structure

## Purpose
This document defines the **technical repository structure** for LexiFox MVP 0.1.

The goal is not to design an ideal platform. The goal is to make the project:
- fast to start
- easy for one developer to navigate
- aligned with the current MVP 0.1 scope

## Core Principles
- One repo
- One frontend app
- One backend app
- One PostgreSQL database
- No microservices
- No admin/billing/social sub-apps
- No extra runtimes unless they are necessary for local development

## Repository Layout
```text
lexifox/
  apps/
    web/
      public/
      src/
        app/
        pages/
        features/
          auth/
          profile/
          lesson/
          dialogue/
          progress/
        shared/
          api/
          telegram/
          ui/
          utils/
        main.tsx
      index.html
      package.json
      tsconfig.json
      vite.config.ts

    api/
      app/
        main.py
        core/
          config.py
          db.py
          security.py
          deps.py
        models/
        schemas/
        services/
        modules/
          auth/
          profiles/
          lessons/
          speech/
          ai/
          vocabulary/
          progress/
          goals/
        templates/
          lessons/
            beginner/
            elementary/
            intermediate/
        static/
      alembic/
      alembic.ini
      requirements.txt
      pyproject.toml

  infra/
    docker/
      postgres/

  docs/
    ...

  docker-compose.yml
  .env.example
  .gitignore
  README.md
```

## Why This Structure
### `apps/web`
Contains the Telegram Mini App only:
- React
- TypeScript
- Vite
- one SPA

No separate mobile, desktop, admin, parent, or teacher apps.

### `apps/api`
Contains the FastAPI monolith only:
- REST API
- business logic
- integrations with LLM/TTS/STT
- DB access
- lesson template loading

### `infra/`
Contains only the minimum local infrastructure support.

For MVP 0.1 this means local Docker support for PostgreSQL and basic runtime composition through `docker-compose.yml`.

## Backend Internal Organization
This is **module organization inside one monolith**, not service separation.

### `app/core`
Shared application-level pieces:
- config
- environment loading
- database session setup
- dependency wiring
- security helpers

### `app/models`
SQLAlchemy ORM models.

### `app/schemas`
Pydantic request/response schemas.

### `app/services`
Pure orchestration logic and helpers that do not belong to one route file.

Examples:
- XP calculation
- level progression helpers
- achievement unlock calculation
- lesson assembly helper

### `app/modules`
Route-level feature modules:
- `auth`
- `profiles`
- `lessons`
- `speech`
- `ai`
- `vocabulary`
- `progress`
- `goals`

Each module should stay compact and include only what is needed for MVP 0.1.

## Frontend Internal Organization
### `src/pages`
Top-level screens:
- `welcome`
- `profile-setup`
- `home`
- `lesson`
- `progress`

### `src/features`
Feature-specific UI and hooks:
- `auth`
- `profile`
- `lesson`
- `dialogue`
- `progress`

### `src/shared`
Reusable pieces only:
- API client
- Telegram Mini App wrapper
- UI primitives
- generic utils

## Lesson Templates Storage
Lesson templates must live inside backend code/JSON, not in a CMS.

Recommended path:
```text
apps/api/app/templates/lessons/
```

Suggested structure:
```text
beginner/
elementary/
intermediate/
```

Templates should be simple JSON files grouped by level and optionally by topic.

## Integrations Boundary
TTS, STT, and LLM must be called **only from backend**.

Frontend must never:
- call Gemini directly
- call OpenRouter directly
- call Whisper directly
- call `edge-tts` directly

Frontend only calls `/api/...`.

## File and Folder Naming Conventions
### General
- Use lowercase folder names
- Use snake_case for Python files
- Use kebab-case or concise lowercase names for frontend page folders
- Keep filenames short and explicit

### Backend
- models: `user.py`, `daily_lesson.py`
- schemas: `profile.py`, `progress.py`
- services: `xp_service.py`, `lesson_builder.py`
- module routers: `router.py`

### Frontend
- React components: `PascalCase.tsx`
- hooks: `useSomething.ts`
- shared utilities: `camelCase.ts`

## Environment Files and Secrets
### Root
Use `.env.example` in repo root to document required variables.

### Local development
- `apps/api/.env`
- `apps/web/.env.local`

### Secrets policy
- Never commit real secrets
- API keys stay backend-only
- Frontend gets only safe public base URLs and Telegram-related public values if needed

## Expected Environment Variables
### Backend
- `DATABASE_URL`
- `TELEGRAM_BOT_TOKEN` or validation secret path chosen by implementation
- `GEMINI_API_KEY`
- `OPENROUTER_API_KEY`
- `WHISPER_API_KEY` if Whisper API is external
- `APP_ENV`
- `API_BASE_URL`

### Frontend
- `VITE_API_BASE_URL`

## Local Development Commands
### Root
```bash
docker compose up -d
```

### Frontend
```bash
cd apps/web
npm install
npm run dev
npm run build
```

### Backend
```bash
cd apps/api
python -m venv .venv
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Migration Commands
```bash
cd apps/api
alembic revision --autogenerate -m "message"
alembic upgrade head
alembic downgrade -1
```

## Deploy Commands and Targets
### Frontend
- Build from `apps/web`
- Deploy to Vercel

### Backend
- Run from `apps/api`
- Deploy to Render

### Database
- Use Supabase PostgreSQL for deployed environment

## Explicit Non-Goals
Do not create:
- `apps/admin`
- `apps/teacher`
- `apps/parent`
- `services/`
- `packages/` unless absolutely needed later
- separate infra for queues, websocket servers, or workers

## Definition Of Good Structure
The structure is correct if:
- a single developer can find any part in under a minute
- the backend remains a single deployable unit
- lesson templates are easy to edit
- migrations, API, frontend, and env files are all in predictable places

