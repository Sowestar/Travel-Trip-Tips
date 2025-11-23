"""
🌐 CLOUDINARY SERVICE - Gestion d'images via Cloudinary
=========================================================

Utilise Cloudinary pour :
1. Stocker les images des activités
2. Récupérer rapidement les images
3. Alternative au cache MongoDB
"""

import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
import logging
import hashlib

logger = logging.getLogger(__name__)


class CloudinaryService:
    """Service de gestion d'images via Cloudinary"""
    
    def __init__(self):
        # Configuration Cloudinary depuis environnement
        self.cloud_name = os.environ.get('CLOUD_NAME', 'dtzdckq9h')
        self.api_key = os.environ.get('CLOUDINARY_API_KEY', '351834271255338')
        self.api_secret = os.environ.get('CLOUDINARY_API_SECRET', 'w01H6lMtVVj5bWoZ52d80r2hHiQ')
        
        # Configure Cloudinary
        self._configure_cloudinary()
        logger.info(f"✅ CloudinaryService initialized (cloud: {self.cloud_name})")
    
    def _configure_cloudinary(self):
        """Configure Cloudinary with current environment variables"""
        cloudinary.config(
            cloud_name=self.cloud_name,
            api_key=self.api_key,
            api_secret=self.api_secret
        )
    
    @staticmethod
    def _generate_key(activity_title: str, city: str) -> str:
        """Génère une clé unique pour chaque activité+ville"""
        normalized = f"{activity_title.lower().strip()}_{city.lower().strip()}"
        return hashlib.md5(normalized.encode()).hexdigest()[:16]
    
    def upload_from_url(self, image_url: str, activity_title: str, city: str) -> str:
        """
        Upload une image Unsplash vers Cloudinary
        
        Returns:
            URL Cloudinary de l'image
        """
        try:
            # Ensure Cloudinary is configured
            if not self.cloud_name:
                raise ValueError("Cloudinary cloud_name not configured")
            
            # Re-configure to ensure environment variables are current
            self._configure_cloudinary()
            public_id = f"activities/{self._generate_key(activity_title, city)}"
            
            result = cloudinary.uploader.upload(
                image_url,
                public_id=public_id,
                overwrite=True,
                invalidate=True,
                transformation=[
                    {'width': 800, 'height': 600, 'crop': 'fill'},
                    {'quality': 'auto:good'}
                ]
            )
            
            cloudinary_url = result.get('secure_url')
            logger.info(f"✅ Uploaded to Cloudinary: {public_id}")
            return cloudinary_url
        
        except Exception as e:
            logger.error(f"❌ Cloudinary upload failed: {e}")
            return image_url  # Retourner l'URL originale en cas d'échec
    
    def get_url(self, activity_title: str, city: str) -> str:
        """
        Récupère l'URL d'une image depuis Cloudinary
        
        Returns:
            URL Cloudinary ou None si pas trouvée
        """
        try:
            public_id = f"activities/{self._generate_key(activity_title, city)}"
            
            # Vérifier si l'image existe
            resource = cloudinary.api.resource(public_id)
            
            if resource:
                url = resource.get('secure_url')
                logger.info(f"✅ Found in Cloudinary: {public_id}")
                return url
            
            return None
        
        except cloudinary.exceptions.NotFound:
            logger.info(f"❌ Not in Cloudinary: {activity_title[:30]}")
            return None
        except Exception as e:
            logger.error(f"❌ Cloudinary get error: {e}")
            return None
