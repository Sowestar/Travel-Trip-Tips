# 📝 Instructions pour Ajouter GOOGLE_SERVICE_ACCOUNT_JSON dans Emergent

## 🎯 Objectif
Ajouter le contenu du fichier Service Account Google Sheets comme variable d'environnement sécurisée dans la console Emergent.

---

## 📋 Étape 1 : Copier le JSON du Service Account

Copiez **EXACTEMENT** le JSON ci-dessous (TOUT doit être sur UNE SEULE LIGNE) :

```
{"type":"service_account","project_id":"ttt-analytics-476317","private_key_id":"f132fa85a8cde5ad25905111167a3ab5a815bb49","private_key":"-----BEGIN PRIVATE KEY-----\nMIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQCaR1mMnjytcJ7r\nJwoA8APi+jdeM60gxXKZFryFf2DV3m6j1q3YfflPzrs3p6oXK3u9cC8hxbtdindr\nvY4JR6AmhCIPHSFDmkZZg8oxbt2B03QGo7ptGt5biIfrXm7UfoIf85zjHkv/SdH5\nDZF81FRH1NaYkUPeXlIKmgKSXgYP3Pah4xvLIo6NhNFHL4j4uaPi+9OFl0mlm4SK\nAX4barWse7Zn39pd4GhATxFPg4XlCOPtift2CHDajG4e6cMZeTbgW2ePjrSUmLXn\nNPXSWtw5/g/hBLr0NWBvueSirlIQNLLU92THlzHZqve83MEwv3UFYFqCiBh6h0T4\nGQf5vH7LAgMBAAECggEAFp2U8/cSP/59XU1IuyB0AWbajPWYUHCBPw3FLvCgOlmz\n8FJ9A3pb/KX6bcsnNORL7FYwoovAzpKItQOBebzFLkA6WerUQHuyClc2YY61690a\nagrAPlQs+lAGVKtwJbgxzQtCGU0MqOyiWhbyF9FsVWdO2eiZgVRkRGeVLu2Xh+WL\nAY14vW+Qql3Y1/L+TSgIkEos5ibe9lu9VDZCZQGyXRKoo8M6Y6c4PKD3cPKPQqmO\nBItIYJlszqB+wotblJ37D1qZ96eqg80W/tUw3GJ4hiDA3KLWIXTv5xy81opHwO/3\nTt4QaJmsel4ucmk6YvWtXtCJydMQM/vEuWDCk0zuCQKBgQDIOXSjvo82IppIg+J+\nOX0VnZ941oR4kV+21mwoz6ACnlL6jxSg2oAXUyxnfhVd7Wiv+1C6TT7VBTR/Zma+\nZh4avGN2VRSBPBheuHvAOtATqVjaw+rWER9EKeo3VlFYd6u0lfG7wCMETRID0bZp\nePtFU4EWzZy0aPw8YFPj3WTAxQKBgQDFQWFuPtL57akVQKdlZZzra8sD4pa3rZit\nbtgsyQE1tn02kqKcN7wy30zRQh8Wll5JQudKK1MEh2s9zwaLuQsfn1Pd4C38JZbI\nb3HUXhTzqg814EYHM20NAKUEG4rTuWzfr608xTTjftR2BW6/oxYeJdfkzmXw2DnE\nbOG8Gt0aTwKBgAMc+ZZOMTXbReDYxB3IUQyT/dXIKBkj0YQrQ1VDHS7NPWcN8Hkr\nzJAQSAF38WcbeOQ7mR68crynLxDIC9LsDY3G3hkJ656yy4I1hh8QCwozOOF16GHZ\ntE3ABRdFLVCd07qkFjUgIKtBc4VBrn9nVSjXyosLOWOIultJ+CPz3kwtAoGAJbge\n3Wn+BfTARGQcnnMT0qDGLXQCxhTYATIU/Ftjc9X1k53uoli2EDRLCCjQsQ0H8pJs\nj+5A7bjHdQZFhipYSi+5ZdAcev7lGmbVKXrkHsQCLJc6TN40mCvrYiGyJlJq00tQ\noTJErsvt7LOVPef9rr4lzob5T1jJkxoPAF1SslkCgYBol3Y672yZGeLQuT9odOQI\nUmgAMVxGa6tKvX+r9oDwrMV048q7H7LPKmiaWRNQcQLe9losQL/J+vfc7TY4SKoc\ncx4jo5j/qR6juNOmgsTiuzpJcwa7vIHap9cXnA+Zrut8B9D44ahbw26SosW9fHfI\nZUu9uhJ/yKQPAjmmayNQWQ==\n-----END PRIVATE KEY-----\n","client_email":"ttt-analytics-service@ttt-analytics-476317.iam.gserviceaccount.com","client_id":"110456218428275463708","auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs","client_x509_cert_url":"https://www.googleapis.com/robot/v1/metadata/x509/ttt-analytics-service%40ttt-analytics-476317.iam.gserviceaccount.com","universe_domain":"googleapis.com"}
```

---

## 📋 Étape 2 : Ajouter la Variable dans la Console Emergent

1. **Accéder aux Variables d'Environnement**
   - Ouvrir la console Emergent
   - Aller dans **Settings** → **Environment Variables**

2. **Créer la Nouvelle Variable**
   - Cliquer sur "Add New Variable" ou "+"
   - **Nom de la variable :** `GOOGLE_SERVICE_ACCOUNT_JSON`
   - **Valeur :** Coller le JSON complet copié à l'étape 1

3. **Sauvegarder**
   - Cliquer sur "Save" ou "Apply"
   - La variable sera automatiquement appliquée au prochain déploiement

---

## 📋 Étape 3 : Vérification Après Déploiement

Après le déploiement, vérifier les logs du backend :

```bash
# Dans le terminal Emergent
tail -f /var/log/supervisor/backend.*.log | grep "Google Sheets"
```

**Résultat attendu :**
```
✅ Google Sheets Analytics initialized for environment: production
```

**Si vous voyez un warning :**
```
WARNING: GOOGLE_SERVICE_ACCOUNT_JSON not set, analytics disabled
```
→ Retourner à l'étape 2 et vérifier que la variable est correctement ajoutée.

---

## ⚠️ Points Importants

1. **Format du JSON :**
   - Le JSON DOIT être sur **UNE SEULE LIGNE**
   - Ne PAS ajouter de retours à la ligne (sauf les `\n` dans la clé privée qui font partie du JSON)
   - Ne PAS modifier le JSON

2. **Sécurité :**
   - Cette variable contient une clé privée sensible
   - Elle ne sera JAMAIS affichée dans les logs
   - Elle est stockée de manière sécurisée dans Emergent

3. **Utilisation :**
   - Cette variable est utilisée uniquement pour Google Sheets Analytics
   - Elle permet de tracker les événements de l'application (recherches, paiements, etc.)
   - Sans cette variable, l'analytics sera simplement désactivé (l'app fonctionnera normalement)

---

## 🔄 Alternative : Mode Local/Développement

Pour le développement local, vous pouvez également ajouter cette variable dans `/app/backend/.env` :

```bash
GOOGLE_SERVICE_ACCOUNT_JSON='{"type":"service_account",...}'
```

---

## ✅ Checklist Finale

- [ ] JSON copié correctement (une seule ligne)
- [ ] Variable `GOOGLE_SERVICE_ACCOUNT_JSON` ajoutée dans Emergent
- [ ] Application redéployée
- [ ] Logs vérifiés : `✅ Google Sheets Analytics initialized`
- [ ] Test d'une recherche pour vérifier l'analytics

---

## 🆘 En Cas de Problème

Si l'analytics ne fonctionne pas après l'ajout de la variable :

1. **Vérifier le format du JSON**
   - S'assurer qu'il n'y a pas de caractères invisibles ou d'espaces en trop
   - Vérifier que le JSON est sur une seule ligne

2. **Vérifier les logs détaillés**
   ```bash
   tail -100 /var/log/supervisor/backend.err.log
   ```

3. **Redémarrer le backend manuellement**
   ```bash
   sudo supervisorctl restart backend
   ```

---

## 📊 Résultat Attendu

Une fois configuré, chaque action utilisateur (recherche, paiement, etc.) sera enregistrée dans Google Sheets pour analyse :

- **Timestamp** : Date et heure de l'événement
- **Environment** : production ou development
- **Event Type** : search, payment, etc.
- **User Session** : ID de session utilisateur
- **Destination** : Ville recherchée
- **Data** : Détails additionnels (JSON)
- **Revenue** : Montant (pour les paiements)

🎉 **C'est tout ! L'application est maintenant prête pour le déploiement sécurisé en production !**
