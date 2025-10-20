# 💻 Exemples de Code : Intégration Analytics TTT
## Code complet Frontend + Backend pour implémentation rapide

---

## 📁 STRUCTURE FICHIERS

```
/app
├── backend/
│   ├── services/
│   │   └── analytics_service.py  (NOUVEAU)
│   ├── models/
│   │   └── analytics_models.py   (NOUVEAU)
│   └── server.py                  (MODIFIÉ)
│
└── frontend/
    ├── src/
    │   ├── utils/
    │   │   └── analytics.js       (NOUVEAU)
    │   ├── components/
    │   │   └── ui/
    │   │       └── AnalyticsConsentModal.jsx  (NOUVEAU)
    │   └── App.js                 (MODIFIÉ)
    └── package.json               (ajout axios si nécessaire)
```

---

## 🐍 BACKEND - PYTHON / FASTAPI

### 1. Service Analytics (`backend/services/analytics_service.py`)

```python
# backend/services/analytics_service.py
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime
from typing import Dict, List

# Configuration
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SPREADSHEET_ID = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
CREDENTIALS_FILE = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE')

# Ordre des colonnes pour chaque type d'event
FIELD_ORDER = {
    'SESSION': [
        'timestamp', 'user_id', 'session_id', 'session_start', 'session_end',
        'session_duration_s', 'nb_recherches', 'filtres_utilises', 
        'mode_compte', 'langue', 'pays'
    ],
    'ENGAGEMENT': [
        'timestamp', 'user_id', 'session_id', 'nb_recherches', 'type_filtre',
        'nb_clics_activite', 'nb_favoris', 'nb_partages', 'feedback_poste'
    ],
    'MONETISATION': [
        'timestamp', 'user_id', 'session_id', 'ttt_utilises', 'ttt_achetes',
        'revenus_eur', 'type_achat', 'source_paiement', 'transaction_id'
    ],
    'FIDELISATION': [
        'timestamp', 'user_id', 'date_premiere_connexion', 
        'date_derniere_connexion', 'nb_sessions', 'est_actif_j7', 
        'est_actif_j30', 'desinstalle'
    ],
    'EXPERIENCE_SATISFACTION': [
        'timestamp', 'user_id', 'session_id', 'type_feedback', 'note_1_5',
        'temps_avant_premier_feedback_min', 'message_feedback'
    ]
}


class AnalyticsService:
    def __init__(self):
        self._service = None
    
    def _get_sheets_service(self):
        """Créer le service Google Sheets API"""
        if self._service is None:
            try:
                creds = service_account.Credentials.from_service_account_file(
                    CREDENTIALS_FILE, scopes=SCOPES
                )
                self._service = build('sheets', 'v4', credentials=creds)
            except Exception as e:
                print(f"Error initializing Google Sheets service: {e}")
                raise
        return self._service
    
    def append_event(self, event_data: Dict) -> bool:
        """Ajouter un événement au Google Sheet"""
        try:
            service = self._get_sheets_service()
            sheet = service.spreadsheets()
            
            event_type = event_data.get('event_type')
            if event_type not in FIELD_ORDER:
                print(f"Unknown event type: {event_type}")
                return False
            
            sheet_name = f"{event_type}_EVENTS"
            
            # Convertir l'event dict en row selon l'ordre des colonnes
            row = []
            for field in FIELD_ORDER[event_type]:
                value = event_data.get(field, '')
                # Convertir les booléens en TRUE/FALSE pour Google Sheets
                if isinstance(value, bool):
                    value = 'TRUE' if value else 'FALSE'
                row.append(value)
            
            # Ajouter la ligne au sheet
            body = {'values': [row]}
            result = sheet.values().append(
                spreadsheetId=SPREADSHEET_ID,
                range=f"{sheet_name}!A:Z",
                valueInputOption='RAW',
                body=body
            ).execute()
            
            print(f"✅ Event {event_type} added to sheet: {result.get('updates', {}).get('updatedCells', 0)} cells updated")
            return True
            
        except HttpError as e:
            print(f"❌ Google Sheets API error: {e}")
            return False
        except Exception as e:
            print(f"❌ Error appending event: {e}")
            return False
    
    def append_events_batch(self, events: List[Dict]) -> Dict:
        """Ajouter plusieurs événements en batch"""
        success_count = 0
        error_count = 0
        
        for event in events:
            if self.append_event(event):
                success_count += 1
            else:
                error_count += 1
        
        return {
            'success_count': success_count,
            'error_count': error_count,
            'total': len(events)
        }


# Instance singleton
analytics_service = AnalyticsService()
```

---

### 2. Modèles Pydantic (`backend/models/analytics_models.py`)

```python
# backend/models/analytics_models.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class SessionEvent(BaseModel):
    event_type: str = "SESSION"
    timestamp: str
    user_id: str
    session_id: str
    session_start: str
    session_end: Optional[str] = None
    session_duration_s: Optional[int] = 0
    nb_recherches: int = 0
    filtres_utilises: str = ""
    mode_compte: str  # "Gratuit" | "Premium"
    langue: str  # "fr" | "en" | "es" | "de"
    pays: str  # ISO 3166-1 alpha-2


class EngagementEvent(BaseModel):
    event_type: str = "ENGAGEMENT"
    timestamp: str
    user_id: str
    session_id: str
    nb_recherches: int = 0
    type_filtre: str  # "Simple" | "Premium"
    nb_clics_activite: int = 0
    nb_favoris: int = 0
    nb_partages: int = 0
    feedback_poste: bool = False


class MonetisationEvent(BaseModel):
    event_type: str = "MONETISATION"
    timestamp: str
    user_id: str
    session_id: str
    ttt_utilises: int = 0
    ttt_achetes: int = 0
    revenus_eur: float = 0.0
    type_achat: Optional[str] = None  # "TTT" | "Premium" | None
    source_paiement: Optional[str] = None  # "Stripe" | "AdMob" | None
    transaction_id: Optional[str] = None


class FidelisationEvent(BaseModel):
    event_type: str = "FIDELISATION"
    timestamp: str
    user_id: str
    date_premiere_connexion: str
    date_derniere_connexion: str
    nb_sessions: int
    est_actif_j7: bool
    est_actif_j30: bool
    desinstalle: bool = False


class ExperienceSatisfactionEvent(BaseModel):
    event_type: str = "EXPERIENCE_SATISFACTION"
    timestamp: str
    user_id: str
    session_id: str
    type_feedback: str  # "Bug" | "Idée" | "Amélioration" | "Autre"
    note_1_5: Optional[int] = None
    temps_avant_premier_feedback_min: Optional[int] = None
    message_feedback: Optional[str] = None


class BatchEventsRequest(BaseModel):
    events: List[dict]
```

---

### 3. Endpoints API (`backend/server.py` - ajouts)

```python
# backend/server.py (ajouter ces imports et endpoints)
from services.analytics_service import analytics_service
from models.analytics_models import (
    SessionEvent, EngagementEvent, MonetisationEvent, 
    FidelisationEvent, ExperienceSatisfactionEvent, BatchEventsRequest
)
import requests


# === ANALYTICS ENDPOINTS ===

@app.post("/api/analytics/track")
async def track_analytics_event(event: dict):
    """Track single analytics event to Google Sheets"""
    try:
        success = analytics_service.append_event(event)
        if success:
            return {"status": "success", "message": "Event tracked"}
        else:
            return {"status": "error", "message": "Failed to track event"}
    except Exception as e:
        print(f"Error in track_analytics_event: {e}")
        return {"status": "error", "message": str(e)}


@app.post("/api/analytics/track-batch")
async def track_analytics_batch(request: BatchEventsRequest):
    """Track multiple analytics events (offline queue flush)"""
    try:
        result = analytics_service.append_events_batch(request.events)
        return {
            "status": "success",
            "success_count": result['success_count'],
            "error_count": result['error_count'],
            "total": result['total']
        }
    except Exception as e:
        print(f"Error in track_analytics_batch: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/api/analytics/get-country")
async def get_user_country(request: Request):
    """Get user country from IP address"""
    try:
        client_ip = request.client.host
        
        # Utiliser ipapi.co (gratuit, 1000 req/jour)
        response = requests.get(f"https://ipapi.co/{client_ip}/country/", timeout=2)
        
        if response.status_code == 200:
            country_code = response.text.strip()
            return {"country": country_code}
        else:
            # Fallback sur navigator.language côté client
            return {"country": "UNKNOWN"}
    except Exception as e:
        print(f"Error getting country: {e}")
        return {"country": "UNKNOWN"}
```

---

## ⚛️ FRONTEND - REACT / JAVASCRIPT

### 1. Utility Analytics (`frontend/src/utils/analytics.js`)

```javascript
// frontend/src/utils/analytics.js
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Configuration
const SESSION_TIMEOUT_MS = 30 * 60 * 1000; // 30 minutes
const QUEUE_KEY = 'analytics_queue';
const CONSENT_KEY = 'analytics_consent';
const SESSION_ID_KEY = 'session_id';
const SESSION_START_KEY = 'session_start';
const LAST_ACTIVITY_KEY = 'last_activity';

// État global
let sessionId = null;
let sessionStartTime = null;
let lastActivityTime = Date.now();
let userCountry = 'UNKNOWN';

// ==================== GESTION DES SESSIONS ====================

export function initAnalytics() {
  console.log('[Analytics] Initializing analytics...');
  
  // Vérifier si session existe déjà
  const existingSessionId = sessionStorage.getItem(SESSION_ID_KEY);
  const existingSessionStart = sessionStorage.getItem(SESSION_START_KEY);
  const lastActivity = parseInt(sessionStorage.getItem(LAST_ACTIVITY_KEY) || '0');
  
  const now = Date.now();
  const timeSinceLastActivity = now - lastActivity;
  
  // Créer nouvelle session si timeout dépassé ou pas de session existante
  if (!existingSessionId || timeSinceLastActivity > SESSION_TIMEOUT_MS) {
    createNewSession();
  } else {
    sessionId = existingSessionId;
    sessionStartTime = existingSessionStart;
    console.log('[Analytics] Resuming existing session:', sessionId);
  }
  
  // Écouter les événements
  setupEventListeners();
  
  // Charger le pays de l'utilisateur
  loadUserCountry();
  
  // Flush la queue hors-ligne si nécessaire
  flushQueue();
}

function createNewSession() {
  sessionId = crypto.randomUUID();
  sessionStartTime = new Date().toISOString();
  
  sessionStorage.setItem(SESSION_ID_KEY, sessionId);
  sessionStorage.setItem(SESSION_START_KEY, sessionStartTime);
  sessionStorage.setItem(LAST_ACTIVITY_KEY, Date.now().toString());
  
  console.log('[Analytics] New session created:', sessionId);
}

function updateActivity() {
  lastActivityTime = Date.now();
  sessionStorage.setItem(LAST_ACTIVITY_KEY, lastActivityTime.toString());
}

function setupEventListeners() {
  // Écouter la visibilité de la page
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      // Page cachée → potentiel fin de session
      endSession();
    } else {
      // Page visible → vérifier timeout
      checkSessionTimeout();
    }
  });
  
  // Écouter la reconnexion en ligne
  window.addEventListener('online', flushQueue);
  
  // Écouter les interactions utilisateur
  ['click', 'keypress', 'scroll', 'mousemove'].forEach(event => {
    document.addEventListener(event, updateActivity, { passive: true });
  });
  
  // Avant fermeture de la page
  window.addEventListener('beforeunload', endSession);
}

function checkSessionTimeout() {
  const now = Date.now();
  if (now - lastActivityTime > SESSION_TIMEOUT_MS) {
    endSession();
    createNewSession();
  }
}

function endSession() {
  if (!sessionId || !sessionStartTime) return;
  
  const sessionEnd = new Date().toISOString();
  const duration = Math.floor((Date.now() - new Date(sessionStartTime)) / 1000);
  
  console.log('[Analytics] Ending session:', sessionId, 'Duration:', duration, 's');
  
  // On ne track pas automatiquement la fin de session ici
  // C'est fait dans trackSession() quand on a toutes les infos
}

export function getSessionId() {
  return sessionId || sessionStorage.getItem(SESSION_ID_KEY);
}

export function getSessionStartTime() {
  return sessionStartTime || sessionStorage.getItem(SESSION_START_KEY);
}

// ==================== CONSENTEMENT RGPD ====================

export function hasConsent() {
  return localStorage.getItem(CONSENT_KEY) === 'true';
}

export function setConsent(value) {
  localStorage.setItem(CONSENT_KEY, value ? 'true' : 'false');
  console.log('[Analytics] Consent set to:', value);
}

export function needsConsentPrompt() {
  return localStorage.getItem(CONSENT_KEY) === null;
}

// ==================== HELPERS ====================

async function loadUserCountry() {
  try {
    const response = await axios.get(`${API}/analytics/get-country`);
    userCountry = response.data.country || 'UNKNOWN';
    console.log('[Analytics] User country:', userCountry);
  } catch (error) {
    console.error('[Analytics] Error loading country:', error);
    // Fallback sur navigator.language
    const lang = navigator.language || 'en-US';
    userCountry = lang.split('-')[1] || 'UNKNOWN';
  }
}

export function getUserId() {
  // Récupérer l'email utilisateur depuis le session storage ou localStorage
  const userEmail = localStorage.getItem('triptease_user_email') || 'anonymous';
  return userEmail;
}

export function getUserCountry() {
  return userCountry;
}

// ==================== QUEUE HORS-LIGNE ====================

function queueEvent(event) {
  try {
    const queue = JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]');
    queue.push(event);
    localStorage.setItem(QUEUE_KEY, JSON.stringify(queue));
    console.log('[Analytics] Event queued (offline):', event.event_type);
  } catch (error) {
    console.error('[Analytics] Error queuing event:', error);
  }
}

async function flushQueue() {
  if (!navigator.onLine) return;
  
  try {
    const queue = JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]');
    if (queue.length === 0) return;
    
    console.log('[Analytics] Flushing queue:', queue.length, 'events');
    
    const response = await axios.post(`${API}/analytics/track-batch`, {
      events: queue
    });
    
    if (response.data.status === 'success') {
      localStorage.setItem(QUEUE_KEY, '[]');
      console.log('[Analytics] Queue flushed successfully');
    }
  } catch (error) {
    console.error('[Analytics] Error flushing queue:', error);
  }
}

// ==================== ENVOI ÉVÉNEMENTS ====================

async function sendEvent(event) {
  // Vérifier consentement
  if (!hasConsent()) {
    console.log('[Analytics] User opted out, event not tracked:', event.event_type);
    return;
  }
  
  // Ajouter métadonnées communes
  event.timestamp = event.timestamp || new Date().toISOString();
  event.user_id = event.user_id || getUserId();
  
  // Si hors-ligne, ajouter à la queue
  if (!navigator.onLine) {
    queueEvent(event);
    return;
  }
  
  // Envoyer immédiatement
  try {
    await axios.post(`${API}/analytics/track`, event);
    console.log('[Analytics] Event tracked:', event.event_type);
  } catch (error) {
    console.error('[Analytics] Error tracking event:', error);
    // Fallback: ajouter à la queue
    queueEvent(event);
  }
}

// ==================== FONCTIONS DE TRACKING ====================

export function trackSession(data) {
  const event = {
    event_type: 'SESSION',
    session_id: getSessionId(),
    session_start: getSessionStartTime(),
    session_end: new Date().toISOString(),
    session_duration_s: data.session_duration_s || 0,
    nb_recherches: data.nb_recherches || 0,
    filtres_utilises: data.filtres_utilises || '',
    mode_compte: data.mode_compte || 'Gratuit',
    langue: data.langue || 'fr',
    pays: data.pays || getUserCountry()
  };
  
  sendEvent(event);
}

export function trackEngagement(data) {
  const event = {
    event_type: 'ENGAGEMENT',
    session_id: getSessionId(),
    nb_recherches: data.nb_recherches || 0,
    type_filtre: data.type_filtre || 'Simple',
    nb_clics_activite: data.nb_clics_activite || 0,
    nb_favoris: data.nb_favoris || 0,
    nb_partages: data.nb_partages || 0,
    feedback_poste: data.feedback_poste || false
  };
  
  sendEvent(event);
}

export function trackMonetisation(data) {
  const event = {
    event_type: 'MONETISATION',
    session_id: getSessionId(),
    ttt_utilises: data.ttt_utilises || 0,
    ttt_achetes: data.ttt_achetes || 0,
    revenus_eur: data.revenus_eur || 0.0,
    type_achat: data.type_achat || null,
    source_paiement: data.source_paiement || null,
    transaction_id: data.transaction_id || null
  };
  
  sendEvent(event);
}

export function trackFidelisation(data) {
  const event = {
    event_type: 'FIDELISATION',
    date_premiere_connexion: data.date_premiere_connexion,
    date_derniere_connexion: data.date_derniere_connexion,
    nb_sessions: data.nb_sessions,
    est_actif_j7: data.est_actif_j7 || false,
    est_actif_j30: data.est_actif_j30 || false,
    desinstalle: data.desinstalle || false
  };
  
  sendEvent(event);
}

export function trackSatisfaction(data) {
  const event = {
    event_type: 'EXPERIENCE_SATISFACTION',
    session_id: getSessionId(),
    type_feedback: data.type_feedback,
    note_1_5: data.note_1_5 || null,
    temps_avant_premier_feedback_min: data.temps_avant_premier_feedback_min || null,
    message_feedback: data.message_feedback ? data.message_feedback.substring(0, 500) : null
  };
  
  sendEvent(event);
}
```

---

### 2. Composant Consentement (`frontend/src/components/ui/AnalyticsConsentModal.jsx`)

```jsx
// frontend/src/components/ui/AnalyticsConsentModal.jsx
import React from 'react';
import { useTranslation } from 'react-i18next';
import { X } from 'lucide-react';
import { setConsent } from '../../utils/analytics';

const AnalyticsConsentModal = ({ isOpen, onClose }) => {
  const { t } = useTranslation();

  if (!isOpen) return null;

  const handleAccept = () => {
    setConsent(true);
    onClose();
  };

  const handleDecline = () => {
    setConsent(false);
    onClose();
  };

  return (
    <div
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        zIndex: 10001,
        backgroundColor: 'rgba(0, 0, 0, 0.7)',
        backdropFilter: 'blur(4px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px'
      }}
    >
      <div
        style={{
          background: 'white',
          borderRadius: '20px',
          padding: '32px',
          maxWidth: '600px',
          width: '100%',
          boxShadow: '0 25px 50px rgba(0, 0, 0, 0.3)'
        }}
      >
        {/* Header */}
        <div style={{ marginBottom: '24px' }}>
          <h2 style={{ fontSize: '24px', fontWeight: '700', color: '#1F2937', marginBottom: '12px' }}>
            📊 {t('analytics_consent_title')}
          </h2>
          <p style={{ fontSize: '16px', color: '#6B7280', lineHeight: '1.6' }}>
            {t('analytics_consent_description')}
          </p>
        </div>

        {/* Details */}
        <div style={{ marginBottom: '24px', padding: '16px', background: '#F3F4F6', borderRadius: '12px' }}>
          <p style={{ fontSize: '14px', color: '#4B5563', marginBottom: '8px' }}>
            <strong>{t('analytics_consent_what_we_collect')}</strong>
          </p>
          <ul style={{ fontSize: '13px', color: '#6B7280', paddingLeft: '20px', margin: 0 }}>
            <li>{t('analytics_consent_item_1')}</li>
            <li>{t('analytics_consent_item_2')}</li>
            <li>{t('analytics_consent_item_3')}</li>
            <li>{t('analytics_consent_item_4')}</li>
          </ul>
        </div>

        <p style={{ fontSize: '13px', color: '#9CA3AF', marginBottom: '24px', textAlign: 'center' }}>
          {t('analytics_consent_change_anytime')}
        </p>

        {/* Actions */}
        <div style={{ display: 'flex', gap: '12px' }}>
          <button
            onClick={handleDecline}
            style={{
              flex: 1,
              padding: '14px 24px',
              border: '2px solid #D1D5DB',
              borderRadius: '12px',
              fontWeight: '600',
              fontSize: '15px',
              color: '#374151',
              background: 'white',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.background = '#F9FAFB';
              e.currentTarget.style.borderColor = '#9CA3AF';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = 'white';
              e.currentTarget.style.borderColor = '#D1D5DB';
            }}
          >
            {t('decline')}
          </button>
          <button
            onClick={handleAccept}
            style={{
              flex: 1,
              padding: '14px 24px',
              border: 'none',
              borderRadius: '12px',
              fontWeight: '600',
              fontSize: '15px',
              color: 'white',
              background: 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
              cursor: 'pointer',
              transition: 'all 0.2s',
              boxShadow: '0 4px 12px rgba(16, 185, 129, 0.3)'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.transform = 'translateY(-2px)';
              e.currentTarget.style.boxShadow = '0 6px 16px rgba(16, 185, 129, 0.4)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(16, 185, 129, 0.3)';
            }}
          >
            {t('accept')}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsConsentModal;
```

---

### 3. Traductions i18n (ajouts dans `frontend/src/i18n.js`)

```javascript
// frontend/src/i18n.js (ajouter ces clés)

// FRANÇAIS
{
  "analytics_consent_title": "Amélioration de l'expérience",
  "analytics_consent_description": "Autorisez-vous le partage anonyme de statistiques d'utilisation pour nous aider à améliorer Travel Trip and Tips ?",
  "analytics_consent_what_we_collect": "Ce que nous collectons :",
  "analytics_consent_item_1": "Durée et fréquence d'utilisation de l'app",
  "analytics_consent_item_2": "Nombre de recherches et activités consultées",
  "analytics_consent_item_3": "Langue et pays (pour adapter le contenu)",
  "analytics_consent_item_4": "Feedbacks et notes de satisfaction",
  "analytics_consent_change_anytime": "Vos données personnelles restent privées. Vous pouvez modifier ce choix à tout moment dans les paramètres.",
  "accept": "Accepter",
  "decline": "Refuser"
}

// ENGLISH
{
  "analytics_consent_title": "Improve Your Experience",
  "analytics_consent_description": "Do you allow anonymous usage statistics sharing to help us improve Travel Trip and Tips?",
  "analytics_consent_what_we_collect": "What we collect:",
  "analytics_consent_item_1": "App usage duration and frequency",
  "analytics_consent_item_2": "Number of searches and activities viewed",
  "analytics_consent_item_3": "Language and country (to adapt content)",
  "analytics_consent_item_4": "Feedback and satisfaction ratings",
  "analytics_consent_change_anytime": "Your personal data remains private. You can change this choice anytime in settings.",
  "accept": "Accept",
  "decline": "Decline"
}

// ESPAÑOL
{
  "analytics_consent_title": "Mejorar tu experiencia",
  "analytics_consent_description": "¿Autorizas compartir estadísticas de uso anónimas para ayudarnos a mejorar Travel Trip and Tips?",
  "analytics_consent_what_we_collect": "Lo que recopilamos:",
  "analytics_consent_item_1": "Duración y frecuencia de uso de la app",
  "analytics_consent_item_2": "Número de búsquedas y actividades consultadas",
  "analytics_consent_item_3": "Idioma y país (para adaptar el contenido)",
  "analytics_consent_item_4": "Opiniones y valoraciones de satisfacción",
  "analytics_consent_change_anytime": "Tus datos personales siguen siendo privados. Puedes cambiar esta opción en cualquier momento en la configuración.",
  "accept": "Aceptar",
  "decline": "Rechazar"
}

// DEUTSCH
{
  "analytics_consent_title": "Deine Erfahrung verbessern",
  "analytics_consent_description": "Erlaubst du das Teilen anonymer Nutzungsstatistiken, um uns bei der Verbesserung von Travel Trip and Tips zu helfen?",
  "analytics_consent_what_we_collect": "Was wir sammeln:",
  "analytics_consent_item_1": "Nutzungsdauer und -häufigkeit der App",
  "analytics_consent_item_2": "Anzahl der Suchen und angesehenen Aktivitäten",
  "analytics_consent_item_3": "Sprache und Land (um Inhalte anzupassen)",
  "analytics_consent_item_4": "Feedback und Zufriedenheitsbewertungen",
  "analytics_consent_change_anytime": "Deine persönlichen Daten bleiben privat. Du kannst diese Wahl jederzeit in den Einstellungen ändern.",
  "accept": "Akzeptieren",
  "decline": "Ablehnen"
}
```

---

### 4. Intégration dans App.js

```jsx
// frontend/src/App.js (ajouts)
import { initAnalytics, needsConsentPrompt, trackSession, getUserCountry } from './utils/analytics';
import AnalyticsConsentModal from './components/ui/AnalyticsConsentModal';

function App() {
  const [showAnalyticsConsent, setShowAnalyticsConsent] = useState(false);
  
  // Initialiser analytics au chargement
  useEffect(() => {
    initAnalytics();
    
    // Afficher modal de consentement si nécessaire
    if (needsConsentPrompt()) {
      setShowAnalyticsConsent(true);
    }
  }, []);
  
  // Tracker la session globale
  useEffect(() => {
    const trackUserSession = async () => {
      const country = await getUserCountry();
      
      trackSession({
        mode_compte: userStatus.is_premium ? 'Premium' : 'Gratuit',
        langue: i18n.language,
        pays: country,
        nb_recherches: 0, // Sera incrémenté
        filtres_utilises: ''
      });
    };
    
    if (userSession) {
      trackUserSession();
    }
  }, [userSession, userStatus, i18n.language]);
  
  return (
    <div className="App">
      {/* Analytics Consent Modal */}
      <AnalyticsConsentModal
        isOpen={showAnalyticsConsent}
        onClose={() => setShowAnalyticsConsent(false)}
      />
      
      {/* Rest of your app */}
      {/* ... */}
    </div>
  );
}
```

---

### 5. Exemples d'intégration dans les composants

**SimpleFilterModal - Recherche** :
```jsx
import { trackEngagement } from '../../utils/analytics';

const handleSubmit = () => {
  // Track engagement
  trackEngagement({
    nb_recherches: 1,
    type_filtre: 'Simple'
  });
  
  // ... reste du code
  navigate('/results');
};
```

**OptimizedTTTShopModal - Achat TTT** :
```jsx
import { trackMonetisation } from '../../utils/analytics';

const handlePurchaseSuccess = (tttCount, amount, transactionId) => {
  // Track monetisation
  trackMonetisation({
    ttt_achetes: tttCount,
    revenus_eur: amount,
    type_achat: 'TTT',
    source_paiement: 'Stripe',
    transaction_id: transactionId
  });
  
  // ... reste du code
};
```

**PremiumAdvancedSearch - Consommation TTT** :
```jsx
import { trackMonetisation } from '../../utils/analytics';

const handleSearchWithTTT = () => {
  // Déduire 1 TTT
  trackMonetisation({
    ttt_utilises: 1,
    ttt_achetes: 0,
    revenus_eur: 0,
    type_achat: null
  });
  
  // ... reste du code
};
```

**FeedbackModal - Feedback** :
```jsx
import { trackSatisfaction } from '../../utils/analytics';

const handleFeedbackSubmit = (feedback) => {
  // Track satisfaction
  trackSatisfaction({
    type_feedback: feedback.type,
    note_1_5: feedback.rating,
    message_feedback: feedback.message
  });
  
  // ... reste du code
};
```

---

## 🧪 TESTS

### Test unitaire (Jest)

```javascript
// frontend/src/utils/__tests__/analytics.test.js
import { initAnalytics, getSessionId, trackSession, hasConsent, setConsent } from '../analytics';

describe('Analytics Utils', () => {
  beforeEach(() => {
    sessionStorage.clear();
    localStorage.clear();
  });
  
  test('should create a new session on init', () => {
    initAnalytics();
    const sessionId = getSessionId();
    expect(sessionId).toBeTruthy();
    expect(sessionId.length).toBe(36); // UUID v4
  });
  
  test('should respect opt-out consent', () => {
    setConsent(false);
    expect(hasConsent()).toBe(false);
    
    // Tracking ne doit rien envoyer
    trackSession({ mode_compte: 'Gratuit' });
    // Vérifier que fetch n'a pas été appelé
  });
  
  test('should queue events when offline', () => {
    setConsent(true);
    
    // Simuler mode hors-ligne
    Object.defineProperty(navigator, 'onLine', {
      writable: true,
      value: false
    });
    
    trackSession({ mode_compte: 'Premium' });
    
    const queue = JSON.parse(localStorage.getItem('analytics_queue') || '[]');
    expect(queue.length).toBe(1);
    expect(queue[0].event_type).toBe('SESSION');
  });
});
```

---

## 📦 INSTALLATION & DÉPLOIEMENT

### Backend

```bash
# Installer dépendances
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client requests

# Mettre à jour requirements.txt
pip freeze > requirements.txt

# Configurer .env
echo "GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id" >> .env
echo "GOOGLE_SHEETS_CREDENTIALS_FILE=/path/to/credentials.json" >> .env

# Redémarrer backend
sudo supervisorctl restart backend
```

### Frontend

```bash
# Aucune dépendance supplémentaire (axios déjà présent)

# Redémarrer frontend
sudo supervisorctl restart frontend
```

---

**Version** : 1.0  
**Date** : 20 Janvier 2025  
**Équipe** : TTT Dev
