# 📊 Spécification Technique : Intégration Analytics Google Sheets
## Application Travel Trip and Tips (TTT)

---

## 🎯 OBJECTIF

Connecter l'application TTT à Google Sheets pour collecter et analyser automatiquement les données d'usage utilisateur via l'API Google Sheets. Les données permettront de calculer les KPIs critiques : DAU/MAU, taux de conversion Premium, engagement, rétention, et satisfaction.

---

## 📋 CONTEXTE APPLICATION

**Application** : Travel Trip and Tips (TTT)  
**Stack Technique** :
- Frontend : React (JavaScript)
- Backend : FastAPI (Python)
- Base de données : MongoDB
- Paiement : Stripe
- i18n : FR, EN, ES, DE

**Modèle Freemium** :
- Mode Gratuit : 10 TTT/mois (1 TTT = 1 recherche Premium)
- Mode Premium : Accès illimité + fonctionnalités exclusives
- Packs TTT : 10, 25, 50 crédits (achat ponctuel)

---

## 📊 ÉVÉNEMENTS À TRACKER

### 1️⃣ EVENT_SESSION - Session Utilisateur

**Quand déclencher** : À chaque nouvelle session utilisateur (ouverture app, après 30 min d'inactivité)

**Structure JSON** :
```json
{
  "event_type": "SESSION",
  "timestamp": "2025-01-20T15:30:45.123Z",
  "user_id": "user@email.com",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "session_start": "2025-01-20T15:30:45.123Z",
  "session_end": "2025-01-20T16:15:22.456Z",
  "session_duration_s": 2677,
  "nb_recherches": 3,
  "filtres_utilises": "Simple|Premium",
  "mode_compte": "Premium",
  "langue": "fr",
  "pays": "FR"
}
```

**Champs** :
- `timestamp` : Date/heure événement (ISO 8601)
- `user_id` : Email utilisateur (ou UUID anonyme si opt-out)
- `session_id` : UUID unique par session
- `session_start` : Début de session
- `session_end` : Fin de session
- `session_duration_s` : Durée en secondes
- `nb_recherches` : Nombre de recherches effectuées
- `filtres_utilises` : Types de filtres utilisés ("Simple" | "Premium" | "Simple|Premium")
- `mode_compte` : "Gratuit" | "Premium"
- `langue` : Code langue ISO 639-1 ("fr" | "en" | "es" | "de")
- `pays` : Code pays ISO 3166-1 alpha-2 (détecté via IP ou navigator)

---

### 2️⃣ EVENT_ENGAGEMENT - Engagement Utilisateur

**Quand déclencher** : Lors d'interactions utilisateur (recherche, clic activité, favori, partage, feedback)

**Structure JSON** :
```json
{
  "event_type": "ENGAGEMENT",
  "timestamp": "2025-01-20T15:35:12.789Z",
  "user_id": "user@email.com",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "nb_recherches": 1,
  "type_filtre": "Premium",
  "nb_clics_activite": 5,
  "nb_favoris": 2,
  "nb_partages": 1,
  "feedback_poste": false
}
```

**Champs** :
- `event_type` : "ENGAGEMENT"
- `nb_recherches` : Nombre de recherches dans cette session
- `type_filtre` : "Simple" | "Premium"
- `nb_clics_activite` : Nombre de clics sur des activités
- `nb_favoris` : Nombre d'ajouts aux favoris
- `nb_partages` : Nombre de partages (réseaux sociaux, email)
- `feedback_poste` : true/false - feedback envoyé dans cette session

---

### 3️⃣ EVENT_MONETISATION - Monétisation

**Quand déclencher** : Lors d'achat de TTT, abonnement Premium, ou consommation de TTT

**Structure JSON** :
```json
{
  "event_type": "MONETISATION",
  "timestamp": "2025-01-20T15:40:33.456Z",
  "user_id": "user@email.com",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "ttt_utilises": 1,
  "ttt_achetes": 10,
  "revenus_eur": 2.99,
  "type_achat": "TTT",
  "source_paiement": "Stripe",
  "transaction_id": "stripe_tx_123456789"
}
```

**Champs** :
- `event_type` : "MONETISATION"
- `ttt_utilises` : Nombre de TTT consommés (si recherche Premium)
- `ttt_achetes` : Nombre de TTT achetés (0 si aucun achat)
- `revenus_eur` : Montant en euros (0.00 si consommation uniquement)
- `type_achat` : "TTT" | "Premium" | null
- `source_paiement` : "Stripe" | "AdMob" | "Autre" | null
- `transaction_id` : ID transaction Stripe (pour réconciliation)

**Événements à tracker** :
- Consommation de TTT (recherche Premium) → `ttt_utilises: 1`, `revenus_eur: 0`
- Achat pack TTT → `ttt_achetes: 10/25/50`, `revenus_eur: X.XX`
- Souscription Premium → `type_achat: "Premium"`, `revenus_eur: 2.99/24.99`

---

### 4️⃣ EVENT_FIDELISATION - Rétention Utilisateur

**Quand déclencher** : 
- Première connexion utilisateur
- Chaque retour après 24h d'inactivité
- Calcul quotidien automatique (J7, J30)

**Structure JSON** :
```json
{
  "event_type": "FIDELISATION",
  "timestamp": "2025-01-20T15:30:45.123Z",
  "user_id": "user@email.com",
  "date_premiere_connexion": "2025-01-10T10:00:00.000Z",
  "date_derniere_connexion": "2025-01-20T15:30:45.123Z",
  "nb_sessions": 15,
  "est_actif_j7": true,
  "est_actif_j30": true,
  "desinstalle": false
}
```

**Champs** :
- `event_type` : "FIDELISATION"
- `date_premiere_connexion` : Premier usage de l'app
- `date_derniere_connexion` : Dernière activité
- `nb_sessions` : Nombre total de sessions depuis inscription
- `est_actif_j7` : Actif dans les 7 derniers jours (true/false)
- `est_actif_j30` : Actif dans les 30 derniers jours (true/false)
- `desinstalle` : Compte supprimé ou app désinstallée (true/false)

**Logique de calcul** :
- `est_actif_j7` : `date_derniere_connexion` < 7 jours
- `est_actif_j30` : `date_derniere_connexion` < 30 jours

---

### 5️⃣ EVENT_EXPERIENCE_SATISFACTION - Satisfaction Utilisateur

**Quand déclencher** : Lors de soumission de feedback ou notation

**Structure JSON** :
```json
{
  "event_type": "EXPERIENCE_SATISFACTION",
  "timestamp": "2025-01-20T16:10:22.789Z",
  "user_id": "user@email.com",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "type_feedback": "Idée",
  "note_1_5": 5,
  "temps_avant_premier_feedback_min": 180,
  "message_feedback": "Suggestion pour améliorer le filtre Premium"
}
```

**Champs** :
- `event_type` : "EXPERIENCE_SATISFACTION"
- `type_feedback` : "Bug" | "Idée" | "Amélioration" | "Autre"
- `note_1_5` : Note de 1 à 5 (optionnel)
- `temps_avant_premier_feedback_min` : Temps écoulé depuis inscription (en minutes)
- `message_feedback` : Texte du feedback (optionnel, tronqué à 500 caractères)

---

## 🔧 FONCTIONNALITÉS DE TRACKING

### A. Gestion des Sessions

**Logique** :
1. **Nouvelle session** déclenchée si :
   - Premier chargement de l'app
   - Retour après > 30 minutes d'inactivité
   - Changement de jour (minuit)

2. **Session ID** :
   - Généré avec `crypto.randomUUID()` (UUID v4)
   - Stocké dans `sessionStorage` (réinitialisé à chaque onglet/tab)

3. **Rafraîchissement automatique** :
   - Détection inactivité via `document.addEventListener('visibilitychange')`
   - Timer de 30 minutes → nouvelle session si dépassé

**Implémentation suggérée** :
```javascript
// frontend/src/utils/analytics.js
let sessionId = null;
let sessionStartTime = null;
let lastActivityTime = Date.now();

const SESSION_TIMEOUT_MS = 30 * 60 * 1000; // 30 minutes

function initSession() {
  sessionId = crypto.randomUUID();
  sessionStartTime = new Date().toISOString();
  sessionStorage.setItem('session_id', sessionId);
  sessionStorage.setItem('session_start', sessionStartTime);
}

function checkSessionTimeout() {
  const now = Date.now();
  if (now - lastActivityTime > SESSION_TIMEOUT_MS) {
    endSession();
    initSession();
  }
}

function updateActivity() {
  lastActivityTime = Date.now();
}

function endSession() {
  const sessionEnd = new Date().toISOString();
  const duration = Math.floor((Date.now() - new Date(sessionStartTime)) / 1000);
  
  trackEvent('SESSION', {
    session_id: sessionId,
    session_start: sessionStartTime,
    session_end: sessionEnd,
    session_duration_s: duration,
    // ... autres champs
  });
}
```

---

### B. Tracking des TTT

**Points de tracking** :
1. **Consommation de TTT** :
   - Recherche Premium lancée → `-1 TTT`
   - Event `MONETISATION` avec `ttt_utilises: 1`

2. **Achat de TTT** :
   - Succès paiement Stripe → `+X TTT`
   - Event `MONETISATION` avec `ttt_achetes: X`, `revenus_eur: Y.YY`

3. **Réinitialisation mensuelle** :
   - 1er du mois → Reset TTT gratuits (10 TTT)
   - Event `SESSION` avec nouveau solde

**Implémentation** :
- Écouter les événements backend `/api/credits/consume` et `/api/credits/purchase`
- Dispatcher event custom `tttBalanceUpdated` (déjà implémenté)
- Tracker dans `analytics.trackMonetisation()`

---

### C. Langue et Pays

**Langue** :
- Récupérer via `i18next.language` (déjà configuré)
- Valeurs possibles : "fr" | "en" | "es" | "de"

**Pays** :
- **Méthode 1 (client-side)** : `navigator.language` → extraire code pays
  - Exemple : "fr-FR" → "FR", "en-US" → "US"
- **Méthode 2 (recommandée, server-side)** : 
  - Endpoint backend `/api/analytics/get-country` qui utilise IP geolocation
  - Bibliothèque Python : `geoip2` ou `ipapi`

**Implémentation backend** :
```python
# backend/server.py
@app.get("/api/analytics/get-country")
async def get_country(request: Request):
    client_ip = request.client.host
    # Utiliser un service de geolocation (ipapi.co gratuit)
    response = requests.get(f"https://ipapi.co/{client_ip}/country/")
    country_code = response.text.strip()
    return {"country": country_code}
```

---

### D. Mode Hors-ligne (Offline)

**Problème** : Si l'utilisateur est hors-ligne, les events ne peuvent pas être envoyés immédiatement.

**Solution** :
1. **Stockage local** : Events non envoyés dans `localStorage`
   - Clé : `analytics_queue`
   - Format : Array JSON d'events

2. **Envoi différé** :
   - Écouter `window.addEventListener('online')`
   - Vider la queue dès reconnexion

**Implémentation** :
```javascript
// frontend/src/utils/analytics.js
const QUEUE_KEY = 'analytics_queue';

function queueEvent(event) {
  const queue = JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]');
  queue.push(event);
  localStorage.setItem(QUEUE_KEY, JSON.stringify(queue));
}

function sendEvent(event) {
  if (!navigator.onLine) {
    queueEvent(event);
    return;
  }
  
  // Envoyer immédiatement
  fetch('/api/analytics/track', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(event)
  }).catch(() => queueEvent(event)); // Fallback si échec
}

function flushQueue() {
  if (!navigator.onLine) return;
  
  const queue = JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]');
  if (queue.length === 0) return;
  
  fetch('/api/analytics/track-batch', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ events: queue })
  }).then(() => {
    localStorage.setItem(QUEUE_KEY, '[]'); // Vider la queue
  });
}

window.addEventListener('online', flushQueue);
```

---

### E. Opt-in Utilisateur (RGPD)

**Exigence** : Conformité RGPD - consentement explicite pour collecte de données

**Implémentation** :
1. **Modal de consentement** :
   - Affichée au premier lancement
   - Texte : "Autoriser le partage anonyme de statistiques d'utilisation pour améliorer l'app"
   - Options : "Accepter" | "Refuser"

2. **Stockage du choix** :
   - `localStorage.setItem('analytics_consent', 'true'|'false')`
   - Vérifier avant chaque tracking

3. **Paramètres utilisateur** :
   - Ajouter toggle dans `/profile` ou Settings
   - Permettre changement à tout moment

**Implémentation** :
```javascript
// frontend/src/utils/analytics.js
function hasConsent() {
  return localStorage.getItem('analytics_consent') === 'true';
}

function trackEvent(eventType, data) {
  if (!hasConsent()) {
    console.log('[Analytics] User opted out, event not tracked:', eventType);
    return;
  }
  
  const event = {
    event_type: eventType,
    timestamp: new Date().toISOString(),
    user_id: getUserId(),
    ...data
  };
  
  sendEvent(event);
}
```

**Composant React** :
```jsx
// frontend/src/components/ui/AnalyticsConsentModal.jsx
const AnalyticsConsentModal = ({ isOpen, onClose }) => {
  const handleAccept = () => {
    localStorage.setItem('analytics_consent', 'true');
    onClose();
  };
  
  const handleDecline = () => {
    localStorage.setItem('analytics_consent', 'false');
    onClose();
  };
  
  return (
    <Modal isOpen={isOpen}>
      <h2>📊 Amélioration de l'expérience</h2>
      <p>
        Autorisez-vous le partage anonyme de statistiques d'utilisation 
        pour nous aider à améliorer Travel Trip and Tips ?
      </p>
      <p className="text-sm text-gray-600">
        Vos données personnelles restent privées. Vous pouvez modifier ce choix 
        à tout moment dans les paramètres.
      </p>
      <button onClick={handleAccept}>Accepter</button>
      <button onClick={handleDecline}>Refuser</button>
    </Modal>
  );
};
```

---

## 🔗 INTÉGRATION GOOGLE SHEETS API

### Configuration Google Cloud

**Étapes** :
1. **Créer un projet Google Cloud** :
   - Console : https://console.cloud.google.com/
   - Activer l'API Google Sheets

2. **Créer une clé de service (Service Account)** :
   - IAM & Admin → Service Accounts → Create
   - Télécharger le fichier JSON des credentials

3. **Partager le Google Sheet** :
   - Ouvrir le spreadsheet cible
   - Partager avec l'email du Service Account (ex: `ttt-analytics@project-id.iam.gserviceaccount.com`)
   - Accès : "Éditeur"

4. **Environnement Backend** :
   - Stocker le JSON dans `backend/.env` ou fichier séparé
   - Variables :
     ```
     GOOGLE_SHEETS_CREDENTIALS_FILE=/path/to/credentials.json
     GOOGLE_SHEETS_SPREADSHEET_ID=1abc...xyz
     ```

---

### Implémentation Backend (FastAPI)

**Installation** :
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

**Code Python** :
```python
# backend/services/analytics_service.py
from google.oauth2 import service_account
from googleapiclient.discovery import build
import os

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SPREADSHEET_ID = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
CREDENTIALS_FILE = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE')

def get_sheets_service():
    creds = service_account.Credentials.from_service_account_file(
        CREDENTIALS_FILE, scopes=SCOPES
    )
    service = build('sheets', 'v4', credentials=creds)
    return service

def append_event_to_sheet(event_data: dict):
    service = get_sheets_service()
    sheet = service.spreadsheets()
    
    event_type = event_data.get('event_type')
    sheet_name = f"{event_type}_EVENTS"  # Ex: SESSION_EVENTS
    
    # Convertir l'event dict en row (liste de valeurs)
    row = [
        event_data.get('timestamp'),
        event_data.get('user_id'),
        event_data.get('session_id'),
        # ... tous les champs selon event_type
    ]
    
    # Ajouter la ligne au sheet
    body = {'values': [row]}
    result = sheet.values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=f"{sheet_name}!A:Z",
        valueInputOption='RAW',
        body=body
    ).execute()
    
    return result
```

**Endpoint API** :
```python
# backend/server.py
from services.analytics_service import append_event_to_sheet
from pydantic import BaseModel

class AnalyticsEvent(BaseModel):
    event_type: str
    timestamp: str
    user_id: str
    session_id: str = None
    # ... autres champs selon event_type

@app.post("/api/analytics/track")
async def track_analytics_event(event: AnalyticsEvent):
    try:
        # Vérifier le consentement (optionnel si déjà fait côté frontend)
        result = append_event_to_sheet(event.dict())
        return {"status": "success", "spreadsheet_updated": True}
    except Exception as e:
        print(f"Error tracking analytics: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/analytics/track-batch")
async def track_analytics_batch(events: dict):
    # Pour le flush de la queue hors-ligne
    try:
        for event in events.get('events', []):
            append_event_to_sheet(event)
        return {"status": "success", "count": len(events.get('events', []))}
    except Exception as e:
        return {"status": "error", "message": str(e)}
```

---

### Structure Google Sheet

**Spreadsheet** : `TTT_Analytics_Data`

**Onglets (Sheets)** :
1. `SESSION_EVENTS` - Colonnes :
   - A: Timestamp
   - B: User_ID
   - C: Session_ID
   - D: Session_Start
   - E: Session_End
   - F: Session_Duration_s
   - G: Nb_Recherches
   - H: Filtres_Utilises
   - I: Mode_Compte
   - J: Langue
   - K: Pays

2. `ENGAGEMENT_EVENTS` - Colonnes :
   - A: Timestamp
   - B: User_ID
   - C: Session_ID
   - D: Nb_Recherches
   - E: Type_Filtre
   - F: Nb_Clics_Activite
   - G: Nb_Favoris
   - H: Nb_Partages
   - I: Feedback_Poste

3. `MONETISATION_EVENTS` - Colonnes :
   - A: Timestamp
   - B: User_ID
   - C: Session_ID
   - D: TTT_Utilises
   - E: TTT_Achetes
   - F: Revenus_EUR
   - G: Type_Achat
   - H: Source_Paiement
   - I: Transaction_ID

4. `FIDELISATION_EVENTS` - Colonnes :
   - A: Timestamp
   - B: User_ID
   - C: Date_Premiere_Connexion
   - D: Date_Derniere_Connexion
   - E: Nb_Sessions
   - F: Est_Actif_J7
   - G: Est_Actif_J30
   - H: Desinstalle

5. `EXPERIENCE_SATISFACTION_EVENTS` - Colonnes :
   - A: Timestamp
   - B: User_ID
   - C: Session_ID
   - D: Type_Feedback
   - E: Note_1_5
   - F: Temps_Avant_Premier_Feedback_min
   - G: Message_Feedback

**Onglet DASHBOARD** (formules Google Sheets) :
```
=QUERY(SESSION_EVENTS!A:K, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY()-1,"YYYY-MM-DD")&"'")  // DAU
=QUERY(SESSION_EVENTS!A:K, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY()-30,"YYYY-MM-DD")&"'")  // MAU
=DAU/MAU  // DAU/MAU Ratio
=COUNTIF(MONETISATION_EVENTS!G:G, "Premium") / COUNTA(SESSION_EVENTS!B:B)  // Taux conversion Premium
=AVERAGE(EXPERIENCE_SATISFACTION_EVENTS!E:E)  // Note moyenne satisfaction
```

---

## 📍 POINTS D'INTÉGRATION DANS L'APP

### Frontend (React)

**Fichier principal** : `/app/frontend/src/utils/analytics.js`

**Fonctions à créer** :
```javascript
// Initialisation
export function initAnalytics() { ... }

// Tracking
export function trackSession(data) { ... }
export function trackEngagement(data) { ... }
export function trackMonetisation(data) { ... }
export function trackFidelisation(data) { ... }
export function trackSatisfaction(data) { ... }

// Helpers
export function getSessionId() { ... }
export function getUserId() { ... }
export function getUserCountry() { ... }
```

**Points d'intégration** :
1. **App.js - `useEffect` global** :
   ```javascript
   useEffect(() => {
     initAnalytics();
     trackSession({ ... });
   }, []);
   ```

2. **FilterSelectionComponent / SimpleFilterModal** :
   ```javascript
   const handleSearch = () => {
     trackEngagement({
       nb_recherches: 1,
       type_filtre: 'Simple'
     });
     // ... logique de recherche
   };
   ```

3. **ResultsPage - Clic sur activité** :
   ```javascript
   const handleActivityClick = (activityId) => {
     trackEngagement({
       nb_clics_activite: 1
     });
     // ... afficher activité
   };
   ```

4. **OptimizedTTTShopModal - Achat TTT** :
   ```javascript
   const handlePurchaseSuccess = (amount, tttCount) => {
     trackMonetisation({
       ttt_achetes: tttCount,
       revenus_eur: amount,
       type_achat: 'TTT',
       source_paiement: 'Stripe'
     });
   };
   ```

5. **FeedbackModal - Soumission feedback** :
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

### Backend (FastAPI)

**Fichier principal** : `/app/backend/services/analytics_service.py`

**Endpoints à créer** :
```python
# backend/server.py

@app.post("/api/analytics/track")
async def track_analytics_event(event: AnalyticsEvent):
    """Track single event to Google Sheets"""
    pass

@app.post("/api/analytics/track-batch")
async def track_analytics_batch(events: dict):
    """Track multiple events (offline queue flush)"""
    pass

@app.get("/api/analytics/get-country")
async def get_user_country(request: Request):
    """Get user country from IP"""
    pass

@app.get("/api/analytics/user-stats/{user_id}")
async def get_user_stats(user_id: str):
    """Get user analytics stats (nb_sessions, first_login, etc.)"""
    pass
```

**Hooks sur événements existants** :
1. **Consommation de TTT** (`/api/credits/consume`) :
   - Ajouter appel à `track_monetisation()`

2. **Achat Stripe** (`/api/stripe/webhook`) :
   - Ajouter appel à `track_monetisation()` après succès

3. **Création utilisateur** (`/api/auth/...`) :
   - Initialiser `date_premiere_connexion`

---

## 📊 MÉTRIQUES CALCULÉES (Dashboard Google Sheets)

### KPIs Clés

**1. DAU (Daily Active Users)** :
```sql
=QUERY(SESSION_EVENTS!A:B, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '" & TEXT(TODAY(), "YYYY-MM-DD") & "'")
```

**2. MAU (Monthly Active Users)** :
```sql
=QUERY(SESSION_EVENTS!A:B, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '" & TEXT(TODAY()-30, "YYYY-MM-DD") & "'")
```

**3. DAU/MAU Ratio** :
```sql
=DAU_CELL / MAU_CELL
```

**4. Taux de Conversion Premium** :
```sql
=COUNTIF(MONETISATION_EVENTS!G:G, "Premium") / COUNTA(SESSION_EVENTS!B:B) * 100
```

**5. ARPU (Average Revenue Per User)** :
```sql
=SUM(MONETISATION_EVENTS!F:F) / COUNTA(UNIQUE(SESSION_EVENTS!B:B))
```

**6. Taux de Rétention J7** :
```sql
=COUNTIF(FIDELISATION_EVENTS!F:F, TRUE) / COUNTA(FIDELISATION_EVENTS!B:B) * 100
```

**7. Note Moyenne Satisfaction** :
```sql
=AVERAGE(EXPERIENCE_SATISFACTION_EVENTS!E:E)
```

**8. Nb Feedbacks par Type** :
```sql
=QUERY(EXPERIENCE_SATISFACTION_EVENTS!D:D, "SELECT D, COUNT(D) GROUP BY D")
```

---

## ⚠️ CONSIDÉRATIONS IMPORTANTES

### Sécurité

1. **Credentials Google** :
   - ❌ Ne JAMAIS commit le fichier JSON credentials
   - ✅ Stocker dans variable d'environnement ou secret manager
   - ✅ Ajouter au `.gitignore`

2. **User ID** :
   - Si opt-out, utiliser UUID anonyme au lieu de l'email
   - Hash l'email si nécessaire : `SHA256(user_email)`

3. **Rate Limiting** :
   - Google Sheets API : 300 requêtes/minute
   - Implémenter batch updates toutes les 30 secondes si volume élevé

---

### Performance

1. **Batch Updates** :
   - Accumuler les events pendant 30 secondes
   - Envoyer en batch via `/api/analytics/track-batch`
   - Réduit les appels API de 95%

2. **Async Processing** :
   - Ne pas bloquer l'UI pour le tracking
   - Utiliser `fetch()` sans `await` si non-critique

3. **Limitations Google Sheets** :
   - Max 10 millions de cellules par spreadsheet
   - Si dépassé, créer un nouveau spreadsheet chaque mois

---

### RGPD & Conformité

1. **Droit à l'oubli** :
   - Endpoint `/api/analytics/delete-user-data/{user_id}`
   - Supprimer toutes les lignes Google Sheets avec cet user_id

2. **Export des données** :
   - Endpoint `/api/analytics/export-user-data/{user_id}`
   - Retourner JSON de tous les events de l'utilisateur

3. **Consentement** :
   - Opt-in obligatoire (modal au premier lancement)
   - Opt-out possible à tout moment (Settings)
   - Aucun tracking si refus

---

## 🚀 PLAN D'IMPLÉMENTATION

### Phase 1 : Configuration (1-2 jours)
- [ ] Créer projet Google Cloud
- [ ] Activer Google Sheets API
- [ ] Créer Service Account + télécharger JSON
- [ ] Créer Google Sheet `TTT_Analytics_Data` avec 5 onglets
- [ ] Partager Sheet avec Service Account email
- [ ] Configurer variables d'environnement backend

### Phase 2 : Backend (2-3 jours)
- [ ] Installer dépendances Python (`google-api-python-client`)
- [ ] Créer `analytics_service.py`
- [ ] Implémenter `append_event_to_sheet()`
- [ ] Créer endpoints API :
  - `/api/analytics/track`
  - `/api/analytics/track-batch`
  - `/api/analytics/get-country`
- [ ] Tester envoi manuel d'events au Sheet

### Phase 3 : Frontend (3-4 jours)
- [ ] Créer `utils/analytics.js`
- [ ] Implémenter système de sessions (UUID, timeout 30min)
- [ ] Implémenter queue hors-ligne (localStorage)
- [ ] Créer `AnalyticsConsentModal.jsx`
- [ ] Intégrer tracking dans :
  - App.js (session)
  - FilterSelectionComponent (engagement)
  - ResultsPage (clics activité)
  - OptimizedTTTShopModal (monétisation)
  - FeedbackModal (satisfaction)

### Phase 4 : Hooks Backend (1-2 jours)
- [ ] Ajouter tracking dans `/api/credits/consume`
- [ ] Ajouter tracking dans `/api/stripe/webhook`
- [ ] Ajouter tracking dans `/api/auth/...`
- [ ] Calculer `date_premiere_connexion` pour nouveaux users

### Phase 5 : Dashboard (1 jour)
- [ ] Créer onglet `DASHBOARD` dans Google Sheet
- [ ] Ajouter formules pour :
  - DAU / MAU / DAU_MAU_Ratio
  - Taux conversion Premium
  - ARPU
  - Rétention J7 / J30
  - Note moyenne satisfaction
  - Distribution feedbacks par type

### Phase 6 : Tests & Validation (2-3 jours)
- [ ] Tests unitaires backend (pytest)
- [ ] Tests E2E frontend (Playwright)
- [ ] Vérifier que tous les events arrivent dans Google Sheets
- [ ] Tester mode hors-ligne (queue + flush)
- [ ] Tester opt-out (aucun event envoyé)
- [ ] Vérifier calculs dashboard (DAU/MAU corrects)

### Phase 7 : Déploiement (1 jour)
- [ ] Déployer backend avec credentials Google
- [ ] Déployer frontend avec analytics activés
- [ ] Monitoring erreurs (Sentry ou logs)
- [ ] Documentation utilisateur (comment opt-out)

---

## 📞 SUPPORT & CONTACT

**Pour questions techniques** :
- Repository GitHub : [lien]
- Documentation API : `/api/docs` (Swagger)
- Email support : support@ttt-app.com

**Pour accès Google Sheets** :
- Spreadsheet ID : [à fournir après création]
- Dashboard URL : [lien Google Sheets]

---

## 📝 CHECKLIST FINALE

Avant de considérer l'intégration terminée :

- [ ] Tous les events (SESSION, ENGAGEMENT, MONETISATION, FIDELISATION, EXPERIENCE_SATISFACTION) sont trackés
- [ ] Google Sheets reçoit correctement les events (vérifier 5 onglets remplis)
- [ ] Dashboard affiche les KPIs (DAU, MAU, DAU/MAU, conversion, rétention)
- [ ] Mode hors-ligne fonctionne (events envoyés après reconnexion)
- [ ] Opt-in modal s'affiche au premier lancement
- [ ] Opt-out désactive complètement le tracking
- [ ] Aucune credential Google dans le code source (uniquement .env)
- [ ] Tests automatisés passent (backend + frontend)
- [ ] Documentation mise à jour (README + API docs)

---

**Version** : 1.0  
**Date** : 20 Janvier 2025  
**Auteur** : Équipe TTT Dev  
**Destinataire** : Équipe Emergent SH (Support & Intégration)
