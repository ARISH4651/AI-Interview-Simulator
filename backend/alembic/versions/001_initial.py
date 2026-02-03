"""Initial migration - Create all tables

Revision ID: 001
Create Date: 2025-02-02

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    """Create all tables"""
    
    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # Users table
    op.create_table('users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('username', sa.String(100), nullable=False, unique=True),
        sa.Column('full_name', sa.String(255)),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('is_verified', sa.Boolean(), default=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('last_login', sa.DateTime())
    )
    op.create_index('ix_users_email', 'users', ['email'])
    
    # Resumes table
    op.create_table('resumes',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('filename', sa.String(255), nullable=False),
        sa.Column('s3_key', sa.String(500), nullable=False),
        sa.Column('file_type', sa.String(50)),
        sa.Column('raw_text', sa.Text()),
        sa.Column('structured_data', postgresql.JSONB()),
        sa.Column('embedding_id', sa.String(100)),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False)
    )
    
    # Interviews table
    op.create_table('interviews',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('job_role', sa.String(100), nullable=False),
        sa.Column('difficulty', sa.String(50)),
        sa.Column('duration_minutes', sa.Integer()),
        sa.Column('status', sa.String(50), default='pending'),
        sa.Column('questions', postgresql.JSONB()),
        sa.Column('responses', postgresql.JSONB()),
        sa.Column('audio_recordings', postgresql.ARRAY(sa.String())),
        sa.Column('overall_score', sa.Float()),
        sa.Column('technical_score', sa.Float()),
        sa.Column('communication_score', sa.Float()),
        sa.Column('confidence_score', sa.Float()),
        sa.Column('detailed_feedback', postgresql.JSONB()),
        sa.Column('scheduled_at', sa.DateTime()),
        sa.Column('started_at', sa.DateTime()),
        sa.Column('completed_at', sa.DateTime()),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False)
    )
    
    # Question bank table
    op.create_table('question_bank',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('category', sa.String(100), nullable=False),
        sa.Column('job_role', sa.String(100)),
        sa.Column('difficulty', sa.String(50)),
        sa.Column('tags', postgresql.ARRAY(sa.String())),
        sa.Column('ideal_answer', sa.Text()),
        sa.Column('evaluation_criteria', postgresql.JSONB()),
        sa.Column('embedding_id', sa.String(100)),
        sa.Column('usage_count', sa.Integer(), default=0),
        sa.Column('created_at', sa.DateTime(), nullable=False)
    )
    
    # User analytics table
    op.create_table('user_analytics',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False, unique=True),
        sa.Column('total_interviews', sa.Integer(), default=0),
        sa.Column('total_questions_answered', sa.Integer(), default=0),
        sa.Column('avg_score', sa.Float()),
        sa.Column('best_score', sa.Float()),
        sa.Column('skill_scores', postgresql.JSONB()),
        sa.Column('strengths', postgresql.ARRAY(sa.String())),
        sa.Column('weaknesses', postgresql.ARRAY(sa.String())),
        sa.Column('score_history', postgresql.JSONB()),
        sa.Column('last_updated', sa.DateTime(), nullable=False)
    )
    
    # Vector embeddings table
    op.create_table('vector_embeddings',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('embedding_type', sa.String(50), nullable=False),
        sa.Column('reference_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('text_content', sa.Text(), nullable=False),
        sa.Column('metadata', postgresql.JSONB()),
        sa.Column('created_at', sa.DateTime(), nullable=False)
    )
    
    # Add vector column (384 dimensions for all-MiniLM-L6-v2)
    op.execute('ALTER TABLE vector_embeddings ADD COLUMN embedding vector(384)')
    
    # Create vector index for similarity search
    op.execute('''
        CREATE INDEX vector_embeddings_idx 
        ON vector_embeddings 
        USING hnsw (embedding vector_cosine_ops)
        WITH (m = 16, ef_construction = 64)
    ''')
    
    # Rate limit logs table
    op.create_table('rate_limit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('endpoint', sa.String(100)),
        sa.Column('request_count', sa.Integer(), default=1),
        sa.Column('window_start', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False)
    )

def downgrade() -> None:
    """Drop all tables"""
    op.drop_table('rate_limit_logs')
    op.drop_table('vector_embeddings')
    op.drop_table('user_analytics')
    op.drop_table('question_bank')
    op.drop_table('interviews')
    op.drop_table('resumes')
    op.drop_table('users')
    op.execute('DROP EXTENSION IF EXISTS vector')
