# 🆓 Complete FREE Tier Setup Guide - $0 Cost

## 🎯 Goal: Build AI Interview Simulator with ZERO cost

---

## 📋 Prerequisites Checklist

- [ ] Gmail account (for Firebase & Gemini)
- [ ] GitHub account (for deployment)
- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] VS Code (or any IDE)
- [ ] Git installed

---

## 🔑 Step 1: Get FREE API Keys

### 1.1 Google Gemini API (FREE)
```
1. Go to: https://makersuite.google.com/app/apikey
2. Click "Get API Key"
3. Select project or create new
4. Copy API key

FREE TIER:
- 15 requests per minute
- 1,500 requests per day
- 1 million tokens per day
```

### 1.2 Groq API (FREE - Fastest LLM!)
```
1. Go to: https://console.groq.com
2. Sign up with Google
3. Navigate to API Keys
4. Create new API key

FREE TIER:
- 30 requests per minute
- 14,400 requests per day
- Llama 3 70B model
```

### 1.3 Firebase Setup (FREE)
```
1. Go to: https://console.firebase.google.com
2. Click "Create Project"
3. Project name: "ai-interview-simulator"
4. Disable Google Analytics (optional)

Enable these services:
- Firebase Authentication (Email/Password + Google)
- Firestore Database (Start in test mode)
- Firebase Storage (Start in test mode)

5. Go to Project Settings > Service Accounts
6. Generate new private key (download JSON)
7. Go to Project Settings > General
8. Copy Firebase config for web app

FREE TIER:
- Authentication: Unlimited users
- Firestore: 1GB storage, 50K reads/day
- Storage: 5GB storage, 1GB downloads/day
```

---

## 🛠️ Step 2: Local Development Setup

### 2.1 Create Project Structure
```bash
mkdir ai-interview-simulator
cd ai-interview-simulator

# Create folders
mkdir backend frontend data
mkdir data/question_banks data/prompts
```

### 2.2 Backend Setup (Python)
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn python-dotenv
pip install langchain langchain-google-genai
pip install chromadb sentence-transformers
pip install firebase-admin
pip install openai-whisper  # For local speech-to-text
pip install PyPDF2 python-docx  # For resume parsing
pip install pydantic python-multipart

# Save dependencies
pip freeze > requirements.txt
```

### 2.3 Create `.env` file
```bash
# In backend folder
touch .env
```

Add this to `.env`:
```env
# Google Gemini
GEMINI_API_KEY=your_gemini_api_key_here

# Groq (alternative fast LLM)
GROQ_API_KEY=your_groq_api_key_here

# Firebase
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_PRIVATE_KEY_PATH=./firebase-service-account.json

# App Settings
ENVIRONMENT=development
DEBUG=True
CHROMA_DB_PATH=./chroma_db
```

### 2.4 Frontend Setup (React)
```bash
cd ../frontend

# Create Vite + React app
npm create vite@latest . -- --template react

# Install dependencies
npm install

# Install additional packages
npm install axios
npm install tailwindcss postcss autoprefixer
npm install firebase

# Initialize Tailwind
npx tailwindcss init -p

# Install ShadCN/UI (optional - EASY to use!)
npx shadcn-ui@latest init
```

---

## 🔥 Step 3: Firebase Configuration

### 3.1 Backend Firebase Setup (Python)
Create `backend/app/core/firebase_config.py`:
```python
import firebase_admin
from firebase_admin import credentials, firestore, storage, auth
import os

# Initialize Firebase Admin
cred = credentials.Certificate(
    os.getenv('FIREBASE_PRIVATE_KEY_PATH')
)
firebase_admin.initialize_app(cred, {
    'storageBucket': f"{os.getenv('FIREBASE_PROJECT_ID')}.appspot.com"
})

# Get Firestore client
db = firestore.client()

# Get Storage bucket
bucket = storage.bucket()
```

### 3.2 Frontend Firebase Setup (JavaScript)
Create `frontend/src/services/firebase.js`:
```javascript
import { initializeApp } from 'firebase/app';
import { getAuth } from 'firebase/auth';
import { getFirestore } from 'firebase/firestore';
import { getStorage } from 'firebase/storage';

const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "your-app-id"
};

const app = initializeApp(firebaseConfig);

export const auth = getAuth(app);
export const db = getFirestore(app);
export const storage = getStorage(app);
```

---

## 🧠 Step 4: Setup ChromaDB (FREE Vector Database)

Create `backend/app/services/rag/chroma_store.py`:
```python
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

class ChromaManager:
    def __init__(self, persist_directory="./chroma_db"):
        # Initialize ChromaDB with persistence
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Load embedding model (runs locally - FREE!)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Create collections
        self.resume_collection = self.client.get_or_create_collection(
            name="resumes"
        )
        self.question_collection = self.client.get_or_create_collection(
            name="questions"
        )
    
    def add_resume(self, user_id, resume_text):
        # Generate embedding locally
        embedding = self.embedding_model.encode(resume_text).tolist()
        
        # Store in ChromaDB
        self.resume_collection.add(
            ids=[user_id],
            embeddings=[embedding],
            documents=[resume_text],
            metadatas=[{"user_id": user_id}]
        )
    
    def retrieve_similar_questions(self, query, n_results=5):
        query_embedding = self.embedding_model.encode(query).tolist()
        
        results = self.question_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        return results
```

---

## 🤖 Step 5: Setup FREE LLM Integration

Create `backend/app/services/llm/gemini_client.py`:
```python
from langchain_google_genai import ChatGoogleGenerativeAI
import os

class GeminiClient:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",  # FREE tier
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.7
        )
    
    def generate_question(self, context, interview_type):
        prompt = f"""
        You are an expert interviewer. Generate a relevant {interview_type} 
        interview question based on this context:
        
        {context}
        
        Return only the question, nothing else.
        """
        
        response = self.llm.invoke(prompt)
        return response.content
    
    def evaluate_answer(self, question, answer):
        prompt = f"""
        Evaluate this interview answer:
        
        Question: {question}
        Answer: {answer}
        
        Provide:
        1. Score (0-100)
        2. Strengths (2-3 points)
        3. Areas for improvement (2-3 points)
        
        Format as JSON.
        """
        
        response = self.llm.invoke(prompt)
        return response.content
```

---

## 🚀 Step 6: FREE Deployment Options

### Option 1: Vercel (Frontend - Recommended)
```bash
# Install Vercel CLI
npm i -g vercel

# In frontend folder
cd frontend
vercel login
vercel

# Follow prompts
# FREE TIER: Unlimited bandwidth, auto SSL
```

### Option 2: Render (Backend - FREE 750hrs/month)
```
1. Go to: https://render.com
2. Sign up with GitHub
3. New > Web Service
4. Connect your GitHub repo
5. Build command: pip install -r requirements.txt
6. Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
7. Select "Free" plan
8. Add environment variables from .env

FREE TIER: 750 hours/month (enough for 24/7 low traffic)
```

### Option 3: Railway (Alternative Backend)
```
1. Go to: https://railway.app
2. Sign up with GitHub
3. New Project > Deploy from GitHub
4. Select your repo
5. Add environment variables

FREE TIER: $5 credit/month (enough for development)
```

---

## 📊 FREE Tier Monitoring

### Request Tracking
```python
# backend/app/core/rate_limiter.py
from collections import deque
from datetime import datetime, timedelta

class FreeTierManager:
    def __init__(self):
        self.gemini_calls = deque()  # Track last 60 seconds
        self.groq_calls = deque()
        
    def can_call_gemini(self):
        # Gemini: 15 RPM limit
        now = datetime.now()
        minute_ago = now - timedelta(seconds=60)
        
        # Remove old calls
        while self.gemini_calls and self.gemini_calls[0] < minute_ago:
            self.gemini_calls.popleft()
        
        return len(self.gemini_calls) < 15
    
    def get_best_llm(self):
        # Smart routing between free APIs
        if self.can_call_gemini():
            self.gemini_calls.append(datetime.now())
            return "gemini"
        else:
            self.groq_calls.append(datetime.now())
            return "groq"
```

---

## 🎓 Quick Start Commands

### Development
```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
uvicorn app.main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend
npm run dev
```

### Access
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## 💰 Cost Breakdown

| Service | Free Tier | Monthly Cost |
|---------|-----------|--------------|
| Google Gemini | 1.5M tokens/day | $0 |
| Groq API | 14.4K requests/day | $0 |
| Firebase Auth | Unlimited users | $0 |
| Firestore | 1GB, 50K reads/day | $0 |
| Firebase Storage | 5GB | $0 |
| ChromaDB | Unlimited (local) | $0 |
| Vercel | Unlimited | $0 |
| Render | 750 hrs/month | $0 |
| **TOTAL** | | **$0** ✅ |

---

## 🎯 What You Can Build for FREE

- 500-1000 active users/month
- 50-100 interview sessions/day
- 1000 resume uploads (5MB each)
- 2000-3000 AI evaluations/day
- Unlimited vector searches (local ChromaDB)
- 24/7 uptime (Render free tier)

---

## 🚨 When Free Tier Runs Out

**Firestore**: 50K reads/day exceeded
→ **Solution**: Use caching, batch reads

**Firebase Storage**: 1GB downloads/day exceeded
→ **Solution**: Compress audio, stream instead of download

**Gemini**: 15 RPM exceeded
→ **Solution**: Switch to Groq (30 RPM)

**Render**: App sleeps after 15 mins inactivity
→ **Solution**: Ping endpoint every 10 mins (free cron job)

---

## 📚 Essential Documentation

- [Gemini API Docs](https://ai.google.dev/docs)
- [Groq Documentation](https://console.groq.com/docs)
- [Firebase Docs](https://firebase.google.com/docs)
- [ChromaDB Guide](https://docs.trychroma.com/)
- [LangChain Docs](https://python.langchain.com/)
- [Vercel Deployment](https://vercel.com/docs)

---

## ✅ Setup Validation Checklist

- [ ] Gemini API key working (test with simple prompt)
- [ ] Groq API key working
- [ ] Firebase Auth working (create test user)
- [ ] Firestore read/write working
- [ ] Firebase Storage upload working
- [ ] ChromaDB storing embeddings
- [ ] Backend API running locally
- [ ] Frontend connecting to backend
- [ ] Can generate a question
- [ ] Can evaluate an answer

---

**🎉 You're now ready to build an AI Interview Simulator with $0 monthly cost!**
