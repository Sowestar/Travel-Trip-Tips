"""
🎯 IMAGE QUALITY SCORER
Système de scoring automatique pour rejeter les images non pertinentes

Règles d'exclusion (scoring négatif):
- Voiture visible → -40%
- Humains visibles → -30%
- Rue moderne → -25%
- Immeubles contemporains → -25%
- Intérieur sans rapport → -30%
- Texte ou publicité → -35%
- Image AI/dessin → -50%

Règles de bonus:
- Monument visible et centré → +50%
- Angle iconique → +30%
- Composition claire → +20%

Seuil d'acceptation: score >= 40/100
"""

import re
from typing import Dict, List


# Mots-clés négatifs par catégorie
NEGATIVE_KEYWORDS = {
    'vehicles': {
        'keywords': ['car', 'cars', 'vehicle', 'automobile', 'traffic', 'bus', 'truck', 'van', 'taxi', 'parking'],
        'penalty': -40,
        'description': 'Véhicules visibles'
    },
    'people': {
        'keywords': ['person', 'people', 'crowd', 'tourist', 'selfie', 'man', 'woman', 'group', 'human', 'face'],
        'penalty': -30,
        'description': 'Personnes visibles'
    },
    'modern_street': {
        'keywords': ['street', 'road', 'highway', 'asphalt', 'pavement', 'sidewalk', 'streetlight', 'traffic light'],
        'penalty': -25,
        'description': 'Rue moderne'
    },
    'modern_buildings': {
        'keywords': ['skyscraper', 'modern building', 'glass building', 'office building', 'contemporary architecture'],
        'penalty': -25,
        'description': 'Bâtiments contemporains'
    },
    'irrelevant_interior': {
        'keywords': ['random interior', 'generic room', 'modern interior', 'office interior'],
        'penalty': -30,
        'description': 'Intérieur sans rapport'
    },
    'text_ads': {
        'keywords': ['text', 'sign', 'advertisement', 'billboard', 'poster', 'banner'],
        'penalty': -35,
        'description': 'Texte ou publicité'
    },
    'ai_generated': {
        'keywords': ['illustration', 'drawing', 'painting', 'rendered', 'CGI', 'digital art', 'generated'],
        'penalty': -50,
        'description': 'Image AI/dessin'
    },
    'low_quality': {
        'keywords': ['blurry', 'low resolution', 'pixelated', 'grainy', 'overexposed', 'underexposed'],
        'penalty': -35,
        'description': 'Qualité médiocre'
    }
}

# Mots-clés positifs
POSITIVE_KEYWORDS = {
    'monument': {
        'keywords': ['monument', 'landmark', 'historic', 'ancient', 'architecture', 'temple', 'palace', 'castle', 'cathedral', 'mosque', 'pyramid'],
        'bonus': 50,
        'description': 'Monument visible'
    },
    'iconic_view': {
        'keywords': ['iconic', 'famous', 'panoramic', 'vista', 'scenic', 'emblematic', 'signature view'],
        'bonus': 30,
        'description': 'Angle iconique'
    },
    'clear_composition': {
        'keywords': ['clear', 'sharp', 'professional', 'high quality', 'well composed', 'clean', 'pristine'],
        'bonus': 20,
        'description': 'Composition claire'
    },
    'landscape': {
        'keywords': ['landscape', 'wide angle', 'panorama', 'exterior', 'outdoor', 'facade'],
        'bonus': 15,
        'description': 'Vue paysage'
    }
}


def score_image_from_metadata(
    image_data: Dict,
    activity_title: str = "",
    landmark_keywords: List[str] = []
) -> Dict:
    """
    Score une image basée sur ses métadonnées (description, tags, alt_description)
    
    Args:
        image_data: {
            'url': str,
            'description': str,
            'alt_description': str (optionnel),
            'tags': List[str] (optionnel),
            'photographer': str (optionnel)
        }
        activity_title: Titre de l'activité (pour contexte)
        landmark_keywords: Keywords officiels du monument (si disponible)
    
    Returns: {
        'score': int (0-100),
        'passed': bool,
        'penalties': List[str],
        'bonuses': List[str],
        'details': Dict
    }
    """
    score = 50  # Score de base neutre
    penalties = []
    bonuses = []
    details = {}
    
    # Texte à analyser
    description = image_data.get('description', '').lower()
    alt_description = image_data.get('alt_description', '').lower()
    tags = [tag.lower() for tag in image_data.get('tags', [])]
    
    combined_text = f"{description} {alt_description} {' '.join(tags)}"
    
    # Appliquer pénalités
    for category, config in NEGATIVE_KEYWORDS.items():
        for keyword in config['keywords']:
            if keyword.lower() in combined_text:
                score += config['penalty']
                penalties.append(f"{config['description']} ({config['penalty']})")
                details[category] = True
                break  # Une seule pénalité par catégorie
    
    # Appliquer bonus
    for category, config in POSITIVE_KEYWORDS.items():
        for keyword in config['keywords']:
            if keyword.lower() in combined_text:
                score += config['bonus']
                bonuses.append(f"{config['description']} (+{config['bonus']})")
                details[f"bonus_{category}"] = True
                break  # Un seul bonus par catégorie
    
    # Bonus supplémentaire si landmark keywords matchent
    if landmark_keywords:
        for lm_keyword in landmark_keywords:
            if lm_keyword.lower() in combined_text:
                score += 25
                bonuses.append(f"Landmark keyword match (+25)")
                details['landmark_match'] = True
                break
    
    # Bonus si titre de l'activité matche
    if activity_title:
        # Extraire mots-clés principaux du titre
        title_words = re.findall(r'\b\w{4,}\b', activity_title.lower())
        matches = sum(1 for word in title_words if word in combined_text)
        if matches >= 2:
            bonus_val = min(matches * 10, 30)
            score += bonus_val
            bonuses.append(f"Activity title match (+{bonus_val})")
            details['title_match'] = matches
    
    # Limiter le score entre 0 et 100
    score = max(0, min(100, score))
    
    # Seuil d'acceptation : 40
    passed = score >= 40
    
    return {
        'score': score,
        'passed': passed,
        'penalties': penalties,
        'bonuses': bonuses,
        'details': details,
        'recommendation': 'ACCEPT' if passed else 'REJECT'
    }


def filter_images_by_score(
    images: List[Dict],
    activity_title: str = "",
    landmark_keywords: List[str] = [],
    min_score: int = 40
) -> List[Dict]:
    """
    Filtre une liste d'images et garde seulement celles qui passent le scoring
    
    Args:
        images: Liste de dicts avec métadonnées d'images
        activity_title: Titre de l'activité
        landmark_keywords: Keywords officiels du monument
        min_score: Score minimum pour accepter (défaut: 40)
    
    Returns:
        List[Dict]: Images filtrées avec score ajouté
    """
    filtered = []
    
    for img in images:
        # Scorer l'image
        score_result = score_image_from_metadata(img, activity_title, landmark_keywords)
        
        # Ajouter le scoring aux métadonnées de l'image
        img['quality_score'] = score_result['score']
        img['quality_passed'] = score_result['passed']
        img['quality_details'] = score_result
        
        # Garder si score suffisant
        if score_result['score'] >= min_score:
            filtered.append(img)
    
    # Trier par score décroissant
    filtered.sort(key=lambda x: x['quality_score'], reverse=True)
    
    return filtered


def explain_score(score_result: Dict) -> str:
    """
    Génère une explication textuelle du score
    
    Args:
        score_result: Résultat de score_image_from_metadata()
    
    Returns:
        str: Explication formatée
    """
    lines = []
    lines.append(f"Score: {score_result['score']}/100 - {score_result['recommendation']}")
    
    if score_result['bonuses']:
        lines.append("  Bonus:")
        for bonus in score_result['bonuses']:
            lines.append(f"    + {bonus}")
    
    if score_result['penalties']:
        lines.append("  Pénalités:")
        for penalty in score_result['penalties']:
            lines.append(f"    - {penalty}")
    
    return "\n".join(lines)


# ==== TESTS ====
if __name__ == "__main__":
    # Test 1: Image avec voiture (mauvaise)
    test_bad = {
        'url': 'https://example.com/pyramid_street.jpg',
        'description': 'Street view with cars near pyramids of giza',
        'tags': ['traffic', 'street', 'egypt']
    }
    
    result_bad = score_image_from_metadata(test_bad, "Pyramides de Gizeh")
    print("Test 1 (mauvaise image avec voiture):")
    print(explain_score(result_bad))
    print()
    
    # Test 2: Image monument (bonne)
    test_good = {
        'url': 'https://example.com/pyramid_pro.jpg',
        'description': 'Professional landscape photo of the Great Pyramid of Giza iconic view',
        'tags': ['monument', 'ancient', 'landmark', 'pyramid']
    }
    
    result_good = score_image_from_metadata(test_good, "Pyramides de Gizeh", ['Great Pyramid of Giza'])
    print("Test 2 (bonne image monument):")
    print(explain_score(result_good))
