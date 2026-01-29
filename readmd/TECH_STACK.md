# AI Interview Simulator - Technical Architecture

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Layer                          │
│  React + Javascript + TailwindCSS + ShadCN/UI              │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                   API Gateway Layer                         │
│         FastAPI + WebSocket (Real-time Features)            │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Core Interview Engine (RAG-Based)              │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   LLM Core  │  │  Vector DB   │  │  Eval Engine │      │
│  │  (GPT-4o)   │  │  (Pinecone)  │  │  (Custom)    │      │
│  └─────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                   Data & Storage Layer                      │
│    PostgreSQL + Redis + S3 (Audio/Resume Storage)          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Technology Stack (Optimized for RAG & GenAI)

### **Frontend**
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **React 18** | UI Framework | Component reusability, rich ecosystem |
| **JavaScript (ES6+)** | Core Language | Fast development, no build complexity |
| **TailwindCSS** | Styling | Rapid UI development, consistent design |
| **ShadCN/UI** ⭐ | Component Library | **Copy-paste components (EASY!)** |
| **Context API** | State Management | Built-in React, no extra library |
| **Axios** | API Calls | Simple, promise-based HTTP client |
| **Vite** | Build Tool | Fast HMR, optimized builds |
| **Web Speech API** | Voice Input | Native browser support |
| **Socket.io Client** | Real-time Comm | Live interview simulation |

#### 💡 **What is ShadCN/UI? (Important!)** 
**TL;DR: It's NOT a traditional library - it's EASIER!**

- **Not an NPM package**: You don't install it like Material-UI or Ant Design
- **Copy-Paste Approach**: You literally copy component code into YOUR project
- **Full Control**: The code is yours to modify - no black box
- **Built on Radix UI**: Uses accessible primitives under the hood
- **Tailwind Native**: Styled with Tailwind classes you already know

**How it works:**
```bash
# Install once (CLI tool only)
npx shadcn-ui@latest init

# Then add components as needed
npx shadcn-ui@latest add button
npx shadcn-ui@latest add dialog
npx shadcn-ui@latest add card
```

**What you get:**
- A `components/ui/` folder with actual .jsx files
- Full source code visible and editable
- Pre-styled with Tailwind
- Accessibility built-in

**Difficulty Level: EASY** ✅
- If you know React → You can use ShadCN
- If you know Tailwind → You can customize it
- No new concepts to learn
- Just copy → use → customize

**Alternative (if you want simpler):**
- Plain Tailwind + Headless UI (even simpler)
- Or build custom components from scratch

**Recommendation: Use ShadCN/UI** - It saves 80% of time building buttons, forms, dialogs without locking you in.

### **Backend**
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Python 3.11+** | Core Language | Best AI/ML ecosystem |
| **FastAPI** | Web Framework | Async, fast, auto-docs |
| **Pydantic** | Data Validation | Type safety, serialization |
| **Celery** | Task Queue | Background job processing |
| **Redis** | Cache & Queue | Fast in-memory operations |
| **SQLAlchemy** | ORM | Database abstraction |
| **Alembic** | Migrations | Version control for DB |

### **GenAI & RAG Stack** ⭐ (100% FREE)
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Google Gemini 1.5 Flash** | Primary LLM | **FREE tier: 15 RPM**, fast, smart |
| **Groq API (Llama 3)** | Alternative LLM | **FREE tier: 30 RPM**, blazing fast |
| **LangChain** | LLM Framework | RAG orchestration, chains |
| **ChromaDB** | Vector Database | **FREE, local**, persistent storage |
| **Sentence Transformers** | Embeddings | Free, runs locally |
| **LlamaIndex** | Data Indexing | Resume/doc parsing & indexing |
| **Hugging Face** | OSS Models | All free, local inference |
| **Whisper (Local)** | Speech-to-Text | Free, runs locally (CPU/GPU) |
| **Web Speech API** | Browser STT | Built-in browser, 100% free |

### **Database & Storage** (100% FREE)
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Firebase Firestore** | Primary DB | **FREE tier: 1GB storage**, NoSQL, real-time |
| **Firebase Auth** | Authentication | Free unlimited users |
| **Firebase Storage** | File Storage | **FREE tier: 5GB**, perfect for audio/resumes |
| **ChromaDB** | Vector Store | **FREE, local**, persistent embeddings |
| **LocalStorage/IndexedDB** | Client Cache | Browser storage, 100% free |

### **DevOps & Infrastructure** (100% FREE)
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Local Development** | Dev Environment | No hosting costs during dev |
| **Vercel** | Frontend Hosting | **FREE tier: unlimited**, auto-deploy |
| **Render (Free Tier)** | Backend Hosting | **FREE tier: 750hrs/month** |
| **Railway (Free Tier)** | Alternative Hosting | **FREE tier: $5 credit/month** |
| **GitHub Actions** | CI/CD | **FREE: 2000 mins/month** |
| **Cloudflare** | CDN + SSL | **FREE tier: unlimited bandwidth** |

### **Testing**
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Pytest** | Backend Testing | Python standard |
| **Vitest** | Frontend Testing | Fast, Vite-native |
| **Playwright** | E2E Testing | Multi-browser support |

---

## 🧠 RAG Architecture Deep Dive

### **1. Document Ingestion Pipeline** (FREE)
```python
Resume/JD Upload → Store in Firebase Storage (FREE 5GB) 
→ Parse (LlamaIndex) → Chunk → Embed (Sentence-BERT, runs locally FREE) 
→ Store in ChromaDB (FREE, local) → Index for retrieval
```

**Components:**
- **Storage**: Firebase Storage (FREE tier: 5GB)
- **Parser**: PyPDF2, python-docx (FREE libraries)
- **Chunker**: LangChain RecursiveTextSplitter (FREE)
- **Embedder**: `all-MiniLM-L6-v2` (FREE, runs locally)
- **Vector Store**: ChromaDB (FREE, persistent local storage)

### **2. Question Generation Flow (RAG-Enhanced)** (FREE)
```python
User Profile + Interview Type → Retrieve relevant context (ChromaDB) 
→ Generate question (Gemini 1.5 Flash FREE API) 
→ Validate + Store (Firebase) → Present to user
```

**RAG Query Example:**
```
Query: "Generate a behavioral question for a software engineer with 
       3 years experience in Python and AWS"

Retrieved Context (from ChromaDB - FREE):
- User's resume: "Led migration to AWS Lambda"
- Similar profiles: Common weak areas
- Question bank: Highly rated behavioral questions

Generated Question (via Gemini FREE API): 
"Tell me about a time when you had to migrate a legacy system 
 to a cloud-based architecture. What challenges did you face?"
```

### **3. Answer Evaluation Engine (Multi-Stage)** (FREE)
```python
User Answer → Transcribe (Web Speech API/Whisper local - FREE) 
→ Embed answer (local model) → RAG: Retrieve ideal patterns (ChromaDB) 
→ Gemini Flash evaluation (FREE API) → Multi-dimensional scoring 
→ Feedback generation
```

**Evaluation Dimensions:**
1. **Content Accuracy** (0-100): Factual correctness
2. **Reasoning Quality** (0-100): Logical flow, depth
3. **Communication** (0-100): Clarity, structure, conciseness
4. **Completeness** (0-100): Covers all aspects
5. **Confidence** (0-100): Speech analysis (if voice)

**RAG Role in Evaluation (All FREE):**
- Retrieve "gold standard" answers from ChromaDB
- Compare semantic similarity (local embeddings)
- Identify missing key points
- Generate suggestions via Gemini Flash (15 RPM free)

### **4. Follow-up Question Generator (Contextual RAG)** (FREE)
```python
Previous Q + User Answer → Embed conversation (local model) 
→ RAG: Retrieve follow-up patterns (ChromaDB) 
→ Generate contextual follow-up (Gemini/Groq FREE API) 
→ Ensure difficulty adaptation
```

**Adaptive Logic (Powered by FREE APIs):**
- Strong answer → Increase difficulty, dive deeper
- Weak answer → Probe for understanding, offer simpler variant
- Inconsistent answer → Cross-verify with resume/previous answers
- **Rate Limit Strategy**: Alternate between Gemini (15 RPM) and Groq (30 RPM)

---

## 📦 Project Structure

```
ai-interview-simulator/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/
│   │   │   │   ├── auth.py (Firebase Auth)
│   │   │   │   ├── interviews.py
│   │   │   │   ├── questions.py
│   │   │   │   ├── evaluation.py
│   │   │   │   └── analytics.py
│   │   │   └── deps.py
│   │   ├── core/
│   │   │   ├── config.py (API keys for free services)
│   │   │   ├── firebase_config.py
│   │   │   └── logging.py
│   │   ├── schemas/
│   │   │   └── (Pydantic models)
│   │   ├── services/
│   │   │   ├── rag/
│   │   │   │   ├── embedding.py (local Sentence-BERT)
│   │   │   │   ├── retrieval.py
│   │   │   │   └── chroma_store.py (ChromaDB)
│   │   │   ├── llm/
│   │   │   │   ├── gemini_client.py (FREE API)
│   │   │   │   ├── groq_client.py (FREE API)
│   │   │   │   ├── question_generator.py
│   │   │   │   ├── answer_evaluator.py
│   │   │   │   └── followup_engine.py
│   │   │   ├── firebase/
│   │   │   │   ├── firestore.py
│   │   │   │   └── storage.py
│   │   │   ├── interview_engine.py
│   │   │   ├── speech_service.py (local Whisper)
│   │   │   └── analytics_service.py
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   ├── chroma_db/ (local vector store)
│   └── models/ (downloaded Whisper, embeddings)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── interview/
│   │   │   │   ├── QuestionDisplay.jsx
│   │   │   │   ├── AnswerInput.jsx
│   │   │   │   ├── VoiceRecorder.jsx
│   │   │   │   └── Timer.jsx
│   │   │   ├── dashboard/
│   │   │   │   ├── ProgressChart.jsx
│   │   │   │   ├── SkillGapHeatmap.jsx
│   │   │   │   └── SessionHistory.jsx
│   │   │   ├── ui/ (ShadCN components - auto-generated)
│   │   │   └── layout/
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Interview.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── Results.jsx
│   │   ├── hooks/
│   │   ├── services/
│   │   │   ├── api.js
│   │   │   └── firebase.js
│   │   ├── context/
│   │   │   └── InterviewContext.jsx
│   │   ├── utils/
│   │   └── App.jsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   └── components.json (ShadCN config)
├── data/
│   ├── question_banks/
│   ├── prompts/
│   └── evaluation_rubrics/
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🔐 Security & Privacy (FREE TIER)

1. **Data Encryption**: Firebase automatic encryption (FREE)
2. **Firebase Security Rules**: File access control (FREE)
3. **Firebase Auth**: Email/Google sign-in (FREE unlimited users)
4. **Rate Limiting**: API endpoint throttling (Python decorator)
5. **Resume Privacy**: Auto-deletion after 90 days (scheduled task)
6. **Anonymized Analytics**: No personal data in metrics
7. **API Key Security**: Environment variables, no hardcoding

---

## 📊 FREE TIER LIMITS & OPTIMIZATION

### **Current Setup (100% FREE)**
✅ **Frontend**: Vercel (unlimited hosting)
✅ **Backend**: Render Free Tier (750 hrs/month = 24/7)
✅ **Database**: Firebase Firestore (1GB storage, 50K reads/day)
✅ **Storage**: Firebase Storage (5GB, 1GB downloads/day)
✅ **LLM**: Gemini 1.5 Flash (15 RPM) + Groq Llama 3 (30 RPM)
✅ **Vector DB**: ChromaDB (local, unlimited)
✅ **Embeddings**: Local Sentence-BERT (unlimited)

### **Free Tier Capacity Estimate**
- **Users**: ~500-1000 active users/month
- **Interviews**: ~50-100 sessions/day
- **Storage**: ~1000 resumes (5MB each)
- **API Calls**: ~2000-3000/day (mixed Gemini + Groq)

### **Optimization Strategies**
1. **Smart Rate Limiting**: Alternate between Gemini & Groq APIs
2. **Caching**: Store common questions locally
3. **Lazy Loading**: Load ChromaDB embeddings on demand
4. **Batch Processing**: Generate multiple questions per API call
5. **Client-side Speech**: Use Web Speech API (unlimited)

### **When You Outgrow Free Tier**
- **Option 1**: Firebase Blaze Plan (pay-as-you-go, ~$20/month)
- **Option 2**: Self-host on free VM (Oracle Cloud Free Tier)
- **Option 3**: Monetize (premium features) to cover costs

### **Cost**: $0/month for MVP and first 500 users! 🎉

---

## 🎯 Why This Stack is Optimal (FREE Edition)

1. **100% Free**: Every single service has a generous free tier
2. **RAG-First**: LangChain + ChromaDB = powerful, no cost
3. **No Vendor Lock-in**: All tools are portable
4. **Performance**: Local embeddings = blazing fast, no API latency
5. **Developer Experience**: Modern tools, great documentation
6. **Scalable**: Can handle 500-1000 users on free tier
7. **GenAI Native**: Gemini Flash & Groq = fast, free, capable
8. **Future-Proof**: Easy to upgrade to paid tiers when needed

---

## 🚀 Development Phases

1. **Phase 1 (Weeks 1-3)**: Core RAG pipeline + basic interview flow
2. **Phase 2 (Weeks 4-6)**: Multi-modal support + evaluation engine
3. **Phase 3 (Weeks 7-8)**: Dashboard + analytics
4. **Phase 4 (Weeks 9-10)**: Voice integration + testing
5. **Phase 5 (Weeks 11-12)**: Polish + deployment

---

*This stack is battle-tested, cost-effective, and designed specifically for building intelligent, scalable GenAI applications.*
