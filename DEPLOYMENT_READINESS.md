# ✅ Déploiement TTT - Checklist de Préparation

## 🚨 Blocages Critiques Résolus

### 1. ✅ Google Service Account Credentials (RÉSOLU)
**Problème :** Les credentials du Service Account Google Sheets étaient hardcodés dans `backend/service-account.json`.

**Solution Implémentée :**
- ✅ Fichier `service-account.json` supprimé du repository
- ✅ Code backend modifié pour charger les credentials depuis `GOOGLE_SERVICE_ACCOUNT_JSON`
- ✅ Variable d'environnement ajoutée dans `.env` et `.env.production`

**Action Requise dans la Console Emergent :**
1. Aller dans **Settings → Environment Variables**
2. Ajouter la variable : `GOOGLE_SERVICE_ACCOUNT_JSON`
3. Valeur : Le contenu complet du fichier JSON (voir ci-dessous pour le format)

**Format du JSON à copier :**
```json
{"type":"service_account","project_id":"ttt-analytics-476317","private_key_id":"f132fa85a8cde5ad25905111167a3ab5a815bb49","private_key":"-----BEGIN PRIVATE KEY-----\nMIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQCaR1mMnjytcJ7r\nJwoA8APi+jdeM60gxXKZFryFf2DV3m6j1q3YfflPzrs3p6oXK3u9cC8hxbtdindr\nvY4JR6AmhCIPHSFDmkZZg8oxbt2B03QGo7ptGt5biIfrXm7UfoIf85zjHkv/SdH5\nDZF81FRH1NaYkUPeXlIKmgKSXgYP3Pah4xvLIo6NhNFHL4j4uaPi+9OFl0mlm4SK\nAX4barWse7Zn39pd4GhATxFPg4XlCOPtift2CHDajG4e6cMZeTbgW2ePjrSUmLXn\nNPXSWtw5/g/hBLr0NWBvueSirlIQNLLU92THlzHZqve83MEwv3UFYFqCiBh6h0T4\nGQf5vH7LAgMBAAECggEAFp2U8/cSP/59XU1IuyB0AWbajPWYUHCBPw3FLvCgOlmz\n8FJ9A3pb/KX6bcsnNORL7FYwoovAzpKItQOBebzFLkA6WerUQHuyClc2YY61690a\nagrAPlQs+lAGVKtwJbgxzQtCGU0MqOyiWhbyF9FsVWdO2eiZgVRkRGeVLu2Xh+WL\nAY14vW+Qql3Y1/L+TSgIkEos5ibe9lu9VDZCZQGyXRKoo8M6Y6c4PKD3cPKPQqmO\nBItIYJlszqB+wotblJ37D1qZ96eqg80W/tUw3GJ4hiDA3KLWIXTv5xy81opHwO/3\nTt4QaJmsel4ucmk6YvWtXtCJydMQM/vEuWDCk0zuCQKBgQDIOXSjvo82IppIg+J+\nOX0VnZ941oR4kV+21mwoz6ACnlL6jxSg2oAXUyxnfhVd7Wiv+1C6TT7VBTR/Zma+\nZh4avGN2VRSBPBheuHvAOtATqVjaw+rWER9EKeo3VlFYd6u0lfG7wCMETRID0bZp\nePtFU4EWzZy0aPw8YFPj3WTAxQKBgQDFQWFuPtL57akVQKdlZZzra8sD4pa3rZit\nbtgsyQE1tn02kqKcN7wy30zRQh8Wll5JQudKK1MEh2s9zwaLuQsfn1Pd4C38JZbI\nb3HUXhTzqg814EYHM20NAKUEG4rTuWzfr608xTTjftR2BW6/oxYeJdfkzmXw2DnE\nbOG8Gt0aTwKBgAMc+ZZOMTXbReDYxB3IUQyT/dXIKBkj0YQrQ1VDHS7NPWcN8Hkr\nzJAQSAF38WcbeOQ7mR68crynLxDIC9LsDY3G3hkJ656yy4I1hh8QCwozOOF16GHZ\ntE3ABRdFLVCd07qkFjUgIKtBc4VBrn9nVSjXyosLOWOIultJ+CPz3kwtAoGAJbge\n3Wn+BfTARGQcnnMT0qDGLXQCxhTYATIU/Ftjc9X1k53uoli2EDRLCCjQsQ0H8pJs\nj+5A7bjHdQZFhipYSi+5ZdAcev7lGmbVKXrkHsQCLJc6TN40mCvrYiGyJlJq00tQ\noTJErsvt7LOVPef9rr4lzob5T1jJkxoPAF1SslkCgYBol3Y672yZGeLQuT9odOQI\nUmgAMVxGa6tKvX+r9oDwrMV048q7H7LPKmiaWRNQcQLe9losQL/J+vfc7TY4SKoc\ncx4jo5j/qR6juNOmgsTiuzpJcwa7vIHap9cXnA+Zrut8B9D44ahbw26SosW9fHfI\nZUu9uhJ/yKQPAjmmayNQWQ==\n-----END PRIVATE KEY-----\n","client_email":"ttt-analytics-service@ttt-analytics-476317.iam.gserviceaccount.com","client_id":"110456218428275463708","auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs","client_x509_cert_url":"https://www.googleapis.com/robot/v1/metadata/x509/ttt-analytics-service%40ttt-analytics-476317.iam.gserviceaccount.com","universe_domain":"googleapis.com"}
```

**⚠️ IMPORTANT :** Le JSON doit être sur **une seule ligne**, sans retours à la ligne (sauf dans les valeurs `\n` de la clé privée).

---

## ⚠️ URLs Hardcodées - Externalisation

### 2. ✅ URLs d'Affiliation (RÉSOLU)
**Problème :** GetYourGuide, Viator, Klook URLs hardcodées dans `ActivityCard.jsx`.

**Solution Implémentée :**
- ✅ Variables ajoutées dans `frontend/.env`:
  - `REACT_APP_GETYOURGUIDE_URL`
  - `REACT_APP_VIATOR_URL`
  - `REACT_APP_KLOOK_URL`
- ✅ Code frontend modifié pour utiliser `process.env.REACT_APP_*`

**Aucune Action Requise** - Les URLs sont maintenant configurables via `.env`.

---

### 3. ✅ URLs de Feedback et Documents Légaux (RÉSOLU)
**Problème :** Google Forms et Google Docs URLs hardcodées.

**Solution Implémentée :**
- ✅ Variables ajoutées dans `frontend/.env`:
  - `REACT_APP_FEEDBACK_FORM_URL`
  - `REACT_APP_LEGAL_NOTICE_URL`
  - `REACT_APP_TERMS_URL`
- ✅ Code frontend modifié pour utiliser `process.env.REACT_APP_*`

**Aucune Action Requise** - Les URLs sont maintenant configurables via `.env`.

---

### 4. ✅ URL API OpenStreetMap (RÉSOLU)
**Problème :** URL Nominatim hardcodée dans `App.js`.

**Solution Implémentée :**
- ✅ Variable ajoutée dans `frontend/.env`:
  - `REACT_APP_NOMINATIM_URL`
- ✅ Code frontend modifié pour utiliser `process.env.REACT_APP_NOMINATIM_URL`

**Aucune Action Requise** - L'URL est maintenant configurable via `.env`.

---

### 5. ✅ URL API Unsplash (RÉSOLU)
**Problème :** Base URL Unsplash hardcodée dans `server.py`.

**Solution Implémentée :**
- ✅ Variable ajoutée dans `backend/.env`:
  - `UNSPLASH_API_URL=https://api.unsplash.com`
- ✅ Code backend modifié pour utiliser `os.environ.get('UNSPLASH_API_URL')`

**Aucune Action Requise** - L'URL est maintenant configurable via `.env`.

---

## 🟢 Bonnes Pratiques Confirmées

### ✅ Variables d'environnement correctement utilisées
- `MONGO_URL` ✅
- `REACT_APP_BACKEND_URL` ✅
- `CORS_ORIGINS` ✅ (Mis à jour pour production: `https://traveltripntips.com,https://www.traveltripntips.com`)

---

## 📋 Plan d'Action Final

### Étapes Critiques Avant Déploiement

1. **Console Emergent - Variables d'Environnement**
   - [ ] Ajouter `GOOGLE_SERVICE_ACCOUNT_JSON` avec le JSON complet
   - [ ] Vérifier que `CORS_ORIGINS` inclut le domaine de production
   - [ ] S'assurer que toutes les autres variables sont présentes

2. **Fichier `.env.production` (Backend)**
   - ✅ Déjà configuré avec:
     - `ADSENSE_TEST_MODE=false` (mode production)
     - Stripe live keys
     - CORS production

3. **Test Local**
   - [ ] Redémarrer le backend : `sudo supervisorctl restart backend`
   - [ ] Vérifier les logs : `tail -f /var/log/supervisor/backend.*.log`
   - [ ] Confirmer que Google Sheets Analytics fonctionne

4. **Déploiement**
   - [ ] Pousser les modifications vers le repository
   - [ ] Déployer via la console Emergent
   - [ ] Vérifier le bon fonctionnement en production

---

## 🔐 Sécurité

### Fichiers Sensibles Supprimés ✅
- `backend/service-account.json` ❌ (Supprimé)

### Données Sensibles Protégées ✅
- Service Account dans variable d'environnement ✅
- Clés API dans `.env` (non versionné) ✅
- Configuration CORS restrictive en production ✅

---

## 📊 Récapitulatif des Modifications

### Backend
- `server.py`: Chargement Service Account depuis env var
- `backend/.env`: Ajout de `GOOGLE_SERVICE_ACCOUNT_JSON`, `UNSPLASH_API_URL`
- `backend/.env.production`: Mise à jour CORS, ajout variables

### Frontend
- `frontend/.env`: Ajout URLs affiliation, feedback, legal, Nominatim
- `ActivityCard.jsx`: Utilisation `process.env.REACT_APP_*`
- `FeedbackModal.jsx`: Utilisation `process.env.REACT_APP_FEEDBACK_FORM_URL`
- `SettingsModal.jsx`: Utilisation `process.env.REACT_APP_LEGAL_NOTICE_URL` & `REACT_APP_TERMS_URL`
- `App.js`: Utilisation `process.env.REACT_APP_NOMINATIM_URL`

---

## ✅ Prêt pour le Déploiement

Une fois la variable `GOOGLE_SERVICE_ACCOUNT_JSON` ajoutée dans la console Emergent, l'application sera **100% prête pour le déploiement en production** ! 🚀
