# Quick Start Commands

## Installation
```powershell
# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.template .env

# Edit .env with your settings
code .env  # or notepad .env
```

## Database Setup
```powershell
# Initialize database
python scripts/init_db.py

# Or use Alembic
alembic upgrade head
```

## Development
```powershell
# Start dev server
python -m uvicorn app.main:app --reload

# Run development tools (interactive menu)
python scripts/dev_tools.py

# API Documentation
# http://localhost:8000/docs
```

## Common Tasks

### Start Services
```powershell
# Start PostgreSQL (if not running)
net start postgresql-x64-14  # Windows service name may vary

# Start Redis
redis-server

# Or check if already running
redis-cli ping  # Should return: PONG
```

### Database Migrations
```powershell
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# View history
alembic history
```

### Testing
```powershell
# Run tests (when implemented)
pytest

# With coverage
pytest --cov=app tests/
```

## Environment Variables

Minimum required in `.env`:
```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/ai_interview
REDIS_URL=redis://localhost:6379/0
GEMINI_API_KEY=your_key
GROQ_API_KEY=your_key
LOCAL_STORAGE_PATH=./storage
```

## Troubleshooting

### Database connection error
```powershell
# Check PostgreSQL is running
psql -U postgres -c "SELECT version();"

# Check database exists
psql -U postgres -l | findstr ai_interview
```

### Redis connection error
```powershell
# Start Redis if not running
redis-server

# Or start as Windows service
net start Redis
```

### Module import errors
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Storage directory errors
```powershell
# Create storage directories manually
mkdir storage\resumes
mkdir storage\audio
```

## API Endpoints

Key endpoints (full list at `/docs`):

- `GET /` - Health check
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/interviews/start` - Start interview
- `GET /api/analytics/user/{user_id}` - User analytics

## Development Workflow

1. Make code changes
2. Server auto-reloads (if using `--reload`)
3. Test at http://localhost:8000/docs
4. Create migration if models changed
5. Commit changes

## Production Checklist

- [ ] Update `ENVIRONMENT=production` in .env
- [ ] Set `DEBUG=false`
- [ ] Use strong database password
- [ ] Configure CORS origins properly
- [ ] Set up HTTPS
- [ ] Enable rate limiting
- [ ] Set up database backups
- [ ] Configure logging
- [ ] Use process manager (systemd/supervisord)
