# 🤖 Configuration de la Génération Automatique Hebdomadaire

## 📋 Vue d'ensemble

Ce système génère automatiquement **2 articles de blog** chaque dimanche à 10:00 UTC :
1. **Article sur la destination la plus vue** (7 derniers jours)
2. **Article sur l'activité la plus populaire** (7 derniers jours)

Chaque article est généré en **4 langues** (FR, EN, ES, DE) = **8 articles au total** par semaine.

---

## ✅ Configuration GitHub Actions

### Étape 1 : Ajouter les Secrets GitHub

Allez dans **Settings → Secrets and variables → Actions** de votre dépôt GitHub et ajoutez :

| Secret Name | Valeur | Description |
|------------|--------|-------------|
| `BACKEND_URL` | `https://travel-load-enhance.preview.emergentagent.com` | URL de votre backend (sans slash final) |
| `WEEKLY_GENERATION_TOKEN` | `TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh` | Token de sécurité (64 caractères) |

### Étape 2 : Activer GitHub Actions

1. Le fichier `.github/workflows/weekly-blog-generation.yml` est déjà configuré
2. Poussez votre code sur GitHub
3. Allez dans l'onglet **Actions** de votre dépôt
4. Le workflow sera automatiquement activé

### Étape 3 : Tester manuellement

1. Allez dans **Actions → Weekly Blog Article Generation**
2. Cliquez sur **Run workflow**
3. Vérifiez les logs pour confirmer que la génération fonctionne

---

## 🔐 Sécurité

### Token de Production

Le token actuel est **déjà sécurisé** (64 caractères) :
```
TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh
```

**⚠️ Important :**
- Ne partagez **JAMAIS** ce token publiquement
- Il est stocké dans `/app/backend/.env` (fichier non versionné)
- Utilisez toujours les **GitHub Secrets** pour le CI/CD

### Renouveler le Token

Pour générer un nouveau token :
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Puis mettez à jour :
1. `/app/backend/.env` → `WEEKLY_GENERATION_TOKEN`
2. GitHub Secrets → `WEEKLY_GENERATION_TOKEN`

---

## 🧪 Tester l'Endpoint Manuellement

### Avec curl
```bash
curl -X POST "https://travel-load-enhance.preview.emergentagent.com/api/blog/auto-generate-weekly?token=TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh"
```

### Réponse attendue
```json
{
  "success": true,
  "message": "Weekly articles generated successfully! 8 articles created.",
  "details": [
    "✅ Destination: Paris, France (4 articles)",
    "✅ Activity: Visite guidée du Louvre (4 articles)"
  ],
  "top_destination": {
    "destination": "Paris, France",
    "views": 125
  },
  "top_activity": {
    "activity_id": "activity_001",
    "activity_title": "Visite guidée du Louvre",
    "destination": "Paris, France",
    "views": 72
  }
}
```

---

## 📊 Surveillance

### Vérifier les articles générés

```bash
# Articles en français
curl "https://travel-load-enhance.preview.emergentagent.com/api/blog/published?language=fr&limit=10"

# Filtrer les articles auto-générés
curl -s "https://travel-load-enhance.preview.emergentagent.com/api/blog/published?language=fr&limit=50" | \
  python3 -c "import json, sys; data=json.load(sys.stdin); auto=[p for p in data['posts'] if p.get('is_auto_generated')]; print(f'Auto-generated: {len(auto)}'); [print(f\"  - {p['title']}\") for p in auto[:10]]"
```

### Logs GitHub Actions

- Allez dans **Actions → Weekly Blog Article Generation**
- Cliquez sur la dernière exécution
- Consultez les logs pour voir :
  - Articles générés
  - Destinations et activités sélectionnées
  - Erreurs éventuelles

---

## 🔄 Planification Alternative

Si vous ne souhaitez pas utiliser GitHub Actions, voici d'autres options :

### Option 1 : Vercel Cron (si déployé sur Vercel)

Ajoutez à `vercel.json` :
```json
{
  "crons": [{
    "path": "/api/blog/auto-generate-weekly?token=YOUR_TOKEN",
    "schedule": "0 10 * * 0"
  }]
}
```

### Option 2 : Service Cron externe (cron-job.org)

1. Créez un compte sur https://cron-job.org
2. Ajoutez une nouvelle tâche :
   - **URL** : `https://travel-load-enhance.preview.emergentagent.com/api/blog/auto-generate-weekly?token=YOUR_TOKEN`
   - **Méthode** : POST
   - **Schedule** : Tous les dimanches à 10:00
   - **Timezone** : UTC

### Option 3 : Serveur Linux (crontab)

```bash
# Éditer crontab
crontab -e

# Ajouter cette ligne
0 10 * * 0 curl -X POST "https://travel-load-enhance.preview.emergentagent.com/api/blog/auto-generate-weekly?token=YOUR_TOKEN"
```

---

## 📝 Architecture Technique

### Fichiers impliqués

| Fichier | Rôle |
|---------|------|
| `/app/backend/routes/blog.py` | Endpoint POST `/api/blog/auto-generate-weekly` |
| `/app/backend/services/weeklyArticleGenerator.py` | Logique de génération (async) |
| `/app/backend/routes/analytics.py` | Tracking des vues (destination/activité) |
| `/app/backend/seed_analytics_test_data.py` | Données de test pour analytics |

### Flux de génération

1. **Récupération des analytics** (7 derniers jours)
   - Destination la plus vue
   - Activité la plus populaire

2. **Sélection des auteurs** (2 auteurs aléatoires)

3. **Génération avec EmergentLLM** (GPT-4o-mini)
   - Rédaction en français
   - Traduction EN, ES, DE

4. **Images Unsplash** (API)

5. **Sauvegarde MongoDB**
   - 8 articles (4 langues × 2 types)
   - Status : `published`
   - Flag : `is_auto_generated: true`

---

## 🐛 Dépannage

### Erreur 403 : Invalid generation token
- Vérifiez que le token dans GitHub Secrets correspond à `.env`
- Le token doit être exact (sensible à la casse)

### Erreur 500 : Generation failed
- Vérifiez les logs backend : `tail -f /var/log/supervisor/backend.*.log`
- Causes communes :
  - EMERGENT_LLM_KEY invalide ou épuisé
  - Base de données MongoDB non accessible
  - Pas assez d'auteurs dans la collection `blog_authors`

### Aucun article généré
- Assurez-vous que la collection `analytics` contient des données
- Utilisez `/app/backend/seed_analytics_test_data.py` pour créer des données de test

### Articles en double
- Vérifiez la collection `blog_posts` dans MongoDB
- Supprimez les articles en double manuellement ou ajoutez une logique de déduplication

---

## 📚 Ressources

- [Documentation GitHub Actions](https://docs.github.com/en/actions)
- [Cron Syntax](https://crontab.guru/)
- [EmergentLLM Documentation](https://docs.emergent.com)
- [Unsplash API](https://unsplash.com/developers)

---

## ✅ Checklist de Configuration

- [ ] Token de sécurité remplacé par un token 64 caractères
- [ ] Secrets GitHub configurés (`BACKEND_URL`, `WEEKLY_GENERATION_TOKEN`)
- [ ] Workflow GitHub Actions activé
- [ ] Test manuel effectué (Run workflow)
- [ ] Collection `blog_authors` contient au moins 2 auteurs
- [ ] Collection `analytics` contient des données de vue
- [ ] Monitoring configuré (notifications en cas d'échec)

---

**Date de création** : 2025-01-XX  
**Version** : 1.0  
**Auteur** : TTT Development Team
