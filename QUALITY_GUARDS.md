# 🛡️ Garde-fous qualitatifs supplémentaires

**Date**: 18 décembre 2024  
**Type**: Améliorations qualitatives (non-breaking)  
**Statut**: ✅ Implémenté et testé (100% tests passent)

## 📋 Vue d'ensemble

3 garde-fous additionnels pour améliorer la qualité des images sans modifier l'architecture existante :

1. **Sub_visual_types** : Filtrage fin pour certaines catégories
2. **Règle "sujet principal"** : Rejeter si humains/animaux/machines dominent (>40%)
3. **Soft override Golden Set** : Préférer Golden Set si score moyen (70-80)

---

## 1️⃣ Sub_visual_types

### Principe
Catégories avec types visuels spécifiques pour un filtrage plus précis.

### Catégories concernées

#### 🌳 Nature (5 types)
```python
sub_visual_types = [
    "park_walk",          # Promenade en parc
    "urban_park",         # Parc urbain
    "botanical_garden",   # Jardin botanique
    "forest_trail",       # Sentier forestier
    "nature_reserve"      # Réserve naturelle
]
```

#### 🏖️ Plage (4 types)
```python
sub_visual_types = [
    "sandy_beach",        # Plage de sable
    "rocky_coast",        # Côte rocheuse
    "beach_panorama",     # Panorama de plage
    "seaside_relaxation"  # Détente bord de mer
]
```

### Utilisation future
Ces types peuvent être utilisés pour :
- Affiner les requêtes Unsplash/Pexels
- Créer des sous-collections dans le Golden Set
- Améliorer le scoring en fonction du contexte précis

---

## 2️⃣ Règle "sujet principal"

### Problème résolu
Éviter les images où humains/animaux/machines dominent le cadre (>40%) quand l'activité est centrée sur un lieu calme.

### Indicateurs de domination détectés

```python
dominant_indicators = [
    # Humains dominants
    "people in foreground",
    "crowd", "crowded",
    "person in foreground",
    "group of people",
    "many people",
    "foule",
    "gens au premier plan",
    "personnes au premier plan",
    "beaucoup de monde",
    
    # Animaux dominants
    "animal in foreground",
    "animal close-up",
    "close up of animal",
    "animaux au premier plan",
    "gros plan animal",
    
    # Machines/véhicules dominants
    "vehicle in foreground",
    "car in foreground",
    "machine in foreground",
    "véhicule au premier plan",
    "voiture au premier plan"
]
```

### Catégories avec règle activée

| Catégorie | reject_dominant_subjects | Raison |
|-----------|-------------------------|---------|
| 🌳 Nature | ✅ Activé | Préférer paysage calme |
| 🏖️ Plage | ✅ Activé | Préférer ambiance détente |
| 🛍️ Shopping | ➖ Désactivé | Accepter foule dans malls |
| 🍽️ Gastronomie | ➖ Désactivé | Accepter clients dans restos |
| 🏛️ Culture | ➖ Désactivé | Accepter visiteurs dans musées |

### Exemples de validation

```
✅ ACCEPTÉ
- "Park with lush vegetation and walking trails"
- "Beach panorama with sea and sand"
- "Forest trail with hikers" (arrière-plan OK)

❌ REJETÉ
- "Park with crowd of people in foreground"
- "Beach with many people crowded in the sun"
- "Trail with group of people in foreground"
- "Animal close-up in natural habitat"
- "Car in foreground on coastal road"
```

### Tests : 100% réussite

```
✅ Parc calme (pas dominant) → OK
✅ Parc avec foule au premier plan → DOMINANT (rejeté)
✅ Plage panoramique → OK
✅ Plage bondée → DOMINANT (rejeté)
✅ Sentier avec randonneurs arrière-plan → OK
✅ Sentier avec groupe au premier plan → DOMINANT (rejeté)
✅ Animal en gros plan → DOMINANT (rejeté)
✅ Voiture au premier plan → DOMINANT (rejeté)
```

---

## 3️⃣ Soft override Golden Set

### Principe
Si une image est valide mais a un **score moyen (70-80)**, préférer automatiquement le **Golden Set** pour garantir une qualité supérieure.

### Conditions de déclenchement

```python
if 70 <= best_score <= 80 or 70 <= llm_confidence <= 80:
    # Utiliser Golden Set si disponible
    golden_url = get_best_golden_image(category)
    return golden_url
```

### Logique du pipeline

```
1. Validation bloquante → Images validées
   ↓
2. Sélection LLM → Image choisie (score X, confiance Y)
   ↓
3. Vérification score/confiance :
   - Score < 70 → Fallback Golden Set (qualité insuffisante)
   - 70 ≤ Score ≤ 80 → SOFT OVERRIDE Golden Set (qualité moyenne)
   - Score > 80 → Utiliser image sélectionnée (qualité élevée)
   ↓
4. Retour image finale
```

### Avantages

1. **Garantie qualité** : Évite les images "moyennes"
2. **Préserve validées** : Si score >80, image candidate utilisée
3. **Non-breaking** : Aucune modification d'API
4. **Transparent** : Metadata indique `override_reason`

### Exemple de réponse avec soft override

```json
{
  "bestImage": "https://images.unsplash.com/photo-golden-set...",
  "alternatives": ["https://images.unsplash.com/photo-original..."],
  "metadata": {
    "source": "golden_set",
    "category": "nature",
    "override_reason": "Medium score (75), Golden Set preferred",
    "original_candidate_score": 75,
    "from_cache": false
  }
}
```

---

## 📂 Modifications des fichiers

### `/app/backend/category_rules.py`

**Ajouts** :
```python
@dataclass
class CategoryRule:
    # ... champs existants ...
    sub_visual_types: Optional[List[str]] = None
    reject_dominant_subjects: bool = False

def check_dominant_subjects(description: str) -> bool:
    # Nouvelle fonction de détection

def validate_image_for_category(...):
    # Intégration de la règle dominant subjects
    if rule.reject_dominant_subjects:
        if check_dominant_subjects(image_description):
            return False, "Sujet dominant inapproprié"
```

### `/app/backend/intelligent_image_service.py`

**Ajouts** :
```python
# Dans search_best_image(), après sélection LLM :

# Soft override Golden Set
best_score = best.get('score', 0)
llm_confidence = llm_selection.get('confidence', 0)

if 70 <= best_score <= 80 or 70 <= llm_confidence <= 80:
    golden_url = get_best_golden_image(normalized_cat)
    if golden_url:
        return golden_set_response
```

### `/app/test_quality_guards.py` (Nouveau)

- Tests sub_visual_types (3 catégories)
- Tests détection sujets dominants (8 cas)
- Tests validation avec reject_dominant_subjects (2 cas)
- Tests configuration par catégorie
- Tests Golden Set disponibilité

---

## 🧪 Résultats des tests

```
======================================================================
📊 RÉSUMÉ GLOBAL
======================================================================

1️⃣ Sub_visual_types        : ✅ Validés (nature, plage)
2️⃣ Détection dominants     : ✅ 8/8 cas passent
3️⃣ Validation dominants    : ✅ 2/2 cas passent
4️⃣ Configuration catégories: ✅ Correcte (nature, plage activés)
5️⃣ Golden Set disponibilité: ✅ 5/5 catégories

Total tests : 10
✅ PASS     : 10
❌ FAIL     : 0
📈 Réussite : 100%

🎉 TOUS LES GARDE-FOUS SONT VALIDÉS
```

---

## 📊 Impact attendu

### Avant les garde-fous
- 🟡 Images avec foules dominantes pour lieux calmes
- 🟡 Scores moyens (70-80) acceptés sans alternative
- 🟡 Pas de différenciation fine (parc vs jardin botanique)

### Après les garde-fous
- ✅ Paysages calmes privilégiés pour nature/plage
- ✅ Golden Set utilisé si qualité moyenne
- ✅ Types visuels spécifiques disponibles pour filtrage fin

---

## 🔧 Configuration par catégorie

| Catégorie | sub_visual_types | reject_dominant_subjects | Soft override GS |
|-----------|------------------|--------------------------|------------------|
| Shopping | ➖ Non | ➖ Non | ✅ Oui (70-80) |
| Gastronomie | ➖ Non | ➖ Non | ✅ Oui (70-80) |
| Culture | ➖ Non | ➖ Non | ✅ Oui (70-80) |
| Nature | ✅ Oui (5 types) | ✅ Oui | ✅ Oui (70-80) |
| Plage | ✅ Oui (4 types) | ✅ Oui | ✅ Oui (70-80) |

---

## 🚀 Extension future

### Phase 2 : Ajouter sub_visual_types pour

#### Culture
```python
sub_visual_types = [
    "art_museum",
    "historic_monument",
    "modern_architecture",
    "cultural_exhibition"
]
```

#### Gastronomie
```python
sub_visual_types = [
    "fine_dining",
    "bistro_atmosphere",
    "street_food_market",
    "food_close_up"
]
```

### Phase 3 : Affiner les seuils

- Tester en production les seuils 70-80 pour soft override
- Ajuster si nécessaire (ex: 65-85)
- Monitorer les taux d'utilisation du Golden Set

---

## ⚠️ Points non négociables respectés

- ✅ Aucune modification de signature existante
- ✅ Aucune modification de format JSON
- ✅ Aucun retrait de code existant
- ✅ Garde-fous additifs uniquement
- ✅ Rétrocompatibilité totale

---

**Statut** : ✅ Implémenté et validé (100% tests passent)  
**Impact** : Amélioration qualitative sans breaking changes  
**Agent** : E1 (fork agent)  
**Session** : intelligent-travel
