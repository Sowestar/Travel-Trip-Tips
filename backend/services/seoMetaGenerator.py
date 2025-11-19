"""
SEO Meta Description Generator Service
Generates optimized meta descriptions for blog articles using EmergentLLM
"""
import os
import re
from dotenv import load_dotenv

load_dotenv()


async def generate_meta_description(title, content, language='fr'):
    """
    Generate SEO-optimized meta description (150-160 characters)
    
    Args:
        title: Article title
        content: Article content (HTML)
        language: Target language (fr, en, es, de)
    
    Returns:
        str: Meta description (150-160 characters)
    """
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY')
        if not EMERGENT_LLM_KEY:
            print("❌ No EMERGENT_LLM_KEY found for meta description generation")
            return _fallback_meta_description(title, content)
        
        # Clean HTML from content for context
        clean_content = re.sub(r'<[^>]+>', '', content)
        excerpt = clean_content[:500]  # First 500 chars for context
        
        # Language-specific instructions
        lang_instructions = {
            'fr': 'en français',
            'en': 'in English',
            'es': 'en español',
            'de': 'auf Deutsch'
        }
        
        prompt = f"""Tu es un expert SEO. Génère une meta description optimisée {lang_instructions.get(language, 'en français')} pour cet article de blog.

TITRE: {title}

EXTRAIT DE L'ARTICLE:
{excerpt}

CONTRAINTES STRICTES:
- Exactement 150-160 caractères (PAS PLUS, PAS MOINS)
- Inclure des mots-clés pertinents naturellement
- Appel à l'action implicite
- Ton engageant et informatif
- PAS de guillemets, PAS de hashtags
- Texte brut uniquement (pas de HTML)

Réponds UNIQUEMENT avec la meta description, rien d'autre."""

        system_msg = f"Tu es un expert SEO spécialisé dans les meta descriptions optimisées pour le référencement. Langue: {language}"
        
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"meta_seo_{title[:20]}",
            system_message=system_msg
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        meta_desc = str(response).strip()
        
        # Validate length and clean
        meta_desc = _validate_and_clean(meta_desc, title, content)
        
        print(f"✅ Meta description generated ({len(meta_desc)} chars): {meta_desc[:80]}...")
        return meta_desc
        
    except Exception as e:
        print(f"❌ Error generating meta description: {str(e)}")
        import traceback
        traceback.print_exc()
        return _fallback_meta_description(title, content)


def _validate_and_clean(meta_desc, title, content):
    """Validate and clean meta description"""
    # Remove quotes
    meta_desc = meta_desc.replace('"', '').replace("'", '').strip()
    
    # Remove HTML tags if any
    meta_desc = re.sub(r'<[^>]+>', '', meta_desc)
    
    # Truncate if too long
    if len(meta_desc) > 160:
        meta_desc = meta_desc[:157] + '...'
    
    # If too short, use fallback
    if len(meta_desc) < 100:
        return _fallback_meta_description(title, content)
    
    return meta_desc


def _fallback_meta_description(title, content):
    """
    Fallback meta description if LLM fails
    Extract first 150 characters from cleaned content
    """
    # Clean HTML
    clean_content = re.sub(r'<[^>]+>', '', content)
    # Remove extra whitespace
    clean_content = ' '.join(clean_content.split())
    
    # Create fallback
    if len(clean_content) > 157:
        meta_desc = clean_content[:157] + '...'
    else:
        meta_desc = clean_content + ' - ' + title[:50]
        if len(meta_desc) > 160:
            meta_desc = meta_desc[:157] + '...'
    
    return meta_desc


async def batch_generate_meta_descriptions(articles):
    """
    Generate meta descriptions for multiple articles
    
    Args:
        articles: List of dicts with 'title', 'content', 'language'
    
    Returns:
        List of meta descriptions in same order
    """
    meta_descriptions = []
    
    for article in articles:
        title = article.get('title', '')
        content = article.get('content', '')
        language = article.get('language', 'fr')
        
        meta_desc = await generate_meta_description(title, content, language)
        meta_descriptions.append(meta_desc)
    
    return meta_descriptions
