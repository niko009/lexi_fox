# Local PostgreSQL For LexiFox

## Service
- Docker service name: `postgres`
- Container name: `lexifox-postgres`
- Image: `postgres:16-alpine`

## Local Port
- `15432`

## Default Local Credentials
- database: `lexifox`
- user: `lexifox`
- password: `lexifox`

## Connection String
```text
postgresql://lexifox:lexifox@localhost:15432/lexifox
```

## Start
```bash
docker-compose up -d postgres
```

## Stop
```bash
docker-compose down
```

## Notes
- This is only for local MVP development.
- Host auth is intentionally `trust` for local Docker bootstrap only.
- Production DB remains Supabase PostgreSQL.
