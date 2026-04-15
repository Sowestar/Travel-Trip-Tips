# 🔧 FIX GITHUB ACTIONS CRON JOB - Weekly Blog Generation

## ❌ PROBLÈME ACTUEL

Le cron job échoue avec l'erreur :
```
❌ Backend is not accessible at ***
```

**Cause** : Le secret `BACKEND_URL` dans GitHub n'est pas configuré ou pointe vers une URL incorrecte.

---

## ✅ SOLUTION - Configuration des Secrets GitHub

### Étape 1 : Accéder aux Secrets GitHub

1. Aller sur votre repository : `https://github.com/Sowestar/TTT-prod-GoToMarket`
2. Cliquer sur **Settings** (en haut)
3. Dans le menu de gauche, cliquer sur **Secrets and variables** → **Actions**
4. Cliquer sur **New repository secret**

### Étape 2 : Configurer BACKEND_URL

**Nom du secret** : `BACKEND_URL`

**Valeur** : L'URL de votre backend en production (PAS l'URL preview)

**Options possibles** :

#### Option A : URL de Production Emergent
```
https://www.traveltripntips.com
```
⚠️ **Important** : Sans le `/api` à la fin !

#### Option B : URL Custom (si vous avez un domaine propre)
```
https://api.votre-domaine.com
```

#### Option C : URL Preview (temporaire, pour test uniquement)
```
https://seo-migration-prod.preview.emergentagent.com
```
⚠️ **Attention** : Les URLs preview peuvent changer après redéploiement !

### Étape 3 : Configurer WEEKLY_GENERATION_TOKEN

**Nom du secret** : `WEEKLY_GENERATION_TOKEN`

**Valeur** : Token de sécurité pour l'endpoint de génération

**Comment obtenir le token ?**
1. Générer un token sécurisé :
   ```bash
   # Sur votre machine locale
   openssl rand -hex 32
   ```
2. Copier le token généré (ex: `a1b2c3d4e5f6...`)
3. L'ajouter comme secret GitHub

**Puis ajouter ce token dans votre backend `.env` :**
```bash
# Dans /app/backend/.env
WEEKLY_GENERATION_TOKEN=a1b2c3d4e5f6...
```

---

## 🔍 VÉRIFICATION POST-CONFIGURATION

### Test Manuel du Workflow

1. Aller sur **Actions** dans votre repo GitHub
2. Cliquer sur "Weekly Blog Article Generation"
3. Cliquer sur **Run workflow** (bouton à droite)
4. Sélectionner la branche `main` ou `master`
5. Cliquer sur **Run workflow**
6. Observer les logs pour vérifier que ça fonctionne

### Test Local avec cURL

Avant de configurer GitHub, testez votre endpoint localement :

```bash
# Test 1: Health check
curl -s "https://www.traveltripntips.com/api/health"

# Devrait retourner:
# {"status": "healthy", "timestamp": "..."}

# Test 2: Génération d'articles (avec votre token)
curl -X POST "https://www.traveltripntips.com/api/blog/auto-generate-weekly?token=VOTRE_TOKEN" \
  -H "Content-Type: application/json" \
  -s

# Devrait retourner:
# {"status": "success", "articles_created": 3, ...}
```

---

## 🚀 AMÉLIORATIONS DU WORKFLOW

J'ai créé une version améliorée du workflow avec :
- Meilleure gestion des erreurs
- Retry automatique en cas d'échec temporaire
- Logs plus détaillés
- Notification Slack optionnelle

**Fichier mis à jour** : `/app/.github/workflows/weekly-blog-generation-improved.yml`

### Nouvelles fonctionnalités :

1. **Retry automatique** : 3 tentatives si le backend est temporairement indisponible
2. **Timeout intelligent** : 5 minutes max pour la génération
3. **Logs détaillés** : Affiche le nombre d'articles créés
4. **Fallback** : Continue même si un article échoue
5. **Notification Slack** (optionnel) : Alerte en cas d'échec

---

## 📋 CHECKLIST DE DÉPLOIEMENT

### Configuration GitHub Secrets

- [ ] `BACKEND_URL` configuré (ex: `https://www.traveltripntips.com`)
- [ ] `WEEKLY_GENERATION_TOKEN` configuré (token 64 caractères)
- [ ] (Optionnel) `SLACK_WEBHOOK_URL` pour notifications

### Configuration Backend `.env`

- [ ] `WEEKLY_GENERATION_TOKEN` ajouté dans `/app/backend/.env`
- [ ] Redémarrage backend après ajout du token :
  ```bash
  sudo supervisorctl restart backend
  ```

### Vérification Endpoint Backend

- [ ] `/api/health` accessible publiquement
- [ ] `/api/blog/auto-generate-weekly` existe et fonctionne
- [ ] Token validé correctement dans le backend

### Test du Workflow

- [ ] Test manuel depuis GitHub Actions (Run workflow)
- [ ] Vérifier logs : aucune erreur
- [ ] Vérifier MongoDB : nouveaux articles créés
- [ ] Vérifier sitemap : nouveaux articles indexés

---

## 🐛 TROUBLESHOOTING

### Problème 1 : "Backend is not accessible"

**Causes possibles** :
1. URL incorrecte dans le secret `BACKEND_URL`
2. Backend down ou en maintenance
3. Firewall bloquant les IPs GitHub Actions
4. Endpoint `/api/health` n'existe pas

**Solution** :
```bash
# Tester l'URL manuellement
curl -v "https://www.traveltripntips.com/api/health"

# Vérifier que le backend est up
curl "https://www.traveltripntips.com/api/health"
```

### Problème 2 : "401 Unauthorized" ou "403 Forbidden"

**Cause** : Token invalide ou manquant

**Solution** :
1. Vérifier que `WEEKLY_GENERATION_TOKEN` est configuré dans GitHub
2. Vérifier que le même token est dans `/app/backend/.env`
3. Redémarrer le backend après modification

### Problème 3 : "Timeout" ou "504 Gateway Timeout"

**Cause** : La génération prend trop de temps (> 5 min)

**Solution** :
1. Augmenter le timeout dans le workflow (ligne 41)
2. Optimiser la génération d'articles côté backend
3. Générer moins d'articles à la fois

### Problème 4 : "Database error"

**Cause** : MongoDB n'a pas assez de données pour générer les articles

**Solution** :
1. Vérifier que MongoDB a des destinations populaires
2. Vérifier que le service de génération a accès aux API (Groq, OpenAI, etc.)
3. Vérifier les logs backend pour plus de détails

---

## 📊 MONITORING

### Logs GitHub Actions

Les logs sont disponibles dans :
`https://github.com/Sowestar/TTT-prod-GoToMarket/actions`

### Logs Backend

Sur le serveur :
```bash
# Logs backend
tail -f /var/log/supervisor/backend.*.log | grep "auto-generate-weekly\|blog"

# Logs MongoDB
tail -f /var/log/mongodb/mongod.log
```

### Vérifier les Articles Générés

```bash
# Compter les articles créés cette semaine
python3 << 'PYEOF'
from pymongo import MongoClient
from datetime import datetime, timedelta, timezone
import os

mongo_url = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
client = MongoClient(mongo_url)
db = client.get_database()

# Articles des 7 derniers jours
week_ago = datetime.now(timezone.utc) - timedelta(days=7)
count = db.blog_posts.count_documents({
    "created_at": {"$gte": week_ago.isoformat()},
    "status": "published"
})

print(f"Articles créés cette semaine : {count}")
client.close()
PYEOF
```

---

## 🔐 SÉCURITÉ

### Token de Génération

⚠️ **Important** : Le token doit être :
- **Sécurisé** : Minimum 32 caractères hexadécimaux
- **Secret** : Ne jamais le commiter dans Git
- **Unique** : Différent des autres tokens de l'application
- **Rotatif** : Changer tous les 3-6 mois

### Endpoint Protection

L'endpoint `/api/blog/auto-generate-weekly` doit :
- ✅ Vérifier le token avant de générer
- ✅ Rate limiting (max 1 appel par heure)
- ✅ Logs détaillés de toutes les tentatives
- ✅ Retourner 401 si token invalide

---

## 📅 PLANNING DES ARTICLES

### Cron Schedule Actuel
```yaml
cron: '0 10 * * 0'  # Tous les dimanches à 10:00 UTC
```

**Conversion en heure française** :
- Hiver (UTC+1) : 11:00
- Été (UTC+2) : 12:00

### Modifier le Planning

Pour changer l'heure/jour de génération, modifier le cron :

```yaml
# Exemples de cron expressions
'0 10 * * 0'   # Dimanche 10:00 UTC
'0 8 * * 1'    # Lundi 08:00 UTC
'0 12 * * 3'   # Mercredi 12:00 UTC
'0 20 * * 5'   # Vendredi 20:00 UTC
'0 6 * * 1,4'  # Lundi et Jeudi 06:00 UTC
```

**Outil pour tester** : https://crontab.guru/

---

## ✅ RÉSUMÉ DES ACTIONS NÉCESSAIRES

### Actions Immédiates (pour l'utilisateur)

1. **Configurer les secrets GitHub** :
   - `BACKEND_URL` = `https://www.traveltripntips.com`
   - `WEEKLY_GENERATION_TOKEN` = (générer un token sécurisé)

2. **Ajouter le token dans backend/.env** :
   ```bash
   WEEKLY_GENERATION_TOKEN=votre_token_genere
   ```

3. **Redémarrer le backend** :
   ```bash
   sudo supervisorctl restart backend
   ```

4. **Tester manuellement** :
   - Aller sur GitHub Actions
   - Cliquer "Run workflow"
   - Vérifier que ça fonctionne

### Actions Optionnelles

5. Configurer notification Slack (optionnel)
6. Ajuster l'heure du cron si besoin
7. Activer monitoring avec logs agrégés

---

## 📞 SUPPORT

Si le problème persiste après ces étapes :

1. **Vérifier les logs GitHub Actions** (capture d'écran)
2. **Tester l'endpoint manuellement** avec curl
3. **Vérifier les logs backend** pour erreurs
4. **Contacter le support** avec les logs complets

**Logs à fournir** :
- Logs GitHub Actions (capture d'écran complète)
- Logs backend (`tail -n 100 /var/log/supervisor/backend.*.log`)
- Configuration des secrets (sans révéler les valeurs)
