"""
Database Initialization Script
Run this to set up the PostgreSQL database with pgvector extension
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from app.core.database import engine, Base
from app.core.models import *
from app.core.config import settings

async def install_pgvector():
    """Install pgvector extension"""
    print("📦 Installing pgvector extension...")
    async with engine.begin() as conn:
        try:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            print("✅ pgvector extension installed")
        except Exception as e:
            print(f"⚠️  Error installing pgvector: {e}")
            return False
    return True

async def create_tables():
    """Create all database tables"""
    print("📋 Creating database tables...")
    async with engine.begin() as conn:
        try:
            await conn.run_sync(Base.metadata.create_all)
            print("✅ All tables created successfully")
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False
    return True

async def add_vector_column():
    """Add vector column to embeddings table"""
    print("🔢 Adding vector column...")
    async with engine.begin() as conn:
        try:
            # Add vector column (384 dimensions for all-MiniLM-L6-v2)
            await conn.execute(text("""
                ALTER TABLE vector_embeddings 
                ADD COLUMN IF NOT EXISTS embedding vector(384)
            """))
            print("✅ Vector column added")
        except Exception as e:
            print(f"⚠️  Error adding vector column: {e}")
            return False
    return True

async def create_vector_index():
    """Create HNSW index for fast similarity search"""
    print("📊 Creating vector similarity index...")
    async with engine.begin() as conn:
        try:
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS vector_embeddings_embedding_idx 
                ON vector_embeddings 
                USING hnsw (embedding vector_cosine_ops)
                WITH (m = 16, ef_construction = 64)
            """))
            print("✅ Vector index created")
        except Exception as e:
            print(f"⚠️  Error creating index: {e}")
            return False
    return True

async def verify_setup():
    """Verify database setup"""
    print("\n🔍 Verifying setup...")
    async with engine.begin() as conn:
        # Check pgvector
        result = await conn.execute(text("""
            SELECT EXISTS(
                SELECT 1 FROM pg_extension WHERE extname = 'vector'
            )
        """))
        has_pgvector = result.scalar()
        
        # Check tables
        result = await conn.execute(text("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        table_count = result.scalar()
        
        print(f"✅ pgvector: {'Installed' if has_pgvector else '❌ Not installed'}")
        print(f"✅ Tables created: {table_count}")
    
    return True

async def main():
    """Main initialization function"""
    print("=" * 60)
    print("🚀 AI Interview Database Initialization")
    print("=" * 60)
    print(f"Database: {settings.DATABASE_URL.split('@')[-1]}")
    print("=" * 60 + "\n")
    
    # Step 1: Install pgvector
    if not await install_pgvector():
        print("\n❌ Failed to install pgvector extension")
        return
    
    # Step 2: Create tables
    if not await create_tables():
        print("\n❌ Failed to create tables")
        return
    
    # Step 3: Add vector column
    if not await add_vector_column():
        print("\n❌ Failed to add vector column")
        return
    
    # Step 4: Create index
    if not await create_vector_index():
        print("\n❌ Failed to create vector index")
        return
    
    # Step 5: Verify
    await verify_setup()
    
    print("\n" + "=" * 60)
    print("✅ Database initialization completed successfully!")
    print("=" * 60)
    print("\n💡 Next steps:")
    print("   1. Create a .env file from .env.template")
    print("   2. Run: python -m uvicorn app.main:app --reload")
    print("   3. Visit: http://localhost:8000/docs")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Initialization cancelled by user")
    except Exception as e:
        print(f"\n❌ Initialization failed: {e}")
        sys.exit(1)
