"""
🔍 Vision Validator - Validation ULTRA-STRICTE avec détection d'objets

Ce module utilise Vision LLM (Groq llama-3.2-90b-vision-preview) pour :
1. Détecter les objets réels dans l'image
2. Vérifier qu'ils correspondent au lieu attendu
3. Rejeter si aucun élément caractéristique n'est trouvé
"""

import os
import logging
from groq import Groq
import json
import re

GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')

# Base de connaissances : objets attendus par lieu célèbre
EXPECTED_OBJECTS = {
    'trevi': ['fountain', 'sculpted statues', 'water', 'basin', 'coins', 'baroque', 'facade', 'neptune', 'ocean'],
    'colosseum': ['arches', 'amphitheatre', 'tiers', 'ruins', 'oval', 'stone', 'columns', 'arena'],
    'pantheon': ['dome', 'oculus', 'columns', 'portico', 'rotunda', 'marble', 'coffered ceiling'],
    'eiffel': ['tower', 'lattice', 'iron', 'structure', 'trocadero', 'champ de mars'],
    'louvre': ['pyramid', 'glass', 'palace', 'courtyard', 'museum'],
    'notre dame': ['cathedral', 'gothic', 'spire', 'rose window', 'gargoyle', 'flying buttress'],
    'big ben': ['clock tower', 'gothic', 'parliament', 'thames', 'elizabeth tower'],
    'statue of liberty': ['torch', 'crown', 'tablet', 'pedestal', 'harbor', 'copper'],
    'times square': ['billboards', 'neon', 'screens', 'broadway', 'crossroads'],
    'golden gate': ['bridge', 'suspension', 'red', 'san francisco bay', 'cables']
}


def get_expected_objects(activity_name: str, aliases: list = None) -> list:
    """
    Récupère les objets attendus pour un lieu
    """
    activity_lower = activity_name.lower()
    
    # Vérifier dans la base de connaissances
    for key, objects in EXPECTED_OBJECTS.items():
        if key in activity_lower or (aliases and any(key in a.lower() for a in aliases)):
            return objects
    
    # Si pas trouvé, extraire les mots-clés du titre
    keywords = []
    if 'museum' in activity_lower or 'musée' in activity_lower:
        keywords = ['museum', 'gallery', 'artwork', 'exhibition']
    elif 'market' in activity_lower or 'marché' in activity_lower:
        keywords = ['stalls', 'vendors', 'food', 'market', 'products']
    elif 'church' in activity_lower or 'église' in activity_lower:
        keywords = ['church', 'altar', 'stained glass', 'chapel']
    elif 'park' in activity_lower or 'parc' in activity_lower:
        keywords = ['trees', 'grass', 'garden', 'landscape']
    elif 'palace' in activity_lower or 'palais' in activity_lower:
        keywords = ['palace', 'grand', 'ornate', 'architecture']
    elif 'square' in activity_lower or 'place' in activity_lower or 'piazza' in activity_lower:
        keywords = ['square', 'plaza', 'open space', 'monuments']
    
    return keywords


async def validate_image_with_vision(
    image_url: str,
    activity_name: str,
    city: str,
    country: str,
    aliases: list = None
) -> dict:
    """
    Valide une image avec Vision LLM - ULTRA STRICT
    
    Returns: {
        'PA': int (0-100),
        'PG': int (0-100),
        'PV': int (0-100),
        'QV': int (0-100),
        'final_score': float,
        'accept': bool,
        'reason': str,
        'detected_objects': list
    }
    """
    
    if not GROQ_API_KEY:
        logging.error("GROQ_API_KEY not set")
        return {'accept': False, 'reason': 'API key missing', 'final_score': 0}
    
    # Récupérer les objets attendus
    expected_objects = get_expected_objects(activity_name, aliases)
    
    # Construire le prompt ultra-strict
    prompt = f"""Tu es un expert humain en iconographie de voyage. 
Ta mission est d'évaluer si cette image illustre correctement une activité touristique précise, dans une ville précise.

CONTRAINTES :
- Ne réponds QUE en JSON strict, pas d'autres phrases.
- Si l'image n'est pas clairement liée au lieu ou à l'activité, tu dois donner un score faible.
- Si le doute est important, la réponse doit être "accept": false.
- Ne jamais choisir une image générique, abstraite, sans lien visible, ou hors sujet.
- Ne jamais valider d'image contenant des robots, des objets non reliés au lieu, ou des scènes sans rapport.

ENTRÉE :
Activity = "{activity_name}"
City = "{city}"
Country = "{country}"
Aliases = {aliases or []}
Expected_Objects = {expected_objects}  // Objets QUI DOIVENT être visibles

TÂCHE 1 - DÉTECTION D'OBJETS :
Analyse l'image et liste TOUS les objets, monuments, éléments architecturaux visibles.
Sois factuel et précis. Ne devine pas.

TÂCHE 2 - VÉRIFICATION :
Vérifie si AU MOINS 2 des Expected_Objects sont présents dans l'image.
Si AUCUN n'est présent → PA ≤ 20.

CRITÈRES D'ÉVALUATION (0-100) :
- PA : Pertinence activité = correspondance entre l'activité et ce que montre l'image.
- PG : Pertinence géographique = correspondance visuelle avec la ville ou le pays.
- PV : Preuve visuelle = présence d'éléments caractéristiques du lieu.
- QV : Qualité visuelle = netteté, orientation correcte, pas de gros plan de visage.

CALCUL :
final_score = 0.6*PA + 0.25*PG + 0.10*PV + 0.05*QV

RÈGLES STRICTES :
- Si aucun élément clé du lieu n'est visible → PA ≤ 30.
- Si l'image montre un visage en gros plan → QV = 0.
- Si l'image ne contient aucun élément touristique identifiable → accept=false.
- Seuil : accept=true uniquement si final_score ≥ 75.

EXEMPLES DE REJET :
- Rideau de théâtre rouge pour le Colisée → REJETER (PA=10)
- Photo de restaurant générique pour le Marché Campo de' Fiori → REJETER (PA=25)
- Selfie de touristes sans le monument → REJETER (QV=0)

RÉPONSE :
Retourne uniquement ce JSON strict :
{{
 "detected_objects": ["objet1", "objet2", ...],
 "PA": int,
 "PG": int,
 "PV": int,
 "QV": int,
 "final_score": float,
 "accept": true/false,
 "reason": "3 phrases maximum, factuelles, sans imagination"
}}
"""

    try:
        client = Groq(api_key=GROQ_API_KEY)
        
        # Appel Vision LLM
        completion = client.chat.completions.create(
            model="llama-3.2-90b-vision-preview",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            }
                        }
                    ]
                }
            ],
            temperature=0.1,
            max_tokens=1000
        )
        
        response_text = completion.choices[0].message.content
        logging.info(f"Vision LLM response: {response_text[:200]}...")
        
        # Parser JSON
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            result = json.loads(json_match.group())
            
            # Vérifier les champs requis
            if 'final_score' not in result or 'accept' not in result:
                logging.error(f"Missing required fields in response: {result}")
                return {'accept': False, 'reason': 'Invalid response format', 'final_score': 0}
            
            logging.info(f"✅ Validation result: score={result['final_score']}, accept={result['accept']}")
            logging.info(f"   Detected objects: {result.get('detected_objects', [])}")
            logging.info(f"   Reason: {result.get('reason', 'N/A')}")
            
            return result
        else:
            logging.error(f"No JSON found in response: {response_text}")
            return {'accept': False, 'reason': 'Failed to parse response', 'final_score': 0}
    
    except Exception as e:
        logging.error(f"Vision validation error: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return {'accept': False, 'reason': f'Error: {str(e)}', 'final_score': 0}


# Test standalone
if __name__ == '__main__':
    import asyncio
    
    async def test():
        # Test avec image problématique du Colisée (rideau rouge)
        result = await validate_image_with_vision(
            image_url="https://example.com/red_curtain.jpg",
            activity_name="Colisée - amphithéâtre majestueux",
            city="Rome",
            country="Italy",
            aliases=["Colosseum", "Colosseo"]
        )
        
        print("\n📊 Résultat validation:")
        print(json.dumps(result, indent=2))
    
    asyncio.run(test())
