# AI Interview Simulator Backend

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Firebase project setup
- Google Gemini API key
- Groq API key

### Installation

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. Copy `.env.example` to `.env`:
```bash
copy .env.example .env  # Windows
cp .env.example .env    # Mac/Linux
```

2. Fill in your API keys in `.env`:
```env
GEMINI_API_KEY=your_gemini_key_here
GROQ_API_KEY=your_groq_key_here
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_PRIVATE_KEY_PATH=./firebase-service-account.json
```

3. Download Firebase service account JSON:
   - Go to Firebase Console > Project Settings > Service Accounts
   - Click "Generate New Private Key"
   - Save as `firebase-service-account.json` in backend folder

### Run Development Server

```bash
# From backend folder
uvicorn app.main:app --reload --port 8000
```

Server will start at: `http://localhost:8000`
API docs: `http://localhost:8000/docs`

## 📁 Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── endpoints/
│   │       ├── auth.py         # Authentication
│   │       ├── interviews.py   # Interview sessions
│   │       └── analytics.py    # Stats & health
│   ├── core/
│   │   ├── config.py           # Settings
│   │   └── firebase_config.py  # Firebase init
│   ├── services/
│   │   ├── rag/
│   │   │   └── chroma_store.py # Vector DB
│   │   ├── llm/
│   │   │   ├── gemini_client.py
│   │   │   ├── groq_client.py
│   │   │   ├── rate_limiter.py
│   │   │   └── llm_router.py   # Smart routing
│   │   └── interview_engine.py # Core logic
│   ├── schemas/
│   │   └── schemas.py          # Pydantic models
│   └── main.py                 # FastAPI app
├── chroma_db/                  # Local vector store
├── requirements.txt
├── .env.example
└── README.md
```

## 🔥 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/verify-token` - Verify Firebase token

### Interviews
- `POST /interviews/upload-resume` - Upload resume
- `POST /interviews/sessions` - Create interview session
- `GET /interviews/sessions` - List user sessions
- `GET /interviews/sessions/{id}` - Get session details
- `POST /interviews/sessions/{id}/start` - Start interview
- `POST /interviews/sessions/{id}/questions/{qid}/answer` - Submit answer
- `POST /interviews/sessions/{id}/followup/{qid}` - Get follow-up question
- `POST /interviews/sessions/{id}/end` - End session

### Analytics
- `GET /analytics/rate-limits` - Check API limits
- `GET /analytics/user-stats` - User statistics
- `GET /analytics/health` - Health check

## 🧪 Testing

```bash
# Interactive API docs
# Open browser: http://localhost:8000/docs

# Test health endpoint
curl http://localhost:8000/analytics/health

# Test rate limits
curl http://localhost:8000/analytics/rate-limits
```

## 🔑 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | Yes |
| `GROQ_API_KEY` | Groq API key | Yes |
| `FIREBASE_PROJECT_ID` | Firebase project ID | Yes |
| `FIREBASE_PRIVATE_KEY_PATH` | Path to service account JSON | Yes |
| `CHROMA_DB_PATH` | ChromaDB storage path | No (default: ./chroma_db) |
| `DEBUG` | Debug mode | No (default: True) |

## 💡 Key Features

### RAG-Enhanced Intelligence
- Resume embeddings stored in ChromaDB
- Semantic search for similar questions
- Context-aware question generation

### Smart LLM Routing
- Automatic failover between Gemini & Groq
- Rate limit tracking (15 RPM Gemini, 30 RPM Groq)
- Optimal provider selection

### Multi-Dimensional Evaluation
- Content accuracy
- Reasoning quality
- Communication clarity
- Completeness
- Semantic similarity to ideal answers

### Firebase Integration
- Authentication (no custom implementation needed)
- Firestore for session data
- Storage for resume files

## 🆓 Free Tier Limits

- **Gemini**: 15 requests/minute
- **Groq**: 30 requests/minute
- **Firebase Firestore**: 50K reads/day
- **Firebase Storage**: 5GB, 1GB downloads/day
- **ChromaDB**: Unlimited (local)

## 🐛 Troubleshooting

### Firebase Error
```bash
# Check service account file exists
ls firebase-service-account.json

# Verify Firebase project ID in .env
```

### API Key Errors
```bash
# Test Gemini key
curl https://generativelanguage.googleapis.com/v1/models?key=YOUR_KEY

# Test Groq key
curl https://api.groq.com/openai/v1/models \
  -H "Authorization: Bearer YOUR_KEY"
```

### ChromaDB Issues
```bash
# Delete and recreate
rm -rf chroma_db
# Restart server to regenerate
```

## 📝 Notes

- First run will download embedding model (~80MB)
- ChromaDB creates persistent storage automatically
- Rate limiter resets every 60 seconds
- Session data persists in Firebase

## 🚀 Deployment

See deployment guides:
- Render: `render.yaml` (free tier)
- Railway: Connect GitHub repo
- Fly.io: `fly.toml` configuration

---

**Ready to build! 🎉**
