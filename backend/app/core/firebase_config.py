import firebase_admin
from firebase_admin import credentials, firestore, storage, auth
from app.core.config import get_settings
import json

settings = get_settings()

class FirebaseService:
    """Firebase service singleton"""
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Firebase Admin SDK (reuse existing project)"""
        if not self._initialized:
            if not firebase_admin._apps:
                # Create credentials from environment variables
                cred_dict = {
                    "type": "service_account",
                    "project_id": settings.FIREBASE_PROJECT_ID,
                    "private_key": settings.FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
                    "client_email": settings.FIREBASE_CLIENT_EMAIL,
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
                
                cred = credentials.Certificate(cred_dict)
                
                firebase_admin.initialize_app(cred, {
                    'storageBucket': f"{settings.FIREBASE_PROJECT_ID}.appspot.com"
                })
                
                print(f"✅ Firebase initialized with project: {settings.FIREBASE_PROJECT_ID}")
            
            self._initialized = True
    
    @property
    def db(self):
        """Get Firestore database client"""
        return firestore.client()
    
    @property
    def bucket(self):
        """Get Firebase Storage bucket"""
        return storage.bucket()
    
    def verify_token(self, id_token: str):
        """Verify Firebase ID token"""
        try:
            decoded_token = auth.verify_id_token(id_token)
            return decoded_token
        except Exception as e:
            raise ValueError(f"Invalid token: {str(e)}")

# Singleton instance
firebase_service = FirebaseService()
