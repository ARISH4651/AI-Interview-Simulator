# AI Interview Simulator

An AI-powered interview simulation platform that provides intelligent, context-aware interview practice using retrieval-augmented generation and large language models.

## Overview

This system simulates technical interviews by analyzing uploaded resumes, generating relevant questions, evaluating answers in real-time, and providing detailed performance feedback. It leverages vector databases for resume context retrieval and employs smart LLM routing to optimize API usage across free-tier services.

## Architecture

The backend implements a RAG-enhanced interview engine:

- FastAPI REST API with JWT authentication
- ChromaDB for vector-based resume embeddings
- Smart LLM routing between Google Gemini and Groq with rate limiting
- SQLite database for session and user data persistence
- Document processing pipeline for resume parsing

Key architectural decisions:

- Asynchronous database operations using SQLAlchemy with asyncio
- Vector similarity search for contextual question generation
- Rate-limited API calls with automatic fallback between LLM providers
- Local file storage for uploaded documents

## Features

- Resume upload and parsing (PDF, DOCX)
- Multiple interview types (technical, behavioral)
- Contextual question generation based on resume content
- Real-time answer evaluation with scoring
- Follow-up question generation based on user responses
- Session management and analytics
- Rate limit monitoring across LLM providers
- Health check and monitoring endpoints

## Tech Stack

**Backend Framework**
- FastAPI 0.109.0
- Uvicorn with ASGI server
- Pydantic for data validation

**Database & Storage**
- SQLAlchemy 2.0.25 with asyncpg
- SQLite (development) / PostgreSQL (production)
- Alembic for migrations
- ChromaDB for vector embeddings

**AI & Machine Learning**
- Google Generative AI (Gemini)
- Groq API
- LangChain for LLM orchestration
- Sentence Transformers for embeddings
- pgvector for similarity search

**Document Processing**
- PyPDF2 for PDF parsing
- python-docx for Word documents

## Installation

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 14+ with pgvector extension (for production)
- Redis 7+ (for production caching)

### Setup

Clone the repository and navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

```bash
cp .env.example .env
```

Edit `.env` with required API keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=sqlite+aiosqlite:///./ai_interview.db
SECRET_KEY=your-super-secret-key-change-this-in-production
CHROMA_DB_PATH=./chroma_db
```

For production with PostgreSQL:

```bash
# Initialize database with pgvector
python scripts/init_db.py

# Or use Alembic migrations
alembic upgrade head
```

## Usage

### Starting the Server

Development mode with auto-reload:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Or use the startup scripts:

```bash
# Windows
.\start.bat

# PowerShell
.\start.ps1

# Direct Python
python app/main.py
```

The server will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### API Endpoints

**Authentication**
- `POST /auth/register` - Register new user
- `POST /auth/verify-token` - Verify authentication token

**Interview Sessions**
- `POST /interviews/upload-resume` - Upload and parse resume
- `POST /interviews/sessions` - Create new interview session
- `GET /interviews/sessions` - List user sessions
- `GET /interviews/sessions/{session_id}` - Get session details
- `POST /interviews/sessions/{session_id}/start` - Start interview, receive first question
- `POST /interviews/sessions/{session_id}/questions/{question_id}/answer` - Submit answer
- `POST /interviews/sessions/{session_id}/followup/{question_id}` - Generate follow-up question
- `POST /interviews/sessions/{session_id}/end` - End session and get final report

**Analytics & Monitoring**
- `GET /analytics/health` - Service health check
- `GET /analytics/rate-limits` - Current API rate limit status
- `GET /analytics/user-stats` - User statistics

### Development Tools

Interactive menu for common tasks:

```bash
python scripts/dev_tools.py
```

Available commands:
- Start development server
- Initialize database
- Create and apply migrations
- Database reset and seeding
- Service health checks
- View logs

## Folder Structure

```
backend/
├── app/
│   ├── api/
│   │   └── endpoints/
│   │       ├── auth.py          # Authentication endpoints
│   │       ├── interviews.py    # Interview session management
│   │       └── analytics.py     # Monitoring and stats
│   ├── core/
│   │   ├── config.py            # Application settings
│   │   ├── database.py          # Database configuration
│   │   └── models.py            # SQLAlchemy models
│   ├── schemas/
│   │   └── schemas.py           # Pydantic request/response models
│   ├── services/
│   │   ├── interview_engine.py  # Core interview logic
│   │   ├── llm/
│   │   │   ├── gemini_client.py # Gemini API client
│   │   │   ├── groq_client.py   # Groq API client
│   │   │   ├── llm_router.py    # Smart LLM routing
│   │   │   └── rate_limiter.py  # Rate limiting
│   │   └── rag/
│   │       └── chroma_store.py  # Vector database manager
│   └── main.py                  # FastAPI application entry point
├── alembic/                     # Database migrations
├── scripts/
│   ├── init_db.py               # Database initialization
│   └── dev_tools.py             # Development utilities
├── chroma_db/                   # Local vector database
├── storage/                     # Uploaded files storage
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
└── README.md
```

