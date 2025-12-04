"""
🧪 Script de test isolé pour la sélection LLM d'images

Ce script teste l'intégration emergentintegrations sans le bruit du backend principal.
Objectif : Valider l'authentification et le format de requête.
"""

import os
import asyncio
from groq import Groq

# Configuration
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')

async def test_llm_selection():
    """Test simple de sélection LLM"""
    
    print("🧪 Test LLM Selection avec Groq")
    print(f"API Key présente: {'✅' if GROQ_API_KEY else '❌'}")
    print(f"API Key: {GROQ_API_KEY[:20]}..." if GROQ_API_KEY else "")
    print()
    
    # Données de test
    activity_title = "Souk Khan el-Khalili - Marché Animé"
    city = "Cairo"
    country = "Egypt"
    
    candidate_images = [
        {
            'url': 'https://images.unsplash.com/photo-1',
            'description': 'Bustling market in Cairo with colorful spices and traditional crafts',
            'photographer': 'John Doe',
            'source': 'unsplash'
        },
        {
            'url': 'https://images.unsplash.com/photo-2',
            'description': 'Modern shopping mall interior with bright lights',
            'photographer': 'Jane Smith',
            'source': 'unsplash'
        },
        {
            'url': 'https://images.unsplash.com/photo-3',
            'description': 'Traditional Egyptian bazaar with hanging lamps and carpets',
            'photographer': 'Ali Ahmed',
            'source': 'unsplash'
        }
    ]
    
    # Construire le prompt
    images_list = []
    for i, img in enumerate(candidate_images):
        images_list.append(f"""
Image {i+1}:
- URL: {img['url']}
- Description: {img['description']}
- Photographe: {img['photographer']}
- Source: {img['source']}
""")
    
    prompt = f"""Tu dois choisir la meilleure photo possible pour cette activité touristique.
Tu dois te comporter comme un expert humain qui connaît parfaitement la destination.

**ACTIVITÉ :**
- Titre : {activity_title}
- Lieu : {city}, {country}
- Catégorie : shopping

**IMAGES CANDIDATES :**
{''.join(images_list)}

**CRITÈRES OBLIGATOIRES :**
1. L'image doit représenter précisément le lieu ou l'activité.
2. Elle doit être reconnaissable immédiatement par un voyageur humain.
3. Aucune photo générique ou hors sujet n'est acceptable.
4. Pas de portraits, pas de personnes en gros plan.
5. L'image doit être exactement celle qu'un humain choisirait pour illustrer l'activité.

**RÉPONDS AU FORMAT JSON STRICT :**
{{
  "selected_image_index": <1-{len(images_list)} ou null si aucune appropriée>,
  "justification": "Pourquoi cette image correspond exactement à l'activité (max 2 phrases)",
  "confidence": <0-100, score de confiance>
}}

Réponds UNIQUEMENT le JSON, rien d'autre."""

    try:
        print("📝 Initialisation client Groq...")
        client = Groq(api_key=GROQ_API_KEY)
        print("✅ Client créé")
        
        print("\n📤 Envoi du message à Groq (llama-3.3-70b-versatile)...")
        
        try:
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "Tu es un expert en sélection d'images touristiques."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            response = completion.choices[0].message.content
            print(f"✅ Réponse reçue: {response[:200]}...")
            
            # Parser la réponse
            import json
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                print(f"\n📊 Résultat parsé:")
                print(f"  - Image sélectionnée: {result.get('selected_image_index')}")
                print(f"  - Justification: {result.get('justification')}")
                print(f"  - Confiance: {result.get('confidence')}%")
                
                if result.get('selected_image_index'):
                    idx = result['selected_image_index'] - 1
                    if 0 <= idx < len(candidate_images):
                        print(f"\n🎯 Image choisie:")
                        print(f"  - URL: {candidate_images[idx]['url']}")
                        print(f"  - Description: {candidate_images[idx]['description']}")
            else:
                print(f"⚠️ Pas de JSON trouvé dans la réponse")
                print(f"Réponse complète: {response}")
        
        except Exception as e:
            print(f"❌ Erreur Groq: {e}")
            import traceback
            print(traceback.format_exc())
    
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        print(traceback.format_exc())


if __name__ == "__main__":
    print("="*70)
    print("🧪 TEST LLM SELECTION - Script isolé")
    print("="*70)
    print()
    
    asyncio.run(test_llm_selection())
    
    print()
    print("="*70)
    print("✅ Test terminé")
    print("="*70)
