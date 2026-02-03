"""
Local File Storage Service for file uploads (resumes, audio recordings)
"""
import os
import shutil
from pathlib import Path
from typing import Optional, BinaryIO
from datetime import datetime
from app.core.config import settings
import uuid

class LocalStorageService:
    """Local file storage service singleton"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LocalStorageService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._init_storage()
            self._initialized = True
    
    def _init_storage(self):
        """Initialize local storage directories"""
        print("Initializing Local File Storage...")
        
        self.base_path = Path(settings.LOCAL_STORAGE_PATH)
        self.resume_path = self.base_path / settings.LOCAL_RESUME_PREFIX
        self.audio_path = self.base_path / settings.LOCAL_AUDIO_PREFIX
        
        # Create directories if they don't exist
        self.resume_path.mkdir(parents=True, exist_ok=True)
        self.audio_path.mkdir(parents=True, exist_ok=True)
        
        print(f"✅ Local storage initialized (Path: {self.base_path})")
    
    def _generate_filepath(self, prefix_path: Path, filename: str, user_id: str) -> Path:
        """Generate unique file path"""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        # Create user directory
        user_dir = prefix_path / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        # Format: user_id/timestamp_uniqueid_filename
        return user_dir / f"{timestamp}_{unique_id}_{filename}"
    
    # Upload Operations
    async def upload_file(
        self,
        file_obj: BinaryIO,
        filename: str,
        user_id: str,
        file_type: str = "resume"
    ) -> tuple[bool, Optional[str], Optional[str]]:
        """
        Upload file to local storage
        Returns: (success, file_path, error_message)
        """
        try:
            # Determine directory based on file type
            prefix_path = self.resume_path if file_type == "resume" else self.audio_path
            
            # Generate unique filepath
            file_path = self._generate_filepath(prefix_path, filename, user_id)
            
            # Save file
            with open(file_path, 'wb') as f:
                shutil.copyfileobj(file_obj, f)
            
            # Return relative path from base
            relative_path = str(file_path.relative_to(self.base_path))
            print(f"✅ File saved locally: {relative_path}")
            return True, relative_path, None
            
        except Exception as e:
            error_msg = f"File upload error: {str(e)}"
            print(error_msg)
            return False, None, error_msg
    
    async def upload_resume(
        self,
        file_obj: BinaryIO,
        filename: str,
        user_id: str
    ) -> tuple[bool, Optional[str], Optional[str]]:
        """Upload resume file"""
        return await self.upload_file(file_obj, filename, user_id, file_type="resume")
    
    async def upload_audio(
        self,
        file_obj: BinaryIO,
        filename: str,
        user_id: str
    ) -> tuple[bool, Optional[str], Optional[str]]:
        """Upload audio recording"""
        return await self.upload_file(file_obj, filename, user_id, file_type="audio")
    
    # Download Operations
    async def download_file(self, file_path: str) -> tuple[bool, Optional[bytes], Optional[str]]:
        """
        Download file from local storage
        Returns: (success, file_content, error_message)
        """
        try:
            full_path = self.base_path / file_path
            
            if not full_path.exists():
                return False, None, "File not found"
            
            with open(full_path, 'rb') as f:
                content = f.read()
            
            return True, content, None
            
        except Exception as e:
            error_msg = f"File download error: {str(e)}"
            print(error_msg)
            return False, None, error_msg
    
    # File path operations
    def get_file_url(self, file_path: str) -> str:
        """Get file URL/path for access"""
        return f"/files/{file_path}"
    
    # Delete Operations
    async def delete_file(self, file_path: str) -> tuple[bool, Optional[str]]:
        """
        Delete file from local storage
        Returns: (success, error_message)
        """
        try:
            full_path = self.base_path / file_path
            
            if full_path.exists():
                full_path.unlink()
                print(f"✅ File deleted: {file_path}")
            
            return True, None
            
        except Exception as e:
            error_msg = f"File delete error: {str(e)}"
            print(error_msg)
            return False, error_msg
    
    async def delete_multiple_files(self, file_paths: list[str]) -> tuple[int, list[str]]:
        """
        Delete multiple files from local storage
        Returns: (success_count, failed_paths)
        """
        if not file_paths:
            return 0, []
        
        success_count = 0
        failed_paths = []
        
        for file_path in file_paths:
            success, error = await self.delete_file(file_path)
            if success:
                success_count += 1
            else:
                failed_paths.append(file_path)
        
        print(f"✅ Deleted {success_count} files")
        if failed_paths:
            print(f"⚠️  Failed to delete: {failed_paths}")
        
        return success_count, failed_paths
    
    # Utility Operations
    async def file_exists(self, file_path: str) -> bool:
        """Check if file exists"""
        full_path = self.base_path / file_path
        return full_path.exists()
    
    async def get_file_metadata(self, file_path: str) -> Optional[dict]:
        """Get file metadata"""
        try:
            full_path = self.base_path / file_path
            
            if not full_path.exists():
                return None
            
            stat = full_path.stat()
            return {
                'size': stat.st_size,
                'last_modified': datetime.fromtimestamp(stat.st_mtime),
                'path': file_path
            }
        except Exception as e:
            print(f"Get metadata error: {e}")
            return None
    
    async def list_user_files(
        self,
        user_id: str,
        file_type: str = "resume"
    ) -> list[dict]:
        """List all files for a user"""
        try:
            prefix_path = self.resume_path if file_type == "resume" else self.audio_path
            user_dir = prefix_path / user_id
            
            if not user_dir.exists():
                return []
            
            files = []
            for file_path in user_dir.iterdir():
                if file_path.is_file():
                    stat = file_path.stat()
                    relative_path = str(file_path.relative_to(self.base_path))
                    files.append({
                        'path': relative_path,
                        'name': file_path.name,
                        'size': stat.st_size,
                        'last_modified': datetime.fromtimestamp(stat.st_mtime)
                    })
            
            return files
            
        except Exception as e:
            print(f"List files error: {e}")
            return []

# Singleton instance
storage_service = LocalStorageService()
