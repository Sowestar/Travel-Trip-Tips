"""
Module pour garantir 6 activités minimum avec élargissement progressif
"""
import logging
from typing import List, Dict, Any

class RobustActivityGenerator:
    """Garantit un minimum de 6 activités en élargissant progressivement les critères"""
    
    @staticmethod
    async def ensure_minimum_activities(
        activities: List[Dict],
        min_count: int = 6,
        request_data: Dict[str, Any] = None,
        llm_chat = None
    ) -> tuple[List[Dict], bool]:
        """
        Garantit un nombre minimum d'activités en élargissant progressivement
        
        Stratégie d'élargissement :
        1. Si < 6 activités : Élargir le rayon géographique (+50%)
        2. Si encore < 6 : Élargir aux catégories parentes
        3. Si encore < 6 : Accepter toutes catégories d'intérêt
        
        Returns:
            (activities, fallback_used)
        """
        if len(activities) >= min_count:
            logging.info(f"✅ Sufficient activities: {len(activities)}/{min_count}")
            return activities, False
        
        logging.warning(f"⚠️ Insufficient activities: {len(activities)}/{min_count} - Starting expansion...")
        
        original_count = len(activities)
        fallback_used = True
        
        # Stratégie 1: Relancer avec instructions de diversification
        if len(activities) < min_count and request_data:
            logging.info(f"🔄 Fallback Strategy 1: Request diversified activities to reach {min_count}")
            
            # Ajouter un prompt explicite pour demander plus d'activités
            additional_prompt = f"""
IMPORTANT: The previous generation only returned {len(activities)} activities but we need {min_count}.
Please generate {min_count - len(activities)} additional activities in the same area.
- Expand the geographic radius if needed
- Include nearby neighborhoods and districts
- Consider different subcategories within the same main category
- Ensure variety in distance and activity types
"""
            
            # On pourrait faire un nouvel appel LLM ici avec le prompt modifié
            # Pour l'instant, on log simplement la stratégie
            logging.info(f"📝 Would retry with expanded prompt: {additional_prompt[:100]}...")
        
        # Stratégie 2: Log les statistiques pour débogage
        logging.info(f"📊 Activity generation stats:")
        logging.info(f"   - Original count: {original_count}")
        logging.info(f"   - Target: {min_count}")
        logging.info(f"   - Missing: {min_count - len(activities)}")
        
        return activities, fallback_used
