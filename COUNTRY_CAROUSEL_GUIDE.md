# 🌍 Guide du Système de Carrousel par Pays

## Vue d'ensemble

Pour les villes qui ne font pas partie du top 50, le système utilise maintenant un **carrousel d'images basé sur le pays** au lieu de chercher des images spécifiques à la ville. Ce système fournit 5-8 images emblématiques pré-sélectionnées pour chaque pays.

## Utilisation de l'API

### Endpoint

```
GET /api/country-carousel/{country}
```

### Paramètres

- **country** : Nom du pays (français ou anglais)
  - Exemples : `france`, `italie`, `italy`, `spain`, `allemagne`, `germany`, etc.

### Exemple de requête

```bash
curl "http://localhost:8001/api/country-carousel/france"
```

### Réponse

```json
{
  "country": "France",
  "images": [
    {
      "title": "Tour Eiffel - Paris",
      "url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=800",
      "category": "monument"
    },
    {
      "title": "Château de Chambord - Loire",
      "url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800",
      "category": "architecture"
    },
    ...
  ],
  "count": 6
}
```

## Pays disponibles

Actuellement configurés :
- 🇫🇷 France
- 🇮🇹 Italie
- 🇪🇸 Espagne
- 🇩🇪 Allemagne
- 🇬🇧 Royaume-Uni
- 🇵🇹 Portugal
- 🇬🇷 Grèce
- 🇳🇱 Pays-Bas
- 🇯🇵 Japon
- 🇺🇸 États-Unis

## Caching sur Cloudinary (Recommandé)

### Pourquoi cacher sur Cloudinary ?

1. **Performance** : Cloudinary est optimisé pour la distribution d'images (CDN global)
2. **Transformation** : Possibilité d'appliquer des transformations automatiques (resize, crop, format)
3. **Fiabilité** : Évite les problèmes de liens Unsplash qui peuvent expirer
4. **Branding** : Les URLs sont sur votre domaine Cloudinary

### Étapes pour cacher les images

#### 1. Préparer le script d'upload

Créer un fichier `upload_carousel_to_cloudinary.py` :

```python
import os
import cloudinary
import cloudinary.uploader
from country_carousel_data import COUNTRY_CAROUSELS

# Configuration Cloudinary
cloudinary.config(
    cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME'),
    api_key=os.getenv('CLOUDINARY_API_KEY'),
    api_secret=os.getenv('CLOUDINARY_API_SECRET')
)

def upload_all_carousels():
    """Upload toutes les images de carrousel sur Cloudinary"""
    
    for country_key, country_data in COUNTRY_CAROUSELS.items():
        print(f"\n🌍 Uploading carousel for {country_data['name']}...")
        
        for i, image in enumerate(country_data['images']):
            try:
                # Générer un public_id unique
                public_id = f"country_carousels/{country_key}/{i+1}_{image['category']}"
                
                # Upload vers Cloudinary
                result = cloudinary.uploader.upload(
                    image['url'],
                    public_id=public_id,
                    folder='country_carousels',
                    overwrite=True,
                    transformation=[
                        {'width': 1200, 'height': 800, 'crop': 'fill'},
                        {'quality': 'auto:best'}
                    ]
                )
                
                # Mettre à jour l'URL dans le dictionnaire
                new_url = result['secure_url']
                print(f"  ✅ {image['title']}: {new_url}")
                
                # Vous pouvez maintenant mettre à jour le fichier country_carousel_data.py
                # avec les nouvelles URLs Cloudinary
                
            except Exception as e:
                print(f"  ❌ Erreur pour {image['title']}: {e}")

if __name__ == "__main__":
    upload_all_carousels()
```

#### 2. Exécuter le script

```bash
cd /app/backend
python3 upload_carousel_to_cloudinary.py
```

#### 3. Mettre à jour le fichier de données

Une fois les images uploadées sur Cloudinary, mettez à jour les URLs dans `country_carousel_data.py` en remplaçant les URLs Unsplash par les URLs Cloudinary :

```python
"france": {
    "name": "France",
    "images": [
        {
            "title": "Tour Eiffel - Paris",
            "url": "https://res.cloudinary.com/VOTRE_CLOUD/image/upload/country_carousels/france/1_monument",
            "category": "monument"
        },
        ...
    ]
}
```

## Ajouter de nouveaux pays

### 1. Éditer `country_carousel_data.py`

Ajouter une nouvelle entrée dans le dictionnaire `COUNTRY_CAROUSELS` :

```python
"belgium": {
    "name": "Belgique",
    "images": [
        {
            "title": "Atomium - Bruxelles",
            "url": "https://images.unsplash.com/photo-...",
            "category": "monument"
        },
        {
            "title": "Grand-Place - Bruxelles",
            "url": "https://images.unsplash.com/photo-...",
            "category": "architecture"
        },
        ...
    ]
}
```

### 2. Ajouter le mapping dans la fonction `normalize_country_name()`

```python
mappings = {
    ...
    "belgique": "belgium",
    "belgium": "belgium",
    ...
}
```

### 3. Sélectionner de bonnes images

**Critères de sélection** :
- ✅ Images emblématiques reconnaissables du pays
- ✅ Haute qualité (minimum 1200x800)
- ✅ Diversité : monuments, nature, architecture
- ✅ Pas de personnes en gros plan
- ✅ Pas de texte visible
- ❌ Éviter les images génériques
- ❌ Éviter les clichés touristiques excessifs

**Sources recommandées** :
- Unsplash : `https://unsplash.com/s/photos/[pays]+[monument]`
- Pexels : `https://www.pexels.com/search/[pays]+[monument]/`

### 4. Tester

```bash
curl "http://localhost:8001/api/country-carousel/belgique"
```

## Intégration Frontend

### Utilisation dans React

```javascript
const CountryCarousel = ({ country }) => {
  const [carousel, setCarousel] = useState(null);
  
  useEffect(() => {
    const fetchCarousel = async () => {
      try {
        const response = await axios.get(`${API}/country-carousel/${country}`);
        setCarousel(response.data);
      } catch (error) {
        console.error('Erreur chargement carrousel:', error);
      }
    };
    
    if (country) {
      fetchCarousel();
    }
  }, [country]);
  
  if (!carousel) return null;
  
  return (
    <div className="country-carousel">
      <h2>Découvrez {carousel.country}</h2>
      <div className="carousel-images">
        {carousel.images.map((image, idx) => (
          <div key={idx} className="carousel-item">
            <img src={image.url} alt={image.title} />
            <p>{image.title}</p>
          </div>
        ))}
      </div>
    </div>
  );
};
```

### Détection automatique du pays

```javascript
// Dans votre composant de résultats d'activités
const isTopCity = TOP_50_CITIES.includes(cityName);

if (!isTopCity) {
  // Extraire le pays depuis la destination
  const country = destination.split(',')[1]?.trim() || '';
  
  // Utiliser le carrousel par pays
  <CountryCarousel country={country} />
}
```

## Performance et Optimisations

### Préchargement

Pour améliorer la performance, vous pouvez précharger les carrousels des pays les plus demandés :

```javascript
// Précharger les top 5 pays
const TOP_COUNTRIES = ['france', 'italy', 'spain', 'germany', 'usa'];

useEffect(() => {
  TOP_COUNTRIES.forEach(country => {
    axios.get(`${API}/country-carousel/${country}`);
  });
}, []);
```

### Cache navigateur

Les réponses de l'API sont cachables. Configurer le cache HTTP :

```python
@api_router.get("/country-carousel/{country}")
async def get_country_carousel(country: str, response: Response):
    response.headers["Cache-Control"] = "public, max-age=86400"  # 24 heures
    # ...
```

## Maintenance

### Mise à jour des images

1. Éditer `country_carousel_data.py`
2. Uploader sur Cloudinary si nécessaire
3. Redémarrer le backend : `sudo supervisorctl restart backend`
4. Tester le nouvel endpoint

### Monitoring

Vérifier régulièrement :
- ✅ Toutes les URLs d'images sont accessibles
- ✅ Les images Cloudinary sont correctement transformées
- ✅ Les temps de réponse sont acceptables (<100ms)

## Troubleshooting

### Erreur 404 "No carousel available"

**Cause** : Le pays n'est pas dans la base de données ou le nom n'est pas reconnu.

**Solution** :
1. Vérifier que le pays est dans `COUNTRY_CAROUSELS`
2. Vérifier le mapping dans `normalize_country_name()`

### Images ne se chargent pas

**Cause** : URLs Unsplash expirées ou bloquées.

**Solution** : Uploader les images sur Cloudinary (voir section Caching).

### Performances lentes

**Cause** : Images trop lourdes ou non optimisées.

**Solution** :
1. Utiliser Cloudinary avec transformations
2. Activer le cache HTTP
3. Utiliser un CDN

## Roadmap

### Prochaines améliorations

- [ ] Auto-détection de la langue pour les titres
- [ ] Support de plus de pays (objectif : 50+)
- [ ] Carrousels saisonniers (ex: cerisiers au Japon au printemps)
- [ ] Intégration avec le système "Intelligent Image System"
- [ ] Analytics sur les pays les plus consultés
