"""
ChromaDB Manager - Local Vector Database for RAG
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
from app.core.config import settings
import uuid

class ChromaManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ChromaManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._init_chroma()
            self._initialized = True
    
    def _init_chroma(self):
        """Initialize ChromaDB with local persistence"""
        print("Initializing ChromaDB...")
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH
        )
        
        # Load embedding model (runs locally - FREE!)
        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Create/get collections
        self.resume_collection = self.client.get_or_create_collection(
            name="resumes",
            metadata={"description": "User resume embeddings"}
        )
        
        self.question_collection = self.client.get_or_create_collection(
            name="questions",
            metadata={"description": "Question bank embeddings"}
        )
        
        self.answer_collection = self.client.get_or_create_collection(
            name="ideal_answers",
            metadata={"description": "Ideal answer patterns"}
        )
        
        print("ChromaDB initialized successfully")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using local model"""
        return self.embedding_model.encode(text).tolist()
    
    # Resume Operations
    def add_resume(self, user_id: str, resume_text: str, metadata: Dict = None) -> str:
        """Add resume to vector store"""
        embedding = self._generate_embedding(resume_text)
        
        resume_id = f"resume_{user_id}"
        
        self.resume_collection.upsert(
            ids=[resume_id],
            embeddings=[embedding],
            documents=[resume_text],
            metadatas=[metadata or {"user_id": user_id}]
        )
        
        return resume_id
    
    def get_resume(self, user_id: str) -> Optional[Dict]:
        """Get resume by user ID"""
        try:
            resume_id = f"resume_{user_id}"
            result = self.resume_collection.get(
                ids=[resume_id]
            )
            
            if result['ids']:
                return {
                    "id": result['ids'][0],
                    "text": result['documents'][0],
                    "metadata": result['metadatas'][0]
                }
            return None
        except Exception as e:
            print(f"Error getting resume: {e}")
            return None
    
    # Question Operations
    def add_question(self, question_text: str, category: str, difficulty: str, 
                    metadata: Dict = None) -> str:
        """Add question to question bank"""
        embedding = self._generate_embedding(question_text)
        
        question_id = str(uuid.uuid4())
        
        meta = metadata or {}
        meta.update({
            "category": category,
            "difficulty": difficulty
        })
        
        self.question_collection.add(
            ids=[question_id],
            embeddings=[embedding],
            documents=[question_text],
            metadatas=[meta]
        )
        
        return question_id
    
    def search_similar_questions(self, query: str, category: str = None, 
                                 n_results: int = 5) -> List[Dict]:
        """Search for similar questions"""
        query_embedding = self._generate_embedding(query)
        
        where_filter = {"category": category} if category else None
        
        results = self.question_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        questions = []
        if results['ids'][0]:
            for i in range(len(results['ids'][0])):
                questions.append({
                    "id": results['ids'][0][i],
                    "question": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i]
                })
        
        return questions
    
    # Ideal Answer Operations
    def add_ideal_answer(self, question_id: str, answer_text: str, 
                        metadata: Dict = None) -> str:
        """Add ideal answer pattern"""
        embedding = self._generate_embedding(answer_text)
        
        answer_id = f"answer_{question_id}"
        
        meta = metadata or {}
        meta["question_id"] = question_id
        
        self.answer_collection.upsert(
            ids=[answer_id],
            embeddings=[embedding],
            documents=[answer_text],
            metadatas=[meta]
        )
        
        return answer_id
    
    def get_ideal_answer(self, question_id: str) -> Optional[Dict]:
        """Get ideal answer for a question"""
        try:
            answer_id = f"answer_{question_id}"
            result = self.answer_collection.get(
                ids=[answer_id]
            )
            
            if result['ids']:
                return {
                    "id": result['ids'][0],
                    "text": result['documents'][0],
                    "metadata": result['metadatas'][0]
                }
            return None
        except Exception as e:
            print(f"Error getting ideal answer: {e}")
            return None
    
    def semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        from sklearn.metrics.pairwise import cosine_similarity
        import numpy as np
        
        emb1 = np.array(self._generate_embedding(text1)).reshape(1, -1)
        emb2 = np.array(self._generate_embedding(text2)).reshape(1, -1)
        
        similarity = cosine_similarity(emb1, emb2)[0][0]
        return float(similarity)

# Singleton instance
chroma_manager = ChromaManager()
