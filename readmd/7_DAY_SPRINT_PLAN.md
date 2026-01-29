# 🚀 7-Day Sprint Plan - AI Interview Simulator

## 🎯 Goal: Fully Functioning MVP in 7 Days

**Priority: Backend First (Days 1-5), Frontend Polish (Days 6-7)**

---

## 📅 Day-by-Day Breakdown

### **Day 1 - Backend Foundation** ✅
**Goal: Get basic FastAPI + Firebase + ChromaDB working**

**Morning (3-4 hrs):**
- [ ] Create backend folder structure
- [ ] Setup FastAPI with basic endpoints
- [ ] Configure Firebase (reuse existing project - YES!)
- [ ] Test Firebase Auth, Firestore, Storage
- [ ] Setup .env file with all API keys

**Afternoon (3-4 hrs):**
- [ ] Initialize ChromaDB
- [ ] Create embedding service (Sentence-BERT)
- [ ] Test vector storage and retrieval
- [ ] Create basic Pydantic schemas

**Evening (2 hrs):**
- [ ] Test Gemini API connection
- [ ] Test Groq API connection
- [ ] Create simple LLM wrapper

**Deliverable:** Backend running on localhost:8000 with working endpoints

---

### **Day 2 - RAG Pipeline** 🧠
**Goal: Resume parsing + vector storage + retrieval working**

**Morning (3-4 hrs):**
- [ ] Build resume upload endpoint
- [ ] Implement PDF/DOCX parser
- [ ] Create chunking logic
- [ ] Store embeddings in ChromaDB

**Afternoon (3-4 hrs):**
- [ ] Build question bank seeding script
- [ ] Store 50-100 sample questions in vector DB
- [ ] Implement RAG retrieval logic
- [ ] Test context retrieval quality

**Evening (2 hrs):**
- [ ] Create resume analysis endpoint
- [ ] Extract skills, experience from resume
- [ ] Store user profile in Firestore

**Deliverable:** Can upload resume, extract info, retrieve relevant questions

---

### **Day 3 - Interview Engine Core** 🎤
**Goal: Generate questions + evaluate answers working**

**Morning (3-4 hrs):**
- [ ] Build question generation service
- [ ] Implement prompt engineering for different interview types
- [ ] Connect RAG context to LLM
- [ ] Test question quality

**Afternoon (3-4 hrs):**
- [ ] Build answer evaluation service
- [ ] Create multi-dimensional scoring logic
- [ ] Generate feedback with improvements
- [ ] Test evaluation accuracy

**Evening (2 hrs):**
- [ ] Build follow-up question generator
- [ ] Implement adaptive difficulty logic
- [ ] Test conversation flow

**Deliverable:** Can generate questions, accept answers, evaluate, and create follow-ups

---

### **Day 4 - Complete Interview Flow** 🔄
**Goal: Full interview session management**

**Morning (3-4 hrs):**
- [ ] Build interview session endpoints
  - [ ] Start interview (POST /interviews/start)
  - [ ] Submit answer (POST /interviews/{id}/answer)
  - [ ] Get next question (GET /interviews/{id}/next-question)
  - [ ] End interview (POST /interviews/{id}/end)
- [ ] Session state management in Firestore

**Afternoon (3-4 hrs):**
- [ ] Implement interview types:
  - [ ] Technical (DSA, System Design)
  - [ ] Behavioral (STAR method)
  - [ ] HR (Culture fit)
- [ ] Create evaluation rubrics for each type
- [ ] Test end-to-end interview flow

**Evening (2 hrs):**
- [ ] Add timer logic for questions
- [ ] Implement rate limiting for APIs
- [ ] Error handling and validation

**Deliverable:** Complete interview can be conducted via API

---

### **Day 5 - Analytics & Voice Support** 📊
**Goal: Progress tracking + voice input working**

**Morning (3-4 hrs):**
- [ ] Build analytics endpoints
  - [ ] Get user progress (GET /analytics/progress)
  - [ ] Get skill gaps (GET /analytics/skill-gaps)
  - [ ] Get session history (GET /analytics/history)
- [ ] Calculate scores and trends
- [ ] Store analytics in Firestore

**Afternoon (3-4 hrs):**
- [ ] Add Web Speech API support on frontend
- [ ] OR implement Whisper local transcription
- [ ] Create speech analysis (filler words, pace)
- [ ] Test voice input flow

**Evening (2 hrs):**
- [ ] Final backend testing
- [ ] API documentation (FastAPI auto-docs)
- [ ] Deploy backend to Render

**Deliverable:** Fully functioning backend with analytics and voice

---

### **Day 6 - Frontend Core** 💻
**Goal: Working UI for interviews**

**Morning (3-4 hrs):**
- [ ] Create React app structure
- [ ] Setup Firebase auth in frontend
- [ ] Build login/signup pages
- [ ] Connect to backend API

**Afternoon (3-4 hrs):**
- [ ] Build interview page components:
  - [ ] QuestionDisplay component
  - [ ] AnswerInput (text + voice toggle)
  - [ ] Timer component
  - [ ] Progress bar
- [ ] Connect to interview endpoints
- [ ] Test interview flow in UI

**Evening (2 hrs):**
- [ ] Build results page
- [ ] Show scores and feedback
- [ ] Display improvement areas

**Deliverable:** Can conduct full interview through UI

---

### **Day 7 - Dashboard & Polish** ✨
**Goal: Analytics dashboard + final touches**

**Morning (3-4 hrs):**
- [ ] Build dashboard page
- [ ] Show progress charts (Chart.js or Recharts)
- [ ] Display skill gap heatmap
- [ ] Show session history

**Afternoon (3-4 hrs):**
- [ ] UI/UX improvements
- [ ] Add loading states
- [ ] Error handling in UI
- [ ] Responsive design check
- [ ] Add ShadCN components for polish

**Evening (2 hrs):**
- [ ] Deploy frontend to Vercel
- [ ] End-to-end testing
- [ ] Fix critical bugs
- [ ] Update README with demo

**Deliverable:** Complete MVP deployed and working

---

## 🔥 Firebase Reuse - YES YOU CAN!

**Answer: YES, you can reuse your existing Firebase project!**

### What You Need:
1. ✅ **Same Firebase Project** - Just enable additional services
2. ✅ **Enable Firestore** (if not already enabled)
3. ✅ **Enable Storage** (if not already enabled)
4. ✅ **Use same service account JSON**

### In Firestore, create new collections:
```
users/
  - {userId}/
    - profile (resume info)
    - interviews (subdocollection)
    
interviews/
  - {interviewId}/
    - questions
    - answers
    - scores
    
analytics/
  - {userId}/
    - sessions
    - progress
```

### In Storage, create new folders:
```
/resumes/{userId}/resume.pdf
/audio/{interviewId}/answer_{questionId}.webm
```

**No need to create a new project - just organize data properly!**

---

## 🛠️ What to Build Each Day (Detailed)

### Backend Structure (Day 1)
```
backend/
├── app/
│   ├── main.py (FastAPI app)
│   ├── core/
│   │   ├── config.py (environment vars)
│   │   └── firebase_config.py
│   ├── services/
│   │   ├── rag/
│   │   │   ├── chroma_store.py
│   │   │   └── embedding.py
│   │   ├── llm/
│   │   │   ├── gemini_client.py
│   │   │   └── groq_client.py
│   │   ├── interview_engine.py
│   │   └── analytics_service.py
│   ├── api/
│   │   └── endpoints/
│   │       ├── auth.py
│   │       ├── interviews.py
│   │       ├── questions.py
│   │       └── analytics.py
│   └── schemas/
│       ├── user.py
│       ├── interview.py
│       └── question.py
├── requirements.txt
├── .env
└── chroma_db/ (auto-created)
```

---

## 🎯 Minimum Viable Features

**Must Have (Week 1):**
- [x] User authentication (Firebase Auth)
- [x] Resume upload and parsing
- [x] Question generation (3 types: Technical, Behavioral, HR)
- [x] Answer evaluation with scores
- [x] Basic follow-up questions
- [x] Session history
- [x] Simple dashboard
- [x] Voice input (Web Speech API)

**Nice to Have (Future):**
- [ ] Company-specific questions
- [ ] Advanced speech analysis
- [ ] Peer comparison
- [ ] Mock interview scheduling
- [ ] Video recording

---

## 📊 Success Metrics (Week 1)

- [ ] Backend API: 8-10 working endpoints
- [ ] Can complete full interview end-to-end
- [ ] Frontend: 5 main pages working
- [ ] Deployed and accessible via URL
- [ ] No critical bugs in core flow
- [ ] API response time < 2 seconds

---

## 🚨 Risk Mitigation

**If Running Behind:**
1. **Skip voice support** - Add in Week 2
2. **Simplify dashboard** - Just show scores
3. **Use basic UI** - Skip ShadCN, use plain Tailwind
4. **Reduce interview types** - Start with just Technical

**Time Savers:**
- Use FastAPI auto-docs instead of writing docs
- Use ShadCN CLI to quickly add components
- Copy-paste prompt templates (don't overthink)
- Test manually first, automated tests later

---

## 🔑 Critical Path (Don't Skip)

**Day 1-2:** Backend foundation + RAG pipeline
**Day 3:** Interview engine (question + evaluation)
**Day 4:** Complete interview flow
**Day 5:** Deploy backend

**If you nail Days 1-4, Days 5-7 are easier!**

---

## 💻 Development Tips

1. **Start backend server on Day 1** and never stop it
2. **Test every feature immediately** using FastAPI docs UI
3. **Commit to Git daily** (or more frequently)
4. **Use example data** - don't wait for real users
5. **Deploy early** - Deploy backend on Day 4, not Day 7
6. **AI helps you code** - Use Copilot for boilerplate

---

## 🎯 Weekly Goal

By end of Week 1, you should be able to:
1. Upload your resume
2. Start an interview
3. Answer 5-10 questions (text or voice)
4. Get scored feedback
5. See your progress dashboard
6. Share a working demo URL

**Let's build this! 🚀**
