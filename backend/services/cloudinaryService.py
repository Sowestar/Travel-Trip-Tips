import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
from typing import Dict, List, Optional
from fastapi import UploadFile, HTTPException
from dotenv import load_dotenv

load_dotenv()

# Initialize Cloudinary - try CLOUDINARY_URL first, then individual vars
if os.getenv('CLOUDINARY_URL'):
    print("🔧 Using CLOUDINARY_URL for configuration")
    # Cloudinary auto-configures from CLOUDINARY_URL env var
else:
    cloudinary.config(
        cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME'),
        api_key=os.getenv('CLOUDINARY_API_KEY'),
        api_secret=os.getenv('CLOUDINARY_API_SECRET')
    )
    print(f"🔧 Cloudinary config: cloud_name={os.getenv('CLOUDINARY_CLOUD_NAME')}, api_key={'***' if os.getenv('CLOUDINARY_API_KEY') else 'NOT SET'}")

class CloudinaryService:
    """Service for uploading images to Cloudinary."""
    
    def __init__(self):
        self.upload_folder = os.getenv('CLOUDINARY_UPLOAD_FOLDER', 'blog_uploads')
        self.max_file_size = int(os.getenv('MAX_FILE_SIZE', 5242880))  # 5MB default
        self.allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    
    async def upload_image(self, file: UploadFile, article_id: str, index: int = 0) -> Dict:
        """Upload a single image to Cloudinary.
        
        Args:
            file: Upload file from FastAPI
            article_id: Unique article identifier
            index: Image index (0-2)
            
        Returns:
            Dictionary with upload result including secure_url
        """
        try:
            # Validate file
            self._validate_file(file)
            
            # Read file content
            content = await file.read()
            
            # Check file size
            if len(content) > self.max_file_size:
                raise HTTPException(
                    status_code=413,
                    detail=f"File size exceeds maximum {self.max_file_size} bytes"
                )
            
            # Generate public_id
            filename_without_ext = file.filename.rsplit('.', 1)[0] if file.filename else f"image_{index}"
            public_id = f"{article_id}_{index}_{filename_without_ext}"
            
            # Upload to Cloudinary
            folder_path = f"{self.upload_folder}/{article_id}"
            
            result = cloudinary.uploader.upload(
                content,
                folder=folder_path,
                public_id=public_id,
                resource_type='auto',
                quality='auto',
                format='auto',
                fetch_format='auto',
                transformation=[
                    {'width': 1200, 'height': 800, 'crop': 'limit', 'quality': 'auto'},
                ]
            )
            
            return {
                'success': True,
                'public_id': result.get('public_id'),
                'secure_url': result.get('secure_url'),
                'url': result.get('url'),
                'width': result.get('width'),
                'height': result.get('height'),
                'format': result.get('format'),
                'bytes': result.get('bytes')
            }
            
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Cloudinary upload error: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload image: {str(e)}"
            )
    
    async def upload_multiple_images(self, files: List[UploadFile], article_id: str) -> List[Dict]:
        """Upload multiple images (max 3) to Cloudinary.
        
        Args:
            files: List of upload files
            article_id: Unique article identifier
            
        Returns:
            List of upload results
        """
        if len(files) > 3:
            raise HTTPException(
                status_code=400,
                detail="Maximum 3 images allowed per article"
            )
        
        results = []
        for index, file in enumerate(files):
            try:
                result = await self.upload_image(file, article_id, index)
                results.append(result)
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'filename': file.filename
                })
        
        return results
    
    def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file."""
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Check extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in self.allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not allowed. Allowed: {', '.join(self.allowed_extensions)}"
            )
        
        # Check MIME type
        allowed_mime_types = {'image/jpeg', 'image/png', 'image/gif', 'image/webp'}
        if file.content_type not in allowed_mime_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid MIME type: {file.content_type}"
            )
    
    async def delete_image(self, public_id: str) -> bool:
        """Delete an image from Cloudinary."""
        try:
            result = cloudinary.api.delete_resources([public_id])
            return result.get('deleted', {}).get(public_id) == 'deleted'
        except Exception as e:
            print(f"❌ Error deleting image: {str(e)}")
            return False

# Singleton instance
cloudinary_service = CloudinaryService()
