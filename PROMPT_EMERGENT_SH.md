# 📊 PROMPT POUR ÉQUIPE EMERGENT SH
## Intégration Analytics Google Sheets - Application TTT

---

## 🎯 MISSION

**Intégrer un système de tracking analytics complet** pour l'application Travel Trip and Tips (TTT) qui envoie automatiquement tous les événements utilisateur vers un Google Sheet via l'API Google Sheets.

---

## 📋 CONTEXTE RAPIDE

**Application** : Travel Trip and Tips (TTT)  
**Stack** : React (Frontend) + FastAPI (Backend) + MongoDB  
**Modèle** : Freemium (10 TTT gratuits/mois, Premium illimité)  
**Langues** : FR, EN, ES, DE  

**Objectif Analytics** : Suivre DAU/MAU, engagement, conversion Premium, rétention J7/J30, satisfaction

---

## 📊 5 TYPES D'ÉVÉNEMENTS À TRACKER

### 1️⃣ SESSION (Durée session, recherches, langue, pays)
```json
{
  "event_type": "SESSION",
  "timestamp": "ISO8601",
  "user_id": "user@email.com",
  "session_id": "uuid",
  "session_start": "timestamp",
  "session_end": "timestamp",
  "session_duration_s": 2677,
  "nb_recherches": 3,
  "filtres_utilises": "Simple|Premium",
  "mode_compte": "Premium",
  "langue": "fr",
  "pays": "FR"
}
```

### 2️⃣ ENGAGEMENT (Clics, favoris, partages, feedback)
```json
{
  "event_type": "ENGAGEMENT",
  "timestamp": "ISO8601",
  "user_id": "user@email.com",
  "session_id": "uuid",
  "nb_recherches": 1,
  "type_filtre": "Premium",
  "nb_clics_activite": 5,
  "nb_favoris": 2,
  "nb_partages": 1,
  "feedback_poste": false
}
```

### 3️⃣ MONETISATION (TTT consommés/achetés, revenus)
```json
{
  "event_type": "MONETISATION",
  "timestamp": "ISO8601",
  "user_id": "user@email.com",
  "session_id": "uuid",
  "ttt_utilises": 1,
  "ttt_achetes": 10,
  "revenus_eur": 2.99,
  "type_achat": "TTT",
  "source_paiement": "Stripe",
  "transaction_id": "stripe_tx_123"
}
```

### 4️⃣ FIDELISATION (Rétention, activité J7/J30)
```json
{
  "event_type": "FIDELISATION",
  "timestamp": "ISO8601",
  "user_id": "user@email.com",
  "date_premiere_connexion": "timestamp",
  "date_derniere_connexion": "timestamp",
  "nb_sessions": 15,
  "est_actif_j7": true,
  "est_actif_j30": true,
  "desinstalle": false
}
```

### 5️⃣ EXPERIENCE_SATISFACTION (Feedback, notes)
```json
{
  "event_type": "EXPERIENCE_SATISFACTION",
  "timestamp": "ISO8601",
  "user_id": "user@email.com",
  "session_id": "uuid",
  "type_feedback": "Idée",
  "note_1_5": 5,
  "temps_avant_premier_feedback_min": 180,
  "message_feedback": "Améliorer le filtre Premium"
}
```

---

## 🔧 FONCTIONNALITÉS REQUISES

### A. Gestion des Sessions
- **Session ID** : UUID généré au chargement, stocké dans `sessionStorage`
- **Timeout** : Nouvelle session après 30 min d'inactivité
- **Rafraîchissement** : Détection via `visibilitychange` event

### B. Tracking TTT
- **Consommation** : Event `MONETISATION` avec `ttt_utilises: 1` lors de recherche Premium
- **Achat** : Event `MONETISATION` avec `ttt_achetes: X` et `revenus_eur: Y.YY` après paiement Stripe
- **Reset mensuel** : 1er du mois → 10 TTT gratuits

### C. Langue & Pays
- **Langue** : Récupérer via `i18next.language` (déjà configuré)
- **Pays** : 
  - Option 1 : Extraire de `navigator.language` (ex: "fr-FR" → "FR")
  - Option 2 (recommandée) : Endpoint backend `/api/analytics/get-country` avec IP geolocation

### D. Mode Hors-ligne
- **Queue locale** : Stocker events non envoyés dans `localStorage` (clé: `analytics_queue`)
- **Flush automatique** : Écouter `window.addEventListener('online')` → envoyer la queue
- **Fallback** : Si échec envoi → ajouter à la queue

### E. Opt-in RGPD
- **Modal consentement** : Affichée au premier lancement
  - Texte : "Autoriser le partage anonyme de statistiques d'utilisation pour améliorer l'app"
  - Choix : "Accepter" | "Refuser"
- **Stockage** : `localStorage.setItem('analytics_consent', 'true'|'false')`
- **Vérification** : Aucun tracking si `analytics_consent !== 'true'`
- **Paramètres** : Toggle dans `/profile` pour changer à tout moment

---

## 🔗 INTÉGRATION GOOGLE SHEETS

### Configuration Google Cloud (Backend)

1. **Créer projet Google Cloud** :
   - Console : https://console.cloud.google.com/
   - Activer "Google Sheets API"

2. **Service Account** :
   - IAM & Admin → Service Accounts → Create
   - Télécharger JSON credentials
   - **IMPORTANT** : Ajouter à `.gitignore` (ne jamais commit)

3. **Partager Google Sheet** :
   - Créer spreadsheet `TTT_Analytics_Data`
   - Partager avec email Service Account (ex: `ttt-analytics@project.iam.gserviceaccount.com`)
   - Accès : "Éditeur"

4. **Variables d'environnement** :
   ```
   GOOGLE_SHEETS_CREDENTIALS_FILE=/path/to/credentials.json
   GOOGLE_SHEETS_SPREADSHEET_ID=1abc...xyz
   ```

### Structure Google Sheet

**5 onglets (sheets)** :
1. `SESSION_EVENTS` - Colonnes : Timestamp, User_ID, Session_ID, Session_Start, Session_End, Session_Duration_s, Nb_Recherches, Filtres_Utilises, Mode_Compte, Langue, Pays
2. `ENGAGEMENT_EVENTS` - Colonnes : Timestamp, User_ID, Session_ID, Nb_Recherches, Type_Filtre, Nb_Clics_Activite, Nb_Favoris, Nb_Partages, Feedback_Poste
3. `MONETISATION_EVENTS` - Colonnes : Timestamp, User_ID, Session_ID, TTT_Utilises, TTT_Achetes, Revenus_EUR, Type_Achat, Source_Paiement, Transaction_ID
4. `FIDELISATION_EVENTS` - Colonnes : Timestamp, User_ID, Date_Premiere_Connexion, Date_Derniere_Connexion, Nb_Sessions, Est_Actif_J7, Est_Actif_J30, Desinstalle
5. `EXPERIENCE_SATISFACTION_EVENTS` - Colonnes : Timestamp, User_ID, Session_ID, Type_Feedback, Note_1_5, Temps_Avant_Premier_Feedback_min, Message_Feedback

### Implémentation Backend (Python/FastAPI)

**Installation** :
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

**Service Python** :
```python
# backend/services/analytics_service.py
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SPREADSHEET_ID = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
CREDENTIALS_FILE = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE')

def get_sheets_service():
    creds = service_account.Credentials.from_service_account_file(
        CREDENTIALS_FILE, scopes=SCOPES
    )
    return build('sheets', 'v4', credentials=creds)

def append_event_to_sheet(event_data: dict):
    service = get_sheets_service()
    sheet_name = f"{event_data['event_type']}_EVENTS"
    
    row = [event_data.get(field) for field in FIELD_ORDER[event_data['event_type']]]
    
    body = {'values': [row]}
    service.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=f"{sheet_name}!A:Z",
        valueInputOption='RAW',
        body=body
    ).execute()
```

**Endpoints API** :
```python
# backend/server.py
@app.post("/api/analytics/track")
async def track_analytics_event(event: AnalyticsEvent):
    append_event_to_sheet(event.dict())
    return {"status": "success"}

@app.post("/api/analytics/track-batch")
async def track_analytics_batch(events: dict):
    for event in events['events']:
        append_event_to_sheet(event)
    return {"status": "success", "count": len(events['events'])}

@app.get("/api/analytics/get-country")
async def get_user_country(request: Request):
    client_ip = request.client.host
    response = requests.get(f"https://ipapi.co/{client_ip}/country/")
    return {"country": response.text.strip()}
```

---

## 📍 POINTS D'INTÉGRATION FRONTEND

### Fichier principal : `frontend/src/utils/analytics.js`

**Fonctions à créer** :
```javascript
// Initialisation & sessions
export function initAnalytics() { ... }
export function getSessionId() { ... }
export function checkSessionTimeout() { ... }

// Tracking
export function trackSession(data) { ... }
export function trackEngagement(data) { ... }
export function trackMonetisation(data) { ... }
export function trackFidelisation(data) { ... }
export function trackSatisfaction(data) { ... }

// Helpers
export function hasConsent() { ... }
export function sendEvent(event) { ... }
export function queueEvent(event) { ... }
export function flushQueue() { ... }
```

### Intégrations dans les composants

**1. App.js (Session globale)** :
```javascript
useEffect(() => {
  initAnalytics();
  trackSession({
    session_start: new Date().toISOString(),
    mode_compte: userStatus.is_premium ? 'Premium' : 'Gratuit',
    langue: i18n.language,
    pays: await getUserCountry()
  });
}, []);
```

**2. SimpleFilterModal (Engagement recherche)** :
```javascript
const handleSubmit = () => {
  trackEngagement({
    nb_recherches: 1,
    type_filtre: 'Simple'
  });
  navigate('/results');
};
```

**3. ResultsPage (Engagement clics)** :
```javascript
const handleActivityClick = (activityId) => {
  trackEngagement({
    nb_clics_activite: 1
  });
};
```

**4. OptimizedTTTShopModal (Monétisation achat)** :
```javascript
const handlePurchaseSuccess = (tttCount, amount, transactionId) => {
  trackMonetisation({
    ttt_achetes: tttCount,
    revenus_eur: amount,
    type_achat: 'TTT',
    source_paiement: 'Stripe',
    transaction_id: transactionId
  });
};
```

**5. PremiumAdvancedSearch (Monétisation consommation)** :
```javascript
const handleSearch = () => {
  // Déduire 1 TTT
  trackMonetisation({
    ttt_utilises: 1,
    type_achat: null
  });
};
```

**6. FeedbackModal (Satisfaction)** :
```javascript
const handleFeedbackSubmit = (feedback) => {
  trackSatisfaction({
    type_feedback: feedback.type,
    note_1_5: feedback.rating,
    message_feedback: feedback.message
  });
};
```

---

## 📊 DASHBOARD GOOGLE SHEETS (Formules)

### Onglet DASHBOARD - KPIs automatiques

**DAU (Daily Active Users)** :
```
=QUERY(SESSION_EVENTS!A:B, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY(),"YYYY-MM-DD")&"'")
```

**MAU (Monthly Active Users)** :
```
=QUERY(SESSION_EVENTS!A:B, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY()-30,"YYYY-MM-DD")&"'")
```

**DAU/MAU Ratio** :
```
=B2/B3  // Cellules DAU et MAU
```

**Taux Conversion Premium (%)** :
```
=COUNTIF(MONETISATION_EVENTS!G:G, "Premium") / COUNTA(SESSION_EVENTS!B:B) * 100
```

**ARPU (Average Revenue Per User)** :
```
=SUM(MONETISATION_EVENTS!F:F) / COUNTA(UNIQUE(SESSION_EVENTS!B:B))
```

**Taux Rétention J7 (%)** :
```
=COUNTIF(FIDELISATION_EVENTS!F:F, TRUE) / COUNTA(FIDELISATION_EVENTS!B:B) * 100
```

**Note Moyenne Satisfaction** :
```
=AVERAGE(EXPERIENCE_SATISFACTION_EVENTS!E:E)
```

**Distribution Feedbacks** :
```
=QUERY(EXPERIENCE_SATISFACTION_EVENTS!D:D, "SELECT D, COUNT(D) GROUP BY D LABEL D 'Type', COUNT(D) 'Nombre'")
```

---

## ✅ TODO LIST (CHECKLIST)

### Phase 1 : Configuration Google Cloud
- [ ] Créer projet Google Cloud
- [ ] Activer Google Sheets API
- [ ] Créer Service Account + télécharger JSON
- [ ] Créer Google Sheet `TTT_Analytics_Data` avec 5 onglets
- [ ] Partager avec Service Account (accès Éditeur)
- [ ] Configurer `.env` backend (SPREADSHEET_ID, CREDENTIALS_FILE)

### Phase 2 : Backend
- [ ] Installer dépendances Python
- [ ] Créer `services/analytics_service.py`
- [ ] Implémenter `append_event_to_sheet()`
- [ ] Créer endpoints :
  - `/api/analytics/track`
  - `/api/analytics/track-batch`
  - `/api/analytics/get-country`
- [ ] Tester envoi manuel au Sheet

### Phase 3 : Frontend Core
- [ ] Créer `utils/analytics.js`
- [ ] Implémenter gestion sessions (UUID, timeout 30min)
- [ ] Implémenter queue hors-ligne (localStorage)
- [ ] Créer `AnalyticsConsentModal.jsx`
- [ ] Tester envoi events au backend

### Phase 4 : Intégrations Frontend
- [ ] App.js → `trackSession()`
- [ ] SimpleFilterModal → `trackEngagement()`
- [ ] ResultsPage → `trackEngagement()` (clics)
- [ ] OptimizedTTTShopModal → `trackMonetisation()` (achat)
- [ ] PremiumAdvancedSearch → `trackMonetisation()` (consommation)
- [ ] FeedbackModal → `trackSatisfaction()`

### Phase 5 : Hooks Backend
- [ ] Hook `/api/credits/consume` → track consommation TTT
- [ ] Hook `/api/stripe/webhook` → track achat Stripe
- [ ] Hook `/api/auth/...` → initialiser `date_premiere_connexion`

### Phase 6 : Dashboard
- [ ] Créer onglet `DASHBOARD` dans Google Sheet
- [ ] Ajouter formules KPIs (DAU, MAU, conversion, ARPU, rétention, satisfaction)
- [ ] Vérifier calculs corrects avec données de test

### Phase 7 : Tests & Validation
- [ ] Tester tous les types d'events (5 onglets remplis)
- [ ] Tester mode hors-ligne (queue + flush)
- [ ] Tester opt-out (aucun event envoyé)
- [ ] Vérifier dashboard (KPIs corrects)
- [ ] Tests E2E (Playwright)

### Phase 8 : Déploiement
- [ ] Déployer backend avec credentials sécurisés
- [ ] Déployer frontend avec analytics activés
- [ ] Monitoring erreurs (Sentry)
- [ ] Documentation utilisateur

---

## ⚠️ POINTS D'ATTENTION CRITIQUES

### 🔒 Sécurité
- ❌ **NE JAMAIS** commit le fichier JSON credentials Google
- ✅ Ajouter `credentials.json` au `.gitignore`
- ✅ Stocker credentials dans variable d'environnement sécurisée
- ✅ Utiliser UUID anonyme si user opt-out (pas d'email)

### 📊 Performance
- ⚡ **Rate limiting** : Google Sheets API = 300 requêtes/minute
- ⚡ **Solution** : Batch updates toutes les 30 secondes (accumuler events)
- ⚡ Utiliser `/api/analytics/track-batch` pour queue hors-ligne

### 🇪🇺 RGPD
- ✅ **Consentement explicite** obligatoire (modal opt-in)
- ✅ **Opt-out** possible à tout moment (Settings)
- ✅ **Droit à l'oubli** : Endpoint `/api/analytics/delete-user-data/{user_id}`
- ✅ **Export données** : Endpoint `/api/analytics/export-user-data/{user_id}`

### 🧪 Tests
- ✅ Vérifier que les 5 types d'events arrivent dans les 5 onglets
- ✅ Tester avec différents users (Gratuit, Premium, opt-out)
- ✅ Tester scénario hors-ligne (WiFi coupé → events queueés → reconnexion → flush)
- ✅ Vérifier dashboard (formules correctes, graphiques actualisés)

---

## 📞 RESSOURCES & CONTACT

**Documentation technique complète** : `/app/ANALYTICS_INTEGRATION_SPEC.md`

**Google Sheets API Docs** : https://developers.google.com/sheets/api/guides/concepts

**Code examples** :
- Python : https://developers.google.com/sheets/api/quickstart/python
- JavaScript : https://developers.google.com/sheets/api/quickstart/js

**Support** :
- Email : dev@ttt-app.com
- GitHub Issues : [lien repository]

---

## 🚀 RÉSUMÉ EN 3 ÉTAPES

1. **Backend** : Configurer Google Cloud, créer Service Account, implémenter API endpoints pour envoyer events au Sheet

2. **Frontend** : Créer `analytics.js`, tracker 5 types d'events, gérer sessions + queue hors-ligne + opt-in RGPD

3. **Dashboard** : Créer onglet avec formules pour calculer DAU/MAU, conversion, rétention, satisfaction

---

**Version** : 1.0  
**Date** : 20 Janvier 2025  
**Équipe** : TTT Dev → Emergent SH  
**Deadline estimée** : 10-14 jours (selon disponibilité équipe)
