# Database Migration Setup

This directory contains Alembic migrations for the AI Interview database.

## Initial Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up PostgreSQL database and update `.env`:
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/ai_interview
```

3. Run initial migration:
```bash
alembic upgrade head
```

## Creating New Migrations

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description of changes"

# Create empty migration
alembic revision -m "description"
```

## Migration Commands

```bash
# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

## Important Notes

- The initial migration (001_initial.py) installs pgvector extension
- Vector embeddings use 384 dimensions for all-MiniLM-L6-v2 model
- HNSW index is created for fast similarity search
