# Alembic For LexiFox API

This folder stores database migration environment files for the FastAPI monolith.

## Local Commands
```bash
alembic current
alembic check
alembic revision --autogenerate -m "message"
alembic upgrade head
```

## Notes
- `sqlalchemy.url` is injected from `app.core.config.get_settings()`.
- SQLAlchemy models remain the source of truth after bootstrap.
- `docs/DATABASE_SCHEMA.sql` stays as the reference baseline, not the migration runner.
