---
title: Implementation Plan
status: active
updated: 2026-06-02
---

# Implementation Plan

## Working Rules
- Each task is intentionally small.
- Tasks should be executable one by one in Goal mode.
- No task may expand product scope beyond current MVP 0.1 docs.
- If something feels like `MVP 0.2` or `MVP 0.3`, it must not be implemented in these tasks.

## Task 001
### Task ID
`Task 001`

### Status
`completed`

### Title
Scaffold repo folders and root conventions

### Goal
Create the monorepo skeleton and root-level conventions for `apps/web`, `apps/api`, `docs`, and local infra.

### Inputs / Depends on
- `PROJECT_STRUCTURE.md`

### Deliverables
- repo folder skeleton
- root `README`
- root `.env.example`
- root `.gitignore`

### Acceptance criteria
- expected folders exist
- no extra apps/services are introduced
- structure matches `PROJECT_STRUCTURE.md`

## Task 002
### Task ID
`Task 002`

### Status
`completed`

### Title
Bootstrap Vite Mini App

### Goal
Create the Telegram Mini App frontend base using `Vite + React + TypeScript`.

### Inputs / Depends on
- `Task 001`

### Deliverables
- `apps/web` scaffold
- installable package manifest
- working dev entrypoint

### Acceptance criteria
- frontend runs locally
- React app builds successfully
- basic folder structure matches agreed layout

## Task 003
### Task ID
`Task 003`

### Status
`completed`

### Title
Bootstrap FastAPI app

### Goal
Create the backend monolith scaffold with `FastAPI`, app factory/entrypoint, and module layout.

### Inputs / Depends on
- `Task 001`

### Deliverables
- `apps/api` scaffold
- `app/main.py`
- `core`, `modules`, `models`, `schemas`, `services` folders

### Acceptance criteria
- backend starts locally
- health/basic route is reachable
- module layout matches `PROJECT_STRUCTURE.md`

## Task 004
### Task ID
`Task 004`

### Status
`completed`

### Title
Docker Compose local stack

### Goal
Set up reproducible local development with PostgreSQL and app-friendly defaults.

### Inputs / Depends on
- `Task 001`
- `Task 002`
- `Task 003`

### Deliverables
- `docker-compose.yml`
- local Postgres service
- documented ports and connection string

### Acceptance criteria
- local Postgres starts via Docker Compose
- backend can be pointed to the local DB

## Task 005
### Task ID
`Task 005`

### Status
`completed`

### Title
SQLAlchemy base, settings, DB session

### Goal
Set up backend configuration, DB engine, session management, and SQLAlchemy base model.

### Inputs / Depends on
- `Task 003`
- `Task 004`

### Deliverables
- config loader
- DB engine/session setup
- shared ORM base

### Acceptance criteria
- backend can connect to local Postgres
- session dependency is available for later modules

## Task 006
### Task ID
`Task 006`

### Status
`completed`

### Title
Alembic setup

### Goal
Prepare migration workflow compatible with SQLAlchemy models and MVP schema evolution.

### Inputs / Depends on
- `Task 005`

### Deliverables
- Alembic initialized
- env configured for project DB
- documented migration commands

### Acceptance criteria
- Alembic can run against local DB
- migration environment resolves the app metadata

## Task 007
### Task ID
`Task 007`

### Status
`completed`

### Title
Implement initial schema from `DATABASE_SCHEMA.sql`

### Goal
Create ORM models and the first migration aligned with the reference SQL schema.

### Inputs / Depends on
- `Task 005`
- `Task 006`
- `DATABASE_SCHEMA.sql`

### Deliverables
- SQLAlchemy models for all MVP tables
- initial Alembic migration

### Acceptance criteria
- schema matches MVP 0.1 entities
- tutor/admin/billing/social tables are absent
- migration applies cleanly to an empty DB

## Task 008
### Task ID
`Task 008`

### Status
`completed`

### Title
Telegram auth endpoint and initData validation

### Goal
Implement Telegram auth bootstrap flow for Mini App users.

### Inputs / Depends on
- `Task 003`
- `Task 007`

### Deliverables
- `/api/auth/telegram`
- Telegram initData validation
- user create/find logic

### Acceptance criteria
- valid Telegram payload creates or finds a user
- invalid payload is rejected

## Task 009
### Task ID
`Task 009`

### Status
`completed`

### Title
Profile CRUD

### Goal
Implement profile creation/update/read for `adult | child` and learning level selection.

### Inputs / Depends on
- `Task 007`
- `Task 008`

### Deliverables
- `GET /api/profile`
- `POST /api/profile`

### Acceptance criteria
- profile can be created once auth works
- profile stores type, display name, level, and progression fields

## Task 010
### Task ID
`Task 010`

### Status
`completed`

### Title
Lesson templates storage and loader

### Goal
Introduce static JSON lesson templates and a loader service by level/topic.

### Inputs / Depends on
- `Task 003`

### Deliverables
- template folder structure
- JSON template format
- backend loader utility

### Acceptance criteria
- backend can load templates by level
- no CMS or external content system is introduced

## Task 011
### Task ID
`Task 011`

### Status
`completed`

### Title
Daily lesson generation endpoint

### Goal
Implement `/api/lessons/today` using templates, problem words, and lightweight AI personalization hooks.

### Inputs / Depends on
- `Task 007`
- `Task 009`
- `Task 010`

### Deliverables
- daily lesson builder
- daily lesson persistence
- `GET /api/lessons/today`

### Acceptance criteria
- lesson is created on first request of the day
- repeated request returns the same lesson for the same date

## Task 012
### Task ID
`Task 012`

### Status
`completed`

### Title
TTS endpoint with `edge-tts`

### Goal
Add server-side TTS generation for lesson phrases and dialogue prompts.

### Inputs / Depends on
- `Task 003`

### Deliverables
- `/api/speech/tts`
- backend integration with `edge-tts`

### Acceptance criteria
- endpoint returns playable audio for input text
- frontend does not call TTS provider directly

## Task 013
### Task ID
`Task 013`

### Status
`completed`

### Title
STT endpoint with Whisper API

### Goal
Add speech-to-text backend integration as the primary STT path.

### Inputs / Depends on
- `Task 003`

### Deliverables
- `/api/speech/stt`
- Whisper API integration

### Acceptance criteria
- audio upload returns text and confidence
- fallback path can be added later without changing public contract

## Task 014
### Task ID
`Task 014`

### Status
`completed`

### Title
Speaking check endpoint

### Goal
Implement the main speaking flow contract on the backend.

### Inputs / Depends on
- `Task 007`
- `Task 011`
- `Task 013`

### Deliverables
- `/api/speaking/check`
- comparison of expected vs recognized text
- structured feedback response

### Acceptance criteria
- endpoint returns recognized text, score, feedback, and error tags
- speaking attempt is persisted

## Task 015
### Task ID
`Task 015`

### Status
`completed`

### Title
Vocabulary persistence

### Goal
Persist vocabulary exposure and track `new | learning | learned | problem`.

### Inputs / Depends on
- `Task 007`
- `Task 011`
- `Task 014`

### Deliverables
- vocabulary item read/write logic
- user vocabulary update logic

### Acceptance criteria
- new words can be stored
- problem words can be flagged and retrieved later

## Task 016
### Task ID
`Task 016`

### Status
`completed`

### Title
AI feedback integration

### Goal
Integrate LLM for short correction feedback and additional examples.

### Inputs / Depends on
- `Task 014`

### Deliverables
- LLM provider wrapper
- feedback generation flow
- fallback template feedback path

### Acceptance criteria
- LLM feedback improves correction output
- lesson completion does not block if LLM is unavailable

## Task 017
### Task ID
`Task 017`

### Status
`completed`

### Title
AI dialogue session flow

### Goal
Implement short 3–5 turn dialogue sessions with persistence.

### Inputs / Depends on
- `Task 007`
- `Task 013`
- `Task 016`

### Deliverables
- `/api/dialogue/start`
- `/api/dialogue/{session_id}/turn`
- dialogue session persistence

### Acceptance criteria
- dialogue can start and continue for several turns
- turns are stored in DB

## Task 018
### Task ID
`Task 018`

### Status
`completed`

### Title
Daily goal calculation

### Goal
Generate and track daily goals for words, speaking, and dialogues.

### Inputs / Depends on
- `Task 007`
- `Task 011`
- `Task 014`
- `Task 017`

### Deliverables
- daily goal creation logic
- `/api/goals/today`
- progress update logic

### Acceptance criteria
- goal exists per user per day
- progress updates as actions are completed

## Task 019
### Task ID
`Task 019`

### Status
`completed`

### Title
Progression and XP calculation

### Goal
Implement formal XP rules, level progression, and level-up calculation.

### Inputs / Depends on
- `Task 007`
- `Task 014`
- `Task 017`
- `Task 018`

### Deliverables
- XP calculation service
- level progression helper
- progress summary fields

### Acceptance criteria
- XP is granted only for real actions from MVP docs
- first day can realistically result in level-up

## Task 020
### Task ID
`Task 020`

### Status
`completed`

### Title
Achievements unlock logic

### Goal
Implement MVP achievements tracking and unlock evaluation.

### Inputs / Depends on
- `Task 007`
- `Task 019`

### Deliverables
- achievements seed mechanism
- unlock calculation logic
- recent achievements output

### Acceptance criteria
- `First Lesson` can unlock after first lesson completion
- progress towards future achievements is stored

## Task 021
### Task ID
`Task 021`

### Status
`completed`

### Title
Progress summary endpoint

### Goal
Expose a compact frontend-ready progress summary including XP, level, streak, daily goal status, and recent achievements.

### Inputs / Depends on
- `Task 018`
- `Task 019`
- `Task 020`

### Deliverables
- `GET /api/progress`
- `GET /api/achievements`

### Acceptance criteria
- frontend can render growth and motivation widgets from one small set of responses

## Task 022
### Task ID
`Task 022`

### Status
`completed`

### Title
Frontend onboarding flow

### Goal
Implement Mini App welcome, profile setup, and level selection flow.

### Inputs / Depends on
- `Task 002`
- `Task 008`
- `Task 009`

### Deliverables
- welcome screen
- profile setup screen
- level selection flow

### Acceptance criteria
- new user can complete onboarding and reach home/lesson screen

## Task 023
### Task ID
`Task 023`

### Status
`completed`

### Title
Frontend lesson flow

### Goal
Implement the core lesson UI for listening, speaking, vocabulary, and short dialogue.

### Inputs / Depends on
- `Task 011`
- `Task 012`
- `Task 014`
- `Task 017`

### Deliverables
- lesson screen
- speaking interaction UI
- dialogue interaction UI

### Acceptance criteria
- user can complete a lesson end to end in the Mini App

## Task 024
### Task ID
`Task 024`

### Status
`completed`

### Title
Frontend end-of-lesson summary

### Goal
Implement the motivation summary screen after lesson completion.

### Inputs / Depends on
- `Task 018`
- `Task 019`
- `Task 020`
- `Task 021`
- `Task 023`

### Deliverables
- end-of-lesson summary UI
- XP, level, streak, daily goal, achievements display

### Acceptance criteria
- after lesson completion user sees growth and motivation signals immediately

## Task 025
### Task ID
`Task 025`

### Status
`completed`

### Title
Fallback and error handling polish

### Goal
Add user-safe error behavior for TTS, STT, and LLM failures without expanding scope.

### Inputs / Depends on
- `Task 012`
- `Task 013`
- `Task 016`
- `Task 023`

### Deliverables
- retry states
- text fallbacks where already allowed by docs
- frontend error messaging polish

### Acceptance criteria
- lesson is not blocked by one failed voice/AI call
- user gets a clear next step on failures

## Task 026
### Task ID
`Task 026`

### Status
`completed`

### Title
Deploy prep for Vercel, Render, and Supabase

### Goal
Prepare the MVP for first deploy without adding platform features.

### Inputs / Depends on
- `Task 022`
- `Task 023`
- `Task 024`
- `Task 025`

### Deliverables
- deploy env var checklist
- build/start commands
- migration/deploy order notes

### Acceptance criteria
- one developer can deploy frontend, backend, and DB with the documented setup
