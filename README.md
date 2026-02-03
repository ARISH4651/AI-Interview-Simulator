# 🎯 AI Interview Simulator

An intelligent interview practice platform powered by AI that helps candidates prepare for technical interviews with real-time feedback and evaluation.

## ✨ Features

- **🔐 JWT Authentication** - Secure user registration and login
- **📄 Resume Upload** - Upload and parse PDF/TXT resumes
- **🤖 AI-Powered Questions** - Generate contextual interview questions
- **📊 Real-time Evaluation** - Get instant feedback on your answers
- **📈 Performance Analytics** - Track your progress with detailed scoring
- **🎯 Multiple Interview Types** - Technical, behavioral, and more
- **🗄️ Vector Search** - ChromaDB for intelligent question matching

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLite + aiosqlite** - Async database
- **ChromaDB** - Vector database for embeddings
- **Sentence Transformers** - Local embedding model
- **JWT + bcrypt** - Authentication & password hashing
- **Google Gemini** - LLM for question generation (15 RPM free)
- **Groq Llama 3** - Backup LLM with 30 RPM free tier

### Database Schema
- Users, Resumes, Interviews
- Question Bank with embeddings
- Analytics and rate limiting

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Git

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd AI\ Interview/backend
```

2. **Create virtual environment**
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source venv/bin/activate      # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
copy .env.example .env
```

Edit `.env` and add your API keys:
- Get Gemini API key: https://makersuite.google.com/app/apikey
- Get Groq API key: https://console.groq.com/keys

5. **Run the server**
```bash
uvicorn app.main:app --reload --port 8000
```

6. **Access the API**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📖 API Documentation

### Authentication Endpoints

#### POST `/auth/register`
Register a new user
```json
{
  "email": "user@example.com",
  "password": "password123",
  "display_name": "John Doe"
}
```

#### POST `/auth/login`
Login and get JWT token
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

### Interview Flow

1. **Upload Resume** - `POST /interviews/upload-resume`
2. **Create Session** - `POST /interviews/sessions`
3. **Start Interview** - `POST /interviews/sessions/{id}/start`
4. **Submit Answer** - `POST /interviews/sessions/{id}/questions/{qid}/answer`
5. **End Session** - `POST /interviews/sessions/{id}/end`

Full API docs available at `/docs` when server is running.

## 📁 Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── endpoints/
│   │       ├── auth.py           # Authentication endpoints
│   │       ├── interviews.py     # Interview flow endpoints
│   │       └── analytics.py      # Analytics endpoints
│   ├── core/
│   │   ├── config.py            # Configuration settings
│   │   ├── database.py          # Database connection
│   │   ├── models.py            # SQLAlchemy models
│   │   └── firebase_config.py   # (Deprecated)
│   ├── schemas/
│   │   └── schemas.py           # Pydantic models
│   ├── services/
│   │   ├── interview_engine.py  # Core interview logic
│   │   ├── llm/                # LLM integration
│   │   │   ├── gemini_client.py
│   │   │   ├── groq_client.py
│   │   │   ├── llm_router.py
│   │   │   └── rate_limiter.py
│   │   ├── rag/                # Vector database
│   │   │   ├── chroma_store.py
│   │   │   └── pgvector_store.py  # (Deprecated)
│   │   ├── cache/              # Caching layer
│   │   │   └── redis_service.py   # (Deprecated)
│   │   └── storage/
│   │       └── s3_service.py      # (Deprecated)
│   └── main.py                 # FastAPI app entry point
├── alembic/                    # Database migrations
├── scripts/                    # Utility scripts
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
└── README.md                 # This file
```

## 🔒 Security

- Passwords hashed with bcrypt
- JWT tokens with 30-minute expiry
- Secure HTTP-only authentication
- CORS configured for allowed origins

**⚠️ Important**: Change `SECRET_KEY` in production!

## 🧪 Development

### Run tests
```bash
pytest
```

### Code formatting
```bash
black app/
isort app/
```

### Type checking
```bash
mypy app/
```

## 🐳 Docker (Optional)

```bash
docker build -t ai-interview-backend .
docker run -p 8000:8000 ai-interview-backend
```

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## 📧 Contact

For questions or support, open an issue on GitHub.

---

Built with ❤️ using FastAPI and AI
