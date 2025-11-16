import os
from typing import Dict
import json
from openai import OpenAI

class ContentModerationService:
    """Service for content moderation using OpenAI Moderation API and blacklist."""
    
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY', 'sk-placeholder')  # Placeholder to avoid startup error
        self.client = OpenAI(api_key=api_key) if api_key and api_key != 'sk-placeholder' else None
        self.bad_words = self._load_bad_words()
    
    def _load_bad_words(self) -> list:
        """Load list of prohibited words (multilingual)."""
        # Basic blacklist (can be extended)
        return [
            # French
            'merde', 'putain', 'connard', 'salaud', 'enculé',
            # English
            'fuck', 'shit', 'asshole', 'bastard', 'damn',
            # Spanish
            'mierda', 'puta', 'cabrón', 'hijo de puta',
            # German
            'scheiße', 'arsch', 'verdammt'
        ]
    
    async def moderate_content(self, content: str, title: str = "") -> Dict:
        """Moderate content using OpenAI and blacklist.
        
        Args:
            content: Article content to moderate
            title: Article title
            
        Returns:
            Dictionary with moderation results and confidence score
        """
        try:
            # Calculate confidence score
            confidence = await self._calculate_confidence(content, title)
            
            # Check OpenAI Moderation
            openai_result = await self._check_openai_moderation(content)
            
            return {
                'approved': confidence >= 80 and not openai_result['flagged'],
                'confidence': confidence,
                'openai_flagged': openai_result['flagged'],
                'openai_categories': openai_result['categories'],
                'requires_review': confidence < 80 or openai_result['flagged'],
                'reason': self._get_moderation_reason(confidence, openai_result)
            }
            
        except Exception as e:
            print(f"❌ Moderation error: {str(e)}")
            # Default to manual review on error
            return {
                'approved': False,
                'confidence': 0,
                'requires_review': True,
                'error': str(e),
                'reason': 'Error during moderation, manual review required'
            }
    
    async def _calculate_confidence(self, content: str, title: str) -> int:
        """Calculate confidence score (0-100)."""
        score = 100
        
        # Check content length
        word_count = len(content.split())
        if word_count < 250:
            score -= 30
        
        # Check for excessive links
        link_count = content.lower().count('http')
        if link_count > 3:
            score -= 20
        
        # Check for bad words
        content_lower = content.lower()
        bad_word_found = any(word in content_lower for word in self.bad_words)
        if bad_word_found:
            score -= 50
        
        # Check title length
        if len(title) < 10:
            score -= 10
        
        return max(0, score)
    
    async def _check_openai_moderation(self, content: str) -> Dict:
        """Check content using OpenAI Moderation API."""
        try:
            # If OpenAI client is not initialized, return not flagged
            if not self.client:
                return {
                    'flagged': False,
                    'categories': {}
                }
            
            response = self.client.moderations.create(
                input=content,
                model="omni-moderation-latest"
            )
            
            result = response.results[0]
            
            return {
                'flagged': result.flagged,
                'categories': {
                    category: getattr(result.categories, category)
                    for category in [
                        'hate', 'hate_threatening', 'harassment', 'harassment_threatening',
                        'self_harm', 'self_harm_intent', 'self_harm_instructions',
                        'sexual', 'sexual_minors', 'violence', 'violence_graphic'
                    ]
                    if hasattr(result.categories, category)
                }
            }
            
        except Exception as e:
            print(f"❌ OpenAI Moderation API error: {str(e)}")
            return {
                'flagged': False,
                'categories': {},
                'error': str(e)
            }
    
    def _get_moderation_reason(self, confidence: int, openai_result: Dict) -> str:
        """Generate human-readable moderation reason."""
        if openai_result.get('flagged'):
            flagged_categories = [cat for cat, val in openai_result.get('categories', {}).items() if val]
            return f"Content flagged by AI moderation: {', '.join(flagged_categories)}"
        
        if confidence < 50:
            return "Low confidence score - multiple issues detected"
        elif confidence < 80:
            return "Moderate confidence - manual review recommended"
        else:
            return "High confidence - content appears appropriate"

# Singleton instance
content_moderation_service = ContentModerationService()
