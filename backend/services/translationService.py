"""
Translation Service using Emergent LLM Key and OpenAI
Automatically translates blog articles into multiple languages
"""
import os
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

class TranslationService:
    def __init__(self):
        self.api_key = os.getenv('EMERGENT_LLM_KEY')
        self.supported_languages = {
            'fr': 'French',
            'en': 'English',
            'es': 'Spanish',
            'de': 'German'
        }
    
    async def translate_text(self, text: str, target_language: str, source_language: str = None) -> str:
        """
        Translate text to target language using OpenAI via Emergent LLM Key
        
        Args:
            text: Text to translate
            target_language: Target language code (fr, en, es, de)
            source_language: Source language code (optional, auto-detect if None)
        
        Returns:
            Translated text
        """
        try:
            if target_language not in self.supported_languages:
                raise ValueError(f"Unsupported language: {target_language}")
            
            # If no source language specified, auto-detect
            if not source_language:
                source_lang_name = "original language"
            else:
                source_lang_name = self.supported_languages.get(source_language, source_language)
            
            target_lang_name = self.supported_languages[target_language]
            
            # Create chat instance
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"translation_{target_language}",
                system_message=f"You are a professional translator. Translate the following text to {target_lang_name}. Preserve formatting, line breaks, and maintain the same tone. Only return the translated text without any additional comments."
            ).with_model("openai", "gpt-4o-mini")  # Cost-effective model for translations
            
            # Create translation request
            user_message = UserMessage(
                text=f"Translate this text to {target_lang_name}:\n\n{text}"
            )
            
            # Get translation
            translated_text = await chat.send_message(user_message)
            
            return translated_text.strip()
            
        except Exception as e:
            print(f"❌ Translation error: {str(e)}")
            # Return original text if translation fails
            return text
    
    async def translate_article(self, article: dict, target_language: str) -> dict:
        """
        Translate an entire article (title and content)
        
        Args:
            article: Article dictionary with 'title' and 'content'
            target_language: Target language code
        
        Returns:
            Dictionary with translated 'title' and 'content'
        """
        try:
            source_language = article.get('language', 'en')
            
            # Don't translate if target language is same as source
            if source_language == target_language:
                return {
                    'title': article.get('title', ''),
                    'content': article.get('content', ''),
                    'language': target_language
                }
            
            # Translate title and content
            translated_title = await self.translate_text(
                article.get('title', ''),
                target_language,
                source_language
            )
            
            translated_content = await self.translate_text(
                article.get('content', ''),
                target_language,
                source_language
            )
            
            return {
                'title': translated_title,
                'content': translated_content,
                'language': target_language
            }
            
        except Exception as e:
            print(f"❌ Article translation error: {str(e)}")
            # Return original if translation fails
            return {
                'title': article.get('title', ''),
                'content': article.get('content', ''),
                'language': article.get('language', 'en')
            }

# Singleton instance
translation_service = TranslationService()
