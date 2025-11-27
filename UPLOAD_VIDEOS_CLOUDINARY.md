# 📹 Guide : Uploader les Vidéos de Globe dans Cloudinary

## 🎯 Objectif

Remplacer la vidéo temporaire par vos propres vidéos spécifiques à chaque continent.

## 📁 Structure Requise dans Cloudinary

Vous devez créer un dossier `loading_globes/` et y uploader 6 vidéos :

```
loading_globes/
├── europe.mp4          # Vidéo du globe centré sur l'Europe
├── america.mp4         # Vidéo du globe centré sur l'Amérique
├── asia.mp4            # Vidéo du globe centré sur l'Asie
├── oceania.mp4         # Vidéo du globe centré sur l'Océanie
├── africa.mp4          # Vidéo du globe centré sur l'Afrique
└── earth_generic.mp4   # Vidéo générique (fallback)
```

## 🔧 Comment Uploader dans Cloudinary

### Option 1 : Interface Web Cloudinary

1. Connectez-vous à https://cloudinary.com/console
2. Allez dans **Media Library**
3. Créez un dossier `loading_globes`
4. Uploadez vos 6 vidéos MP4 dans ce dossier
5. **Important** : Nommez-les EXACTEMENT comme ci-dessus

### Option 2 : Upload via API (Python)

```python
import cloudinary
import cloudinary.uploader

cloudinary.config(
    cloud_name='dtzdckq9h',
    api_key='351834271255338',
    api_secret='w01H6lMtVVj5bWoZ52d80r2hHiQ'
)

# Upload des vidéos
videos = [
    ('europe.mp4', '/chemin/vers/votre/video_europe.mp4'),
    ('america.mp4', '/chemin/vers/votre/video_america.mp4'),
    ('asia.mp4', '/chemin/vers/votre/video_asia.mp4'),
    ('oceania.mp4', '/chemin/vers/votre/video_oceania.mp4'),
    ('africa.mp4', '/chemin/vers/votre/video_africa.mp4'),
    ('earth_generic.mp4', '/chemin/vers/votre/video_generic.mp4'),
]

for public_id, file_path in videos:
    result = cloudinary.uploader.upload(
        file_path,
        resource_type="video",
        public_id=f"loading_globes/{public_id.replace('.mp4', '')}",
        overwrite=True
    )
    print(f"✅ Uploaded: {result['secure_url']}")
```

## ✅ Vérification

Une fois uploadées, vos vidéos seront accessibles à ces URLs :

- Europe: `https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/europe.mp4`
- America: `https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/america.mp4`
- Asia: `https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/asia.mp4`
- Oceania: `https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/oceania.mp4`
- Africa: `https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/africa.mp4`

## 🔄 Activation dans le Code

Une fois vos vidéos uploadées, modifiez le fichier `/app/backend/loading_intelligence_service.py` ligne 175-195 :

```python
# AVANT (avec fallback temporaire)
fallback_url = "https://res.cloudinary.com/demo/video/upload/v1690476958/samples/sea-turtle.mp4"
return fallback_url

# APRÈS (avec vos vidéos)
return video_url  # Utilise directement l'URL Cloudinary de votre compte
```

## 📊 Recommandations pour les Vidéos

- **Format** : MP4 (H.264)
- **Résolution** : 1920x1080 ou 1280x720
- **Durée** : 8-10 secondes (en boucle)
- **Poids** : < 5 MB par vidéo (pour un chargement rapide)
- **Contenu** : Globe terrestre en rotation, centré sur le continent concerné

## 🎬 État Actuel

**Vidéo temporaire utilisée** : Vidéo de tortue de mer (démo Cloudinary)
- ✅ Fonctionne pour tous les continents
- ⚠️ N'est pas spécifique au continent
- 🎯 À remplacer par vos vidéos personnalisées

## 📝 Notes

- Le système détecte automatiquement le continent de la ville recherchée
- La vidéo correspondante sera affichée pendant les 8 premières secondes du chargement
- Ensuite, transition automatique vers le carousel de 10 photos de la ville
