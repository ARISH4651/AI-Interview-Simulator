import firebase_admin
from firebase_admin import credentials, firestore, storage, auth
from app.core.config import get_settings
import os

settings = get_settings()

# Initialize Firebase Admin SDK
def initialize_firebase():
    """Initialize Firebase Admin SDK (reuse existing project)"""
    
    if not firebase_admin._apps:
        # Check if service account file exists
        if not os.path.exists(settings.firebase_private_key_path):
            raise FileNotFoundError(
                f"Firebase service account file not found at {settings.firebase_private_key_path}"
                "\nDownload it from Firebase Console > Project Settings > Service Accounts"
            )
        
        cred = credentials.Certificate(settings.firebase_private_key_path)
        
        firebase_admin.initialize_app(cred, {
            'storageBucket': f"{settings.firebase_project_id}.appspot.com"
        })
        
        print(f"✅ Firebase initialized with project: {settings.firebase_project_id}")


# Get Firestore client
def get_firestore_db():
    """Get Firestore database client"""
    return firestore.client()


# Get Storage bucket
def get_storage_bucket():
    """Get Firebase Storage bucket"""
    return storage.bucket()


# Verify Firebase token (for authentication)
def verify_token(id_token: str):
    """Verify Firebase ID token"""
    try:
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception as e:
        raise ValueError(f"Invalid token: {str(e)}")
