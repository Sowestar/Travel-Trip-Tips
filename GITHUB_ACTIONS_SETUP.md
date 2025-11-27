# ⚙️ Configuration GitHub Actions - Guide Complet

## 📋 Prérequis

- Un compte GitHub
- Un dépôt GitHub pour votre projet TTT
- Accès aux **Settings** du dépôt

---

## 🚀 Étape 1 : Pousser le Code sur GitHub

Si ce n'est pas déjà fait, poussez votre code sur GitHub :

```bash
cd /app

# Initialiser git si nécessaire
git init

# Ajouter tous les fichiers
git add .

# Commit
git commit -m "Add weekly blog generation system with GitHub Actions"

# Ajouter votre remote GitHub
git remote add origin https://github.com/VOTRE-USERNAME/VOTRE-REPO.git

# Pousser
git push -u origin main
```

---

## 🔐 Étape 2 : Ajouter les Secrets GitHub

### Accéder aux Secrets

1. Allez sur votre dépôt GitHub
2. Cliquez sur **Settings** (⚙️ en haut à droite)
3. Dans le menu de gauche, allez dans **Secrets and variables** → **Actions**
4. Cliquez sur **New repository secret**

### Secret 1 : BACKEND_URL

```
Name: BACKEND_URL
Value: https://travel-load-enhance.preview.emergentagent.com
```

**⚠️ Important** : Pas de slash `/` à la fin de l'URL !

![Screenshot 1](https://i.imgur.com/example1.png)

### Secret 2 : WEEKLY_GENERATION_TOKEN

```
Name: WEEKLY_GENERATION_TOKEN
Value: TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh
```

**🔒 Sécurité** : Ce token est unique et sécurisé (64 caractères). Ne le partagez jamais publiquement.

![Screenshot 2](https://i.imgur.com/example2.png)

### Vérification

Après avoir ajouté les 2 secrets, vous devriez voir :

```
Repository secrets
┌────────────────────────────┬──────────────────────┐
│ Name                       │ Last updated         │
├────────────────────────────┼──────────────────────┤
│ BACKEND_URL                │ now                  │
│ WEEKLY_GENERATION_TOKEN    │ now                  │
└────────────────────────────┴──────────────────────┘
```

---

## ✅ Étape 3 : Vérifier le Workflow

Le fichier `.github/workflows/weekly-blog-generation.yml` est déjà créé et configuré :

```yaml
name: Weekly Blog Article Generation

on:
  schedule:
    - cron: '0 10 * * 0'  # Tous les dimanches à 10:00 UTC
  workflow_dispatch:      # Permet le déclenchement manuel

jobs:
  generate-weekly-articles:
    runs-on: ubuntu-latest
    
    steps:
      - name: 📝 Generate Weekly Blog Articles
        run: |
          # Appel à l'endpoint de génération
          response=$(curl -X POST \
            "${{ secrets.BACKEND_URL }}/api/blog/auto-generate-weekly?token=${{ secrets.WEEKLY_GENERATION_TOKEN }}" \
            -H "Content-Type: application/json" \
            -w "\n%{http_code}" \
            -s)
          
          # Extraction du code HTTP et du body
          http_code=$(echo "$response" | tail -n1)
          body=$(echo "$response" | sed '$d')
          
          # Affichage
          echo "📊 HTTP Status: $http_code"
          echo "📄 Response: $body"
          
          # Validation
          if [ "$http_code" -eq 200 ]; then
            echo "✅ Weekly articles generated successfully!"
            echo "$body" | python3 -m json.tool
          else
            echo "❌ Generation failed with status $http_code"
            exit 1
          fi
      
      - name: 📧 Notify on Failure
        if: failure()
        run: |
          echo "⚠️ Weekly article generation has failed!"
```

### Planification du Cron

Le workflow est configuré pour s'exécuter :
- **Automatiquement** : Tous les dimanches à 10:00 UTC
- **Manuellement** : Via l'interface GitHub Actions

**Conversion UTC → Heure locale** :
- 10:00 UTC = 11:00 CET (Paris, hiver)
- 10:00 UTC = 12:00 CEST (Paris, été)

---

## 🧪 Étape 4 : Test Manuel du Workflow

### 4.1 Accéder aux Actions

1. Allez sur votre dépôt GitHub
2. Cliquez sur l'onglet **Actions** (▶️)
3. Vous devriez voir le workflow **"Weekly Blog Article Generation"**

![Actions Tab](https://i.imgur.com/example3.png)

### 4.2 Exécuter Manuellement

1. Cliquez sur **"Weekly Blog Article Generation"** dans la liste
2. Cliquez sur **"Run workflow"** (bouton bleu à droite)
3. Sélectionnez la branche (généralement `main`)
4. Cliquez sur **"Run workflow"** (confirmer)

![Run Workflow](https://i.imgur.com/example4.png)

### 4.3 Vérifier les Logs

1. Un nouveau workflow va apparaître avec un statut 🟡 (en cours)
2. Cliquez dessus pour voir les détails
3. Cliquez sur le job **"generate-weekly-articles"**
4. Vous verrez les logs en temps réel :

```
📝 Generate Weekly Blog Articles
  📊 HTTP Status: 200
  📄 Response: {"success":true,"message":"Weekly articles generated successfully! 8 articles created.","details":["✅ Destination: Paris, France (4 articles)","✅ Activity: Visite guidée du Louvre (4 articles)"]}
  ✅ Weekly articles generated successfully!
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

### 4.4 Résultat Attendu

- ✅ Statut : **Success** (coche verte)
- ✅ Durée : 2-3 minutes
- ✅ 8 articles créés (4 destination + 4 activité)

Si tout est vert → **Félicitations !** 🎉 Le système fonctionne parfaitement.

---

## 🔔 Étape 5 : Configuration des Notifications (Optionnel)

Pour recevoir des emails en cas d'échec du workflow :

1. Allez dans **Settings** → **Notifications**
2. Cochez **"Actions"** dans la section **Email notifications**
3. Vous recevrez un email automatique si le workflow échoue

Ou utilisez un service comme Slack/Discord :

```yaml
- name: Notify Slack on Failure
  if: failure()
  uses: slackapi/slack-github-action@v1.24.0
  with:
    webhook-url: ${{ secrets.SLACK_WEBHOOK_URL }}
    payload: |
      {
        "text": "⚠️ Weekly blog generation failed! Check logs: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}"
      }
```

---

## 📊 Étape 6 : Vérifier les Articles Générés

Après chaque exécution réussie, vérifiez que les articles sont bien créés :

```bash
# Via curl
curl "https://travel-load-enhance.preview.emergentagent.com/api/blog/published?language=fr&limit=10"

# Ou via navigateur
https://travel-load-enhance.preview.emergentagent.com/blog
```

Vous devriez voir les 2 nouveaux articles (destination + activité) en tête de liste.

---

## 🗓️ Planification Automatique

Le workflow est configuré pour s'exécuter **automatiquement tous les dimanches à 10:00 UTC**.

### Calendrier Prévisionnel (Janvier 2025)

| Date | Jour | Heure UTC | Heure Paris (CET) | Statut |
|------|------|-----------|-------------------|--------|
| 19/01 | Dimanche | 10:00 | 11:00 | ⏳ Prochain |
| 26/01 | Dimanche | 10:00 | 11:00 | ⏳ Planifié |
| 02/02 | Dimanche | 10:00 | 11:00 | ⏳ Planifié |

### Modifier la Planification

Pour changer l'heure ou la fréquence, éditez `.github/workflows/weekly-blog-generation.yml` :

```yaml
on:
  schedule:
    - cron: '0 10 * * 0'  # Format: minute heure jour mois jour_semaine
```

**Exemples** :
- `'0 8 * * 1'` → Tous les lundis à 8:00 UTC
- `'30 14 * * 5'` → Tous les vendredis à 14:30 UTC
- `'0 10 1,15 * *'` → Les 1er et 15 de chaque mois à 10:00 UTC

**Outil** : https://crontab.guru/ pour tester vos expressions cron

---

## 🐛 Dépannage

### Erreur : "Secret BACKEND_URL not found"

**Cause** : Le secret n'a pas été ajouté correctement.

**Solution** :
1. Vérifiez que vous êtes dans le bon dépôt
2. Vérifiez l'orthographe exacte : `BACKEND_URL` (tout en majuscules)
3. Réessayez d'ajouter le secret

### Erreur : HTTP 403 "Invalid generation token"

**Cause** : Le token ne correspond pas à celui du backend.

**Solution** :
1. Vérifiez le token dans `/app/backend/.env`
2. Copiez-le exactement (64 caractères)
3. Mettez à jour le secret `WEEKLY_GENERATION_TOKEN` dans GitHub

### Erreur : HTTP 500 "Generation failed"

**Cause** : Problème backend (LLM, DB, etc.)

**Solution** :
1. Vérifiez les logs backend : `tail -f /var/log/supervisor/backend.out.log`
2. Vérifiez que le service backend est actif : `sudo supervisorctl status backend`
3. Vérifiez la clé `EMERGENT_LLM_KEY` dans `/app/backend/.env`

### Workflow ne se déclenche pas automatiquement

**Causes possibles** :
1. Le dépôt est privé et vous n'avez pas de minutes GitHub Actions restantes
2. Le workflow a été désactivé manuellement
3. GitHub Actions n'est pas activé pour le dépôt

**Solution** :
1. Allez dans **Settings** → **Actions** → **General**
2. Vérifiez que **"Allow all actions and reusable workflows"** est coché
3. Pour les dépôts privés, vérifiez votre quota : **Settings** → **Billing** → **Actions**

---

## 📚 Ressources Supplémentaires

- [Documentation GitHub Actions](https://docs.github.com/en/actions)
- [Syntaxe Cron](https://crontab.guru/)
- [Secrets GitHub](https://docs.github.com/en/actions/security-guides/encrypted-secrets)
- [Monitoring Workflows](https://docs.github.com/en/actions/monitoring-and-troubleshooting-workflows)

---

## ✅ Checklist Finale

Avant de valider la configuration, assurez-vous que :

- [ ] Le code est poussé sur GitHub (branch `main`)
- [ ] Le fichier `.github/workflows/weekly-blog-generation.yml` est présent
- [ ] Secret `BACKEND_URL` ajouté avec la bonne URL
- [ ] Secret `WEEKLY_GENERATION_TOKEN` ajouté avec le bon token (64 caractères)
- [ ] Test manuel effectué via **"Run workflow"**
- [ ] Logs vérifiés : **Success** avec 8 articles créés
- [ ] Articles visibles sur `/blog` de votre application
- [ ] Notifications configurées (optionnel)

**Si toutes les cases sont cochées → Configuration terminée !** 🎉

---

## 🎯 Prochaines Étapes

Une fois GitHub Actions configuré et testé :

1. ✅ **Attendre le premier cron automatique** (dimanche prochain)
2. 🚀 **Développer les 3 nouvelles fonctionnalités** :
   - Meta descriptions SEO automatiques
   - Flux RSS global
   - Dashboard analytics du blog
3. 📊 **Monitorer les performances** du système sur 1 mois
4. 🎨 **Optimiser** si nécessaire (images multiples, sélection variée, etc.)

---

**Date de création** : 2025-01-XX  
**Version** : 1.0  
**Auteur** : TTT Development Team  
**Support** : Consultez `WEEKLY_GENERATION_SETUP.md` pour plus de détails techniques
