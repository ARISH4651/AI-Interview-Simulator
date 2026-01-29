"""
Authentication endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, Header
from app.schemas.schemas import UserCreate, UserLogin, Token, MessageResponse
from app.core.firebase_config import firebase_service
from typing import Optional

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=MessageResponse)
async def register(user_data: UserCreate):
    """Register a new user"""
    try:
        # Check if user already exists
        existing_user = firebase_service.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")
        
        # Create user in Firebase Auth
        user = firebase_service.create_user(
            email=user_data.email,
            password=user_data.password,
            display_name=user_data.display_name
        )
        
        if not user:
            raise HTTPException(status_code=500, detail="Failed to create user")
        
        # Create user document in Firestore
        firebase_service.db.collection("users").document(user.uid).set({
            "email": user_data.email,
            "display_name": user_data.display_name or user_data.email.split("@")[0],
            "created_at": user.user_metadata.creation_timestamp,
            "sessions_count": 0
        })
        
        return MessageResponse(
            message="User registered successfully",
            success=True
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify-token")
async def verify_token(authorization: str = Header(...)):
    """Verify Firebase ID token"""
    try:
        # Extract token from "Bearer <token>"
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        token = authorization.split("Bearer ")[1]
        
        # Verify token with Firebase
        decoded_token = firebase_service.verify_token(token)
        
        if not decoded_token:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        return {
            "user_id": decoded_token["uid"],
            "email": decoded_token.get("email"),
            "valid": True
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Token verification failed")

async def get_current_user(authorization: str = Header(...)) -> str:
    """Dependency to get current user ID from token"""
    try:
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        token = authorization.split("Bearer ")[1]
        decoded_token = firebase_service.verify_token(token)
        
        if not decoded_token:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        return decoded_token["uid"]
    
    except Exception as e:
        raise HTTPException(status_code=401, detail="Authentication failed")
