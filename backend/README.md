# AI Interview Simulator - Backend Setup Guide

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **PostgreSQL 14+** (with pgvector extension)
- **Redis 7+**
- **Git**

### 1. Install PostgreSQL with pgvector

#### Windows:
```powershell
# Install PostgreSQL
winget install PostgreSQL.PostgreSQL

# Install pgvector (after PostgreSQL is running)
# Download from: https://github.com/pgvector/pgvector/releases
# Or use WSL and follow Linux instructions
```

#### Linux/macOS:
```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib  # Ubuntu/Debian
brew install postgresql@14                       # macOS

# Install pgvector
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

### 2. Install Redis

#### Windows:
```powershell
# Using Chocolatey
choco install redis-64

# Or download from: https://github.com/microsoftarchive/redis/releases
```

#### Linux/macOS:
```bash
sudo apt install redis-server  # Ubuntu/Debian
brew install redis             # macOS
```

### 3. Create Database

```bash
# Start PostgreSQL service
# Windows: Services app or `net start postgresql`
# Linux: sudo systemctl start postgresql
# macOS: brew services start postgresql

# Create database
psql -U postgres
CREATE DATABASE ai_interview;
\q
```

### 4. Clone and Setup Project

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 5. Configure Environment

```bash
# Copy template
cp .env.template .env

# Edit .env file with your settings
```

**Required configurations:**
```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:your_password@localhost:5432/ai_interview

# Redis
REDIS_URL=redis://localhost:6379/0

# Storage
LOCAL_STORAGE_PATH=./storage

# API Keys (Get free keys)
GEMINI_API_KEY=your_gemini_key  # https://makersuite.google.com/app/apikey
GROQ_API_KEY=your_groq_key      # https://console.groq.com/keys
```

### 6. Initialize Database

```bash
# Run initialization script
python scripts/init_db.py
```

This will:
- ✅ Install pgvector extension
- ✅ Create all database tables
- ✅ Add vector columns
- ✅ Create similarity search indexes

### 7. Start the Server

```bash
# Development mode (with auto-reload)
python -m uvicorn app.main:app --reload --port 8000

# Or directly
python app/main.py
```

Server will start at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

---

## 📦 Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── endpoints/        # API routes
│   │       ├── auth.py
│   │       ├── interviews.py
│   │       └── analytics.py
│   ├── core/
│   │   ├── config.py         # Settings
│   │   ├── database.py       # DB setup
│   │   ├── models.py         # SQLAlchemy models
│   │   └── firebase_config.py (deprecated)
│   ├── schemas/
│   │   └── schemas.py        # Pydantic models
│   ├── services/
│   │   ├── cache/
│   │   │   └── redis_service.py
│   │   ├── storage/
│   │   │   └── s3_service.py (local storage)
│   │   ├── rag/
│   │   │   ├── pgvector_store.py
│   │   │   └── chroma_store.py (deprecated)
│   │   ├── llm/
│   │   │   ├── gemini_client.py
│   │   │   ├── groq_client.py
│   │   │   └── llm_router.py
│   │   └── interview_engine.py
│   └── main.py              # FastAPI app
├── scripts/
│   └── init_db.py           # Database initialization
├── storage/                 # Local file storage
│   ├── resumes/
│   └── audio/
├── alembic/                 # Database migrations
├── requirements.txt
├── .env.template
└── README.md
```

---

## 🧪 Verify Installation

### 1. Check Services

```bash
# PostgreSQL
psql -U postgres -c "SELECT version();"

# Redis
redis-cli ping  # Should return: PONG

# pgvector
psql -U postgres -d ai_interview -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
```

### 2. Test API

```bash
# Health check
curl http://localhost:8000/

# API docs
open http://localhost:8000/docs  # macOS
start http://localhost:8000/docs # Windows
```

### 3. Test Database Connection

```bash
python -c "from app.core.database import engine; import asyncio; asyncio.run(engine.connect())"
```

---

## 🔧 Common Issues

### Issue: pgvector not found
```bash
# Solution: Reinstall pgvector
psql -U postgres -d ai_interview -c "CREATE EXTENSION vector;"
```

### Issue: Redis connection failed
```bash
# Windows: Start Redis
redis-server

# Linux: Start service
sudo systemctl start redis-server
```

### Issue: Database connection error
```bash
# Check PostgreSQL is running
# Windows: Services app
# Linux: sudo systemctl status postgresql
```

### Issue: Permission denied on storage
```bash
# Create directory manually
mkdir -p storage/resumes storage/audio
chmod 755 storage -R
```

---

## 📊 Database Migrations

### Create new migration
```bash
alembic revision --autogenerate -m "description"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback
```bash
alembic downgrade -1
```

---

## 🔑 Getting Free API Keys

### Google Gemini (15 RPM free)
1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Create API key
4. Add to `.env`: `GEMINI_API_KEY=your_key`

### Groq (30 RPM free)
1. Visit: https://console.groq.com/
2. Sign up for free account
3. Go to API Keys section
4. Create new key
5. Add to `.env`: `GROQ_API_KEY=your_key`

---

## 🚀 Running in Production

### 1. Using Docker (Recommended)

```dockerfile
# Coming soon: Dockerfile
```

### 2. Using Systemd (Linux)

```bash
# Create service file: /etc/systemd/system/ai-interview.service
[Unit]
Description=AI Interview Backend
After=network.target postgresql.service redis.service

[Service]
User=www-data
WorkingDirectory=/path/to/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable ai-interview
sudo systemctl start ai-interview
```

---

## 🔒 Security Checklist

- [ ] Change default database password
- [ ] Use environment variables (never commit `.env`)
- [ ] Enable CORS only for trusted origins
- [ ] Use HTTPS in production
- [ ] Implement rate limiting
- [ ] Regular database backups
- [ ] Keep dependencies updated

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL pgvector](https://github.com/pgvector/pgvector)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Redis Documentation](https://redis.io/docs/)
- [Google Gemini API](https://ai.google.dev/docs)
- [Groq API](https://console.groq.com/docs)

---

## 💬 Support

For issues or questions:
1. Check API docs: http://localhost:8000/docs
2. Review logs in terminal
3. Check database with: `psql -U postgres -d ai_interview`

---

## 🎯 Next Steps

1. ✅ Backend is ready
2. Set up frontend (see `/frontend/README.md`)
3. Test end-to-end workflow
4. Deploy to production
