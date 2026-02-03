"""
Authentication endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, Header, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.schemas.schemas import UserCreate, UserLogin, Token, MessageResponse
from app.core.database import async_session_maker
from app.core.models import User
from app.core.config import get_settings
from sqlalchemy import select
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import uuid

settings = get_settings()

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Security scheme for bearer token
http_bearer = HTTPBearer(auto_error=False)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def get_password_hash(password: str) -> str:
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def create_access_token(data: dict) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.post("/register", response_model=Token)
async def register(user_data: UserCreate):
    """Register a new user"""
    async with async_session_maker() as session:
        # Check if user exists
        result = await session.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create user
        user = User(
            id=str(uuid.uuid4()),
            email=user_data.email,
            username=user_data.email.split('@')[0],
            full_name=user_data.display_name or "",
            hashed_password=get_password_hash(user_data.password),
            is_active=True,
            is_verified=True
        )
        
        session.add(user)
        await session.commit()
        
        # Create token
        access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            user_id=str(user.id),
            email=user.email
        )

@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """User login"""
    async with async_session_maker() as session:
        result = await session.execute(
            select(User).where(User.email == credentials.email)
        )
        user = result.scalar_one_or_none()
        
        if not user or not verify_password(credentials.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create token
        access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            user_id=str(user.id),
            email=user.email
        )

async def get_current_user(
    auth: Optional[HTTPAuthorizationCredentials] = Security(http_bearer)
) -> str:
    """Dependency to get current user ID from token"""
    if not auth:
        raise HTTPException(
            status_code=401, 
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    try:
        token = auth.credentials
        
        # Decode token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        
        return user_id
        
    except JWTError as e:
        raise HTTPException(
            status_code=401, 
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=401, 
            detail=f"Authentication failed: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )
