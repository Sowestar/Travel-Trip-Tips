# 📅 Configuration du Cron pour Génération Hebdomadaire des Articles

## 🎯 Objectif

Le système génère automatiquement 2 articles de blog chaque **dimanche à 10:00 UTC** via GitHub Actions :
1. Un article sur la destination de la semaine
2. Un article sur l'activité de la semaine

## ⚙️ Configuration Requise

### Étape 1 : Accéder aux Secrets GitHub

1. Allez sur votre dépôt GitHub : `https://github.com/VOTRE-USERNAME/VOTRE-REPO`
2. Cliquez sur **Settings** (Paramètres)
3. Dans le menu de gauche, cliquez sur **Secrets and variables** > **Actions**
4. Cliquez sur **New repository secret**

### Étape 2 : Configurer les Secrets

#### Secret 1 : `BACKEND_URL`
- **Nom** : `BACKEND_URL`
- **Valeur** : `https://traveltripntips.com`
- Cliquez sur **Add secret**

#### Secret 2 : `WEEKLY_GENERATION_TOKEN`
- **Nom** : `WEEKLY_GENERATION_TOKEN`
- **Valeur** : `TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh`
- Cliquez sur **Add secret**

> ⚠️ **Important** : Le token ci-dessus doit correspondre exactement à celui dans `/app/backend/.env`

### Étape 3 : Activer GitHub Actions

1. Allez dans l'onglet **Actions** de votre dépôt GitHub
2. Si les workflows sont désactivés, cliquez sur **I understand my workflows, go ahead and enable them**
3. Trouvez le workflow **"Weekly Blog Article Generation (Improved)"**
4. Vérifiez qu'il est activé

### Étape 4 : Tester Manuellement (Recommandé)

Avant d'attendre dimanche, testez le workflow :

1. Allez dans **Actions** > **Weekly Blog Article Generation (Improved)**
2. Cliquez sur **Run workflow** (à droite)
3. Laissez les options par défaut
4. Cliquez sur **Run workflow**
5. Attendez quelques secondes et actualisez la page
6. Cliquez sur le workflow en cours d'exécution pour voir les logs

## 📊 Vérification du Cron

### Test Manuel via API (optionnel)

Vous pouvez aussi tester directement l'endpoint :

```bash
curl -X POST "https://traveltripntips.com/api/blog/auto-generate-weekly?token=TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh" \
  -H "Content-Type: application/json"
```

Réponse attendue : HTTP 200 avec un JSON contenant les articles créés.

### Vérifier les Logs Backend

Si le cron ne fonctionne pas, vérifiez les logs :

```bash
# Sur le serveur Emergent
tail -f /var/log/supervisor/backend.*.log | grep -i "weekly\|auto-generate\|blog"
```

## 🔧 Troubleshooting

### Problème : Le workflow échoue avec "401 Unauthorized"
**Solution** : Le token ne correspond pas. Vérifiez que :
- Le secret GitHub `WEEKLY_GENERATION_TOKEN` est correctement configuré
- Il correspond exactement à la valeur dans `/app/backend/.env`
- Vous avez redéployé le backend après avoir modifié le token

### Problème : Le workflow échoue avec "Backend is not accessible"
**Solution** : Vérifiez que :
- Votre site `https://traveltripntips.com` est accessible
- L'endpoint `/api/health` répond (testez avec `curl https://traveltripntips.com/api/health`)
- Aucun firewall ne bloque les IPs de GitHub Actions

### Problème : "429 Too Many Requests"
**Solution** : C'est normal ! Cela signifie que des articles ont déjà été générés cette semaine. Le workflow ne génère pas de duplicatas.

### Problème : Les articles ne sont pas générés
**Solution** : Vérifiez que :
- MongoDB est accessible et contient des données d'analytics
- Les clés API (Emergent LLM Key, Unsplash, etc.) sont configurées
- Le script `/app/backend/generate_weekly_articles.py` s'exécute sans erreur

## 📅 Planification

Le cron s'exécute automatiquement :
- **Quand** : Tous les dimanches à 10:00 UTC (11:00 CET / 12:00 CEST)
- **Fréquence** : Une fois par semaine
- **Durée** : ~2-5 minutes par exécution
- **Timeout** : 15 minutes maximum

## ✅ Checklist de Configuration

- [ ] Secret `BACKEND_URL` configuré dans GitHub
- [ ] Secret `WEEKLY_GENERATION_TOKEN` configuré dans GitHub
- [ ] GitHub Actions activé sur le dépôt
- [ ] Test manuel du workflow réussi
- [ ] Backend accessible sur `https://traveltripntips.com/api/health`
- [ ] Endpoint `/api/blog/auto-generate-weekly` fonctionne avec le token

## 📝 Historique des Exécutions

Vous pouvez consulter l'historique des exécutions dans :
**GitHub** > **Actions** > **Weekly Blog Article Generation (Improved)**

Chaque exécution affiche :
- ✅ Succès : Articles générés
- ⚠️ Warning : Articles déjà générés cette semaine
- ❌ Échec : Erreur technique (voir les logs)

---

## 🚀 Prochaines Étapes

Une fois le cron configuré et testé :
1. Les articles seront générés automatiquement chaque dimanche
2. Ils apparaîtront sur votre blog : `https://traveltripntips.com/blog`
3. Le sitemap sera mis à jour automatiquement
4. Google les indexera dans les 24-48h

Pour toute question, vérifiez d'abord les logs GitHub Actions et les logs du backend.
