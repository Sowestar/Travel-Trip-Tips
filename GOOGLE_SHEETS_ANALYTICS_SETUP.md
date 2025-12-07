# 📊 Configuration Google Sheets Analytics

## 🎯 Objectif

Le système d'analytics Google Sheets permet de tracker automatiquement les recherches et activités des utilisateurs dans une Google Sheet. C'est utile pour :
- Suivre les destinations les plus recherchées
- Analyser les comportements utilisateurs
- Identifier les activités populaires
- Obtenir des insights pour améliorer le contenu

---

## ⚙️ ÉTAPE 1 : Créer une Google Sheet

1. **Aller sur Google Sheets** : https://sheets.google.com
2. **Créer une nouvelle feuille** : Cliquer sur "+ Vierge"
3. **Nommer la feuille** : Par exemple "TTT Analytics"
4. **Noter l'ID de la feuille** :
   - URL : `https://docs.google.com/spreadsheets/d/VOTRE_SHEET_ID/edit`
   - Copier la partie `VOTRE_SHEET_ID`
   - Exemple : `1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`

---

## ⚙️ ÉTAPE 2 : Créer un Service Account Google

### 2.1 Aller sur Google Cloud Console
1. Aller sur : https://console.cloud.google.com/
2. Sélectionner ou créer un projet

### 2.2 Activer l'API Google Sheets
1. Menu **"APIs & Services"** → **"Library"**
2. Chercher **"Google Sheets API"**
3. Cliquer sur **"Enable"** (Activer)

### 2.3 Créer un Service Account
1. Menu **"APIs & Services"** → **"Credentials"**
2. Cliquer sur **"+ CREATE CREDENTIALS"**
3. Sélectionner **"Service Account"**
4. Remplir :
   - **Service account name** : `ttt-analytics`
   - **Service account ID** : (auto-généré)
   - **Description** : `Service account for TTT analytics`
5. Cliquer sur **"CREATE AND CONTINUE"**
6. **Role** : Sélectionner **"Editor"** (ou "Owner" pour plus de permissions)
7. Cliquer sur **"CONTINUE"** puis **"DONE"**

### 2.4 Créer une Clé JSON
1. Cliquer sur le service account créé
2. Aller dans l'onglet **"Keys"**
3. Cliquer sur **"ADD KEY"** → **"Create new key"**
4. Sélectionner **"JSON"**
5. Cliquer sur **"CREATE"**
6. Un fichier JSON sera téléchargé automatiquement
7. **Renommer ce fichier** : `google-service-account.json`

---

## ⚙️ ÉTAPE 3 : Partager la Google Sheet avec le Service Account

1. **Ouvrir la Google Sheet** créée à l'étape 1
2. Cliquer sur **"Partager"** (bouton en haut à droite)
3. Dans le champ email, **copier l'email du service account** :
   - Ouvrir le fichier `google-service-account.json`
   - Chercher le champ `"client_email"`
   - Exemple : `ttt-analytics@projet-123456.iam.gserviceaccount.com`
4. **Coller cet email** dans le champ de partage
5. **Permissions** : Sélectionner **"Éditeur"** (Editor)
6. **Décocher** "Notify people" (pas besoin de notification)
7. Cliquer sur **"Partager"**

---

## ⚙️ ÉTAPE 4 : Configurer le Backend

### 4.1 Placer le fichier JSON
```bash
# Copier le fichier JSON téléchargé dans le backend
cp /path/to/google-service-account.json /app/backend/google-service-account.json
```

### 4.2 Ajouter les variables dans .env
```bash
# Éditer /app/backend/.env
GOOGLE_SHEETS_ID=VOTRE_SHEET_ID_ICI
GOOGLE_SERVICE_ACCOUNT_FILE=/app/backend/google-service-account.json
```

**Exemple** :
```env
GOOGLE_SHEETS_ID=1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms
GOOGLE_SERVICE_ACCOUNT_FILE=/app/backend/google-service-account.json
```

### 4.3 Redémarrer le Backend
```bash
sudo supervisorctl restart backend
```

---

## ⚙️ ÉTAPE 5 : Préparer la Structure de la Google Sheet

### 5.1 Créer les Onglets (Sheets)
Dans votre Google Sheet, créer 3 onglets :

1. **"Searches"** (Recherches)
   - Colonnes :
     - A: `Timestamp`
     - B: `User Session`
     - C: `Destination`
     - D: `Profile (JSON)`

2. **"Activities"** (Activités)
   - Colonnes :
     - A: `Timestamp`
     - B: `User Session`
     - C: `City`
     - D: `Activity Title`
     - E: `Activity Type`

3. **"Summary"** (Résumé)
   - Pour les statistiques agrégées (optionnel)

### 5.2 Ajouter les En-têtes
Dans chaque onglet, **ligne 1**, ajouter les en-têtes en gras.

---

## 🧪 ÉTAPE 6 : Tester la Configuration

### Test 1 : Vérifier les Variables d'Environnement
```bash
cd /app/backend
python3 << 'EOF'
import os
print(f"GOOGLE_SHEETS_ID: {os.getenv('GOOGLE_SHEETS_ID', 'NOT SET')}")
print(f"Service Account File: {os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', 'NOT SET')}")

# Vérifier que le fichier existe
import os.path
file_path = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', '')
if os.path.exists(file_path):
    print(f"✅ Service account file exists")
else:
    print(f"❌ Service account file NOT FOUND")
EOF
```

### Test 2 : Tester l'Écriture dans la Sheet
```bash
cd /app/backend
python3 << 'EOF'
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Charger credentials
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE')
SPREADSHEET_ID = os.getenv('GOOGLE_SHEETS_ID')

creds = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES)

service = build('sheets', 'v4', credentials=creds)

# Écrire une ligne de test
values = [
    ['Test', 'Session123', 'Paris', '{"travelers": 2}']
]
body = {'values': values}

result = service.spreadsheets().values().append(
    spreadsheetId=SPREADSHEET_ID,
    range='Searches!A:D',
    valueInputOption='RAW',
    body=body
).execute()

print(f"✅ Test line written: {result.get('updates').get('updatedCells')} cells updated")
EOF
```

---

## 📊 ÉTAPE 7 : Vérifier que ça Fonctionne

### 7.1 Faire une Recherche sur le Site
1. Aller sur votre site : https://www.traveltripntips.com
2. Faire une recherche de destination (ex: "Paris")
3. Générer des activités

### 7.2 Vérifier la Google Sheet
1. Ouvrir la Google Sheet
2. Aller dans l'onglet **"Searches"**
3. Vous devriez voir une nouvelle ligne avec :
   - Timestamp actuel
   - Session ID
   - Destination recherchée
   - Profil utilisateur (JSON)

4. Aller dans l'onglet **"Activities"**
5. Vous devriez voir les activités générées

---

## 🔧 DÉPANNAGE

### Erreur : "File not found"
**Problème** : Le fichier `google-service-account.json` n'est pas trouvé

**Solution** :
```bash
# Vérifier que le fichier existe
ls -la /app/backend/google-service-account.json

# Si absent, le copier
cp /path/to/google-service-account.json /app/backend/
```

### Erreur : "Permission denied"
**Problème** : Le service account n'a pas accès à la Google Sheet

**Solution** :
1. Ouvrir la Google Sheet
2. Cliquer sur "Partager"
3. Vérifier que l'email du service account est présent
4. Vérifier que les permissions sont "Éditeur"

### Erreur : "API not enabled"
**Problème** : L'API Google Sheets n'est pas activée

**Solution** :
1. Aller sur : https://console.cloud.google.com/apis/library
2. Chercher "Google Sheets API"
3. Cliquer sur "Enable"

### Warning : "GOOGLE_SHEETS_ID not set"
**Problème** : La variable d'environnement n'est pas définie

**Solution** :
```bash
# Ajouter dans /app/backend/.env
GOOGLE_SHEETS_ID=VOTRE_ID_ICI

# Redémarrer
sudo supervisorctl restart backend
```

---

## 📈 UTILISATION DES DONNÉES

### Requêtes Utiles dans Google Sheets

**1. Destinations les plus recherchées**
```
=QUERY(Searches!A:C, "SELECT C, COUNT(C) GROUP BY C ORDER BY COUNT(C) DESC LIMIT 10")
```

**2. Nombre de recherches par jour**
```
=QUERY(Searches!A:A, "SELECT A, COUNT(A) GROUP BY A ORDER BY A DESC")
```

**3. Activités les plus générées**
```
=QUERY(Activities!D:D, "SELECT D, COUNT(D) GROUP BY D ORDER BY COUNT(D) DESC LIMIT 10")
```

---

## ⚠️ SÉCURITÉ

### ✅ Bonnes Pratiques
1. **NE JAMAIS** commiter `google-service-account.json` dans Git
2. Ajouter dans `.gitignore` :
   ```
   google-service-account.json
   *.json
   ```
3. Garder le fichier JSON uniquement sur le serveur de production
4. Ne partager la Google Sheet qu'avec le service account (pas public)

### 🔐 Permissions Minimales
Le service account a besoin uniquement de :
- **Google Sheets API** : Activée
- **Permissions** : Éditeur sur la Sheet spécifique
- **Pas besoin** : Accès à Drive, Gmail, etc.

---

## 🎯 RÉSULTAT ATTENDU

Une fois configuré, le système va automatiquement :
- ✅ Logger chaque recherche de destination
- ✅ Logger chaque activité générée
- ✅ Permettre l'analyse des tendances
- ✅ Identifier les destinations populaires
- ✅ Optimiser le contenu basé sur les données

**Les warnings "GOOGLE_SHEETS_ID not set" disparaîtront** et les logs diront :
```
✅ Analytics logged to Google Sheets
```

---

## 📝 CHECKLIST FINALE

- [ ] Google Sheet créée avec 3 onglets (Searches, Activities, Summary)
- [ ] ID de la Sheet copié
- [ ] Service Account créé sur Google Cloud
- [ ] API Google Sheets activée
- [ ] Clé JSON téléchargée et renommée
- [ ] Sheet partagée avec l'email du service account
- [ ] Fichier JSON placé dans `/app/backend/`
- [ ] Variables `GOOGLE_SHEETS_ID` et `GOOGLE_SERVICE_ACCOUNT_FILE` ajoutées dans `.env`
- [ ] Backend redémarré
- [ ] Test d'écriture réussi
- [ ] Première recherche loggée dans la Sheet

**Une fois tous ces points cochés, votre système d'analytics est opérationnel ! 📊**
