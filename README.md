# KG-AIChatBot

A comprehensive hospital chatbot system with AI-powered conversational capabilities, document processing, appointment booking, and administrative features. The system consists of a FastAPI backend and React frontend, with Firebase integration for storage and real-time updates.

## Project Overview

KG-AIChatBot is a full-stack hospital management chatbot that provides intelligent conversational interfaces for patients to book appointments, query medical information, and interact with hospital services. The system uses advanced natural language processing and retrieval-augmented generation to answer questions based on uploaded medical documents.

## Architecture

The application follows a microservices architecture with clear separation between frontend and backend:

- **Backend**: Python-based FastAPI service handling AI operations, appointment management, and data persistence
- **Frontend**: React-based SPA with Vite build system for fast development and optimized production builds
- **Storage**: Firebase Storage for document management, SQLite for appointment data
- **Deployment**: Docker containerized services orchestrated with Docker Compose
- **AI Engine**: LangChain with Groq LLM integration, FAISS vector store for semantic search

## Features

### Core Functionality
- AI-powered conversational interface with context-aware responses
- PDF document ingestion and retrieval-augmented generation
- Automatic document loading from Firebase Storage with incremental updates
- Multi-method PDF parsing with fallback support
- Vector-based semantic search using FAISS and HuggingFace embeddings

### Appointment System
- Smart appointment booking with natural language processing
- Doctor listing and specialization filtering
- Calendar-based date selection
- Appointment management and retrieval
- Excel and CSV data export support

### Admin Features
- Administrative API for managing appointments
- User authentication with JWT
- Doctor profile management with icons
- SQLite database for appointment persistence

### Mobile Support
- Responsive design for mobile devices
- Mobile-specific access configuration
- Network setup utilities for Wi-Fi access

## Tech Stack

### Backend
- **Framework**: FastAPI, Uvicorn, Gunicorn
- **AI/ML**: LangChain, LangChain-Groq, Sentence Transformers
- **Vector Store**: FAISS
- **Document Processing**: PyPDF2, pypdf, unstructured, pdfminer.six
- **Database**: SQLite, Firebase Admin SDK
- **Authentication**: PyJWT
- **Data Processing**: pandas, openpyxl
- **API**: Python 3.11+

### Frontend
- **Framework**: React 19.1.1
- **Build Tool**: Vite 7.1.9
- **UI Components**: React DatePicker
- **Linting**: ESLint with React plugins
- **Server**: Nginx (production)

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Storage**: Firebase Storage
- **Environment**: Python 3.11

## Installation

### Prerequisites
- Python 3.11
- Node.js 16+
- Docker and Docker Compose
- Firebase account with Storage enabled

### Local Development Setup

#### Backend Setup

1. Navigate to the backend directory:
```bash
cd Hospital_chat_bot-main/Backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. Run the backend:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd Hospital_chat_bot-main/frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

### Docker Deployment

1. Navigate to the project root:
```bash
cd Hospital_chat_bot-main
```

2. Create backend `.env` file:
```bash
cp Backend/.env.example Backend/.env
# Configure your environment variables
```

3. Build and start services:
```bash
docker-compose up --build
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Windows Quick Start

For Windows users, batch scripts are provided:

```bash
# Setup firewall rules for network access
SETUP_FIREWALL.bat

# Start mobile-accessible server
START_MOBILE.bat

# Or use Wi-Fi specific startup
cd Hospital_chat_bot-main
start-wifi.bat
```

## Usage

### Chat Interface

1. Open the web application at http://localhost:3000
2. Type your question or request in the chat input
3. The AI assistant will respond based on available documents
4. For appointment booking, mention the doctor name, date, and reason

### Document Management

Documents are automatically loaded from Firebase Storage:
- Upload PDF files to your Firebase Storage bucket
- The system checks for new files every 30 seconds
- Manual refresh available via the sidebar button
- Supports large document processing with batch chunking

### Appointment Booking

Natural language examples:
- "Book an appointment with Dr. Smith for tomorrow"
- "I need to see a cardiologist next week"
- "Schedule me for a checkup on January 30th"

The system extracts appointment details and presents confirmation.

### Admin Operations

Access admin endpoints at `/admin/`:
- `GET /admin/appointments` - List all appointments
- `POST /admin/appointments` - Create appointment
- `PUT /admin/appointments/{id}` - Update appointment
- `DELETE /admin/appointments/{id}` - Delete appointment

## Folder Structure

```
KG-AIChatBot/
├── Hospital_chat_bot-main/
│   ├── Backend/
│   │   ├── main.py                 # FastAPI application
│   │   ├── admin_api.py            # Admin endpoints
│   │   ├── sqlite_appointments.py  # Database operations
│   │   ├── requirements.txt        # Python dependencies
│   │   ├── Dockerfile              # Backend container config
│   │   └── sample_data/            # Sample data files
│   ├── frontend/
│   │   ├── src/                    # React source code
│   │   ├── public/                 # Static assets
│   │   ├── index.html              # Entry HTML
│   │   ├── package.json            # Node dependencies
│   │   ├── vite.config.js          # Vite configuration
│   │   ├── Dockerfile              # Frontend container config
│   │   └── nginx.conf              # Production server config
│   ├── maIn.py                     # Streamlit standalone app
│   ├── docker-compose.yml          # Service orchestration
│   └── *.md                        # Documentation files
├── *.bat                           # Windows utility scripts
└── *.md                            # Additional guides
```
