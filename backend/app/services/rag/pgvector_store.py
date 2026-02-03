"""
PostgreSQL Vector Store with pgvector - Replacement for ChromaDB
"""
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional, Tuple
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_maker
from app.core.models import VectorEmbedding, Resume, QuestionBank
import uuid

class PgVectorStore:
    """PostgreSQL Vector Store Manager using pgvector extension"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(PgVectorStore, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._init_vector_store()
            self._initialized = True
    
    def _init_vector_store(self):
        """Initialize vector store and embedding model"""
        print("Initializing PostgreSQL Vector Store...")
        
        # Load embedding model (runs locally - FREE!)
        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384  # Dimension for all-MiniLM-L6-v2
        
        print("✅ PostgreSQL Vector Store initialized successfully")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using local model"""
        return self.embedding_model.encode(text).tolist()
    
    async def install_pgvector(self):
        """Install pgvector extension (run once on setup)"""
        async with async_session_maker() as session:
            try:
                await session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                await session.commit()
                print("✅ pgvector extension installed")
            except Exception as e:
                print(f"⚠️  pgvector extension installation: {e}")
    
    async def create_vector_index(self):
        """Create vector similarity index for better performance"""
        async with async_session_maker() as session:
            try:
                # Create HNSW index for fast similarity search
                await session.execute(text("""
                    CREATE INDEX IF NOT EXISTS vector_embeddings_idx 
                    ON vector_embeddings 
                    USING hnsw (embedding vector_cosine_ops)
                    WITH (m = 16, ef_construction = 64)
                """))
                await session.commit()
                print("✅ Vector index created")
            except Exception as e:
                print(f"⚠️  Vector index creation: {e}")
    
    # Resume Operations
    async def add_resume_embedding(
        self, 
        user_id: str, 
        resume_text: str, 
        resume_id: str,
        metadata: Dict = None
    ) -> str:
        """Add resume embedding to vector store"""
        embedding = self._generate_embedding(resume_text)
        
        async with async_session_maker() as session:
            vector_embed = VectorEmbedding(
                id=uuid.uuid4(),
                embedding_type="resume",
                reference_id=uuid.UUID(resume_id),
                text_content=resume_text,
                metadata=metadata or {"user_id": user_id}
            )
            
            session.add(vector_embed)
            await session.commit()
            
            # Store embedding using raw SQL (since Vector type needs pgvector)
            await session.execute(
                text("UPDATE vector_embeddings SET embedding = :emb WHERE id = :id"),
                {"emb": embedding, "id": str(vector_embed.id)}
            )
            await session.commit()
            
            return str(vector_embed.id)
    
    async def get_resume_by_user(self, user_id: str) -> Optional[Dict]:
        """Get resume embedding by user ID"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(VectorEmbedding)
                .where(VectorEmbedding.embedding_type == "resume")
                .where(VectorEmbedding.metadata["user_id"].astext == user_id)
            )
            
            embedding = result.scalar_one_or_none()
            if embedding:
                return {
                    "id": str(embedding.id),
                    "text": embedding.text_content,
                    "metadata": embedding.metadata
                }
            return None
    
    # Question Operations
    async def add_question_embedding(
        self,
        question_text: str,
        category: str,
        difficulty: str,
        question_id: str,
        metadata: Dict = None
    ) -> str:
        """Add question to question bank with embedding"""
        embedding = self._generate_embedding(question_text)
        
        async with async_session_maker() as session:
            vector_embed = VectorEmbedding(
                id=uuid.uuid4(),
                embedding_type="question",
                reference_id=uuid.UUID(question_id),
                text_content=question_text,
                metadata={
                    "category": category,
                    "difficulty": difficulty,
                    **(metadata or {})
                }
            )
            
            session.add(vector_embed)
            await session.commit()
            
            await session.execute(
                text("UPDATE vector_embeddings SET embedding = :emb WHERE id = :id"),
                {"emb": embedding, "id": str(vector_embed.id)}
            )
            await session.commit()
            
            return str(vector_embed.id)
    
    async def search_similar_questions(
        self,
        query_text: str,
        category: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict]:
        """Search for similar questions using vector similarity"""
        query_embedding = self._generate_embedding(query_text)
        
        async with async_session_maker() as session:
            # Build query with optional category filter
            sql = """
                SELECT 
                    id, 
                    reference_id,
                    text_content, 
                    metadata,
                    (embedding <=> :query_emb::vector) as distance
                FROM vector_embeddings
                WHERE embedding_type = 'question'
            """
            
            if category:
                sql += " AND metadata->>'category' = :category"
            
            sql += " ORDER BY distance LIMIT :limit"
            
            params = {
                "query_emb": query_embedding,
                "limit": limit
            }
            if category:
                params["category"] = category
            
            result = await session.execute(text(sql), params)
            rows = result.fetchall()
            
            return [
                {
                    "id": str(row[0]),
                    "reference_id": str(row[1]),
                    "text": row[2],
                    "metadata": row[3],
                    "similarity": 1 - row[4]  # Convert distance to similarity
                }
                for row in rows
            ]
    
    async def search_resume_context(
        self,
        query_text: str,
        user_id: str,
        limit: int = 3
    ) -> List[Dict]:
        """Search resume content for relevant context"""
        query_embedding = self._generate_embedding(query_text)
        
        async with async_session_maker() as session:
            sql = """
                SELECT 
                    id,
                    text_content,
                    metadata,
                    (embedding <=> :query_emb::vector) as distance
                FROM vector_embeddings
                WHERE embedding_type = 'resume'
                AND metadata->>'user_id' = :user_id
                ORDER BY distance
                LIMIT :limit
            """
            
            result = await session.execute(
                text(sql),
                {
                    "query_emb": query_embedding,
                    "user_id": user_id,
                    "limit": limit
                }
            )
            rows = result.fetchall()
            
            return [
                {
                    "id": str(row[0]),
                    "text": row[1],
                    "metadata": row[2],
                    "similarity": 1 - row[3]
                }
                for row in rows
            ]

# Singleton instance
pgvector_store = PgVectorStore()
