# 📊 Template Google Sheets : TTT_Analytics_Data
## Structure complète des onglets et formules Dashboard

---

## 📋 STRUCTURE DES 5 ONGLETS

### 1️⃣ SESSION_EVENTS

**Colonnes** (A → K) :

| A | B | C | D | E | F | G | H | I | J | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Timestamp | User_ID | Session_ID | Session_Start | Session_End | Session_Duration_s | Nb_Recherches | Filtres_Utilises | Mode_Compte | Langue | Pays |

**Format des cellules** :
- A (Timestamp) : Format date/heure automatique
- D, E (Session_Start, Session_End) : Format date/heure
- F (Session_Duration_s) : Nombre entier
- G (Nb_Recherches) : Nombre entier
- H (Filtres_Utilises) : Texte
- I (Mode_Compte) : Texte ("Gratuit" | "Premium")
- J (Langue) : Texte ("fr" | "en" | "es" | "de")
- K (Pays) : Texte (ISO 3166-1 alpha-2)

**Validation des données** :
- Colonne I : Liste déroulante = "Gratuit", "Premium"
- Colonne J : Liste déroulante = "fr", "en", "es", "de"

---

### 2️⃣ ENGAGEMENT_EVENTS

**Colonnes** (A → I) :

| A | B | C | D | E | F | G | H | I |
|---|---|---|---|---|---|---|---|---|
| Timestamp | User_ID | Session_ID | Nb_Recherches | Type_Filtre | Nb_Clics_Activite | Nb_Favoris | Nb_Partages | Feedback_Poste |

**Format des cellules** :
- A : Date/heure
- D, F, G, H : Nombre entier
- E (Type_Filtre) : Texte ("Simple" | "Premium")
- I (Feedback_Poste) : Booléen (TRUE/FALSE)

**Validation** :
- Colonne E : Liste = "Simple", "Premium"
- Colonne I : Case à cocher (checkbox)

---

### 3️⃣ MONETISATION_EVENTS

**Colonnes** (A → I) :

| A | B | C | D | E | F | G | H | I |
|---|---|---|---|---|---|---|---|---|
| Timestamp | User_ID | Session_ID | TTT_Utilises | TTT_Achetes | Revenus_EUR | Type_Achat | Source_Paiement | Transaction_ID |

**Format des cellules** :
- A : Date/heure
- D, E : Nombre entier
- F (Revenus_EUR) : Devise € (format : 2,99 €)
- G (Type_Achat) : Texte ("TTT" | "Premium" | vide)
- H (Source_Paiement) : Texte ("Stripe" | "AdMob" | "Autre" | vide)
- I : Texte

**Validation** :
- Colonne G : Liste = "TTT", "Premium", "(vide)"
- Colonne H : Liste = "Stripe", "AdMob", "Autre", "(vide)"

**Formule conditionnelle (couleur ligne)** :
- Si F > 0 → Fond vert clair (achat effectué)
- Si D > 0 et F = 0 → Fond orange clair (consommation TTT)

---

### 4️⃣ FIDELISATION_EVENTS

**Colonnes** (A → H) :

| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| Timestamp | User_ID | Date_Premiere_Connexion | Date_Derniere_Connexion | Nb_Sessions | Est_Actif_J7 | Est_Actif_J30 | Desinstalle |

**Format des cellules** :
- A, C, D : Date/heure
- E : Nombre entier
- F, G, H : Booléen (TRUE/FALSE)

**Validation** :
- Colonnes F, G, H : Case à cocher

**Formules automatiques** :
- Colonne F (Est_Actif_J7) :  
  `=IF(D2="", FALSE, (TODAY()-D2)<=7)`
  
- Colonne G (Est_Actif_J30) :  
  `=IF(D2="", FALSE, (TODAY()-D2)<=30)`

---

### 5️⃣ EXPERIENCE_SATISFACTION_EVENTS

**Colonnes** (A → G) :

| A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|
| Timestamp | User_ID | Session_ID | Type_Feedback | Note_1_5 | Temps_Avant_Premier_Feedback_min | Message_Feedback |

**Format des cellules** :
- A : Date/heure
- D (Type_Feedback) : Texte ("Bug" | "Idée" | "Amélioration" | "Autre")
- E (Note_1_5) : Nombre entier (1-5)
- F : Nombre entier (minutes)
- G : Texte (max 500 caractères)

**Validation** :
- Colonne D : Liste = "Bug", "Idée", "Amélioration", "Autre"
- Colonne E : Nombre entre 1 et 5

**Icônes conditionnelles** :
- E = 5 → ⭐⭐⭐⭐⭐
- E = 4 → ⭐⭐⭐⭐
- E = 3 → ⭐⭐⭐
- E = 2 → ⭐⭐
- E = 1 → ⭐

---

## 📊 ONGLET DASHBOARD

### Layout recommandé

```
┌─────────────────────────────────────────────────────┐
│  📊 TTT ANALYTICS DASHBOARD                         │
│  Dernière mise à jour : [formule NOW()]             │
├─────────────────────────────────────────────────────┤
│                                                       │
│  📈 ACQUISITION & ENGAGEMENT                         │
│  ┌───────────┬───────────┬───────────────┐          │
│  │ DAU       │ MAU       │ DAU/MAU Ratio │          │
│  │ [formule] │ [formule] │ [formule]     │          │
│  └───────────┴───────────┴───────────────┘          │
│                                                       │
│  💰 MONÉTISATION                                     │
│  ┌─────────────┬──────────────┬────────────┐        │
│  │ Revenus Tot │ ARPU         │ Conv Premium│        │
│  │ [formule]   │ [formule]    │ [formule]   │        │
│  └─────────────┴──────────────┴────────────┘        │
│                                                       │
│  🔁 RÉTENTION                                        │
│  ┌────────────┬────────────┬──────────────┐         │
│  │ Rétent. J7 │ Rétent. J30│ Churn Rate   │         │
│  │ [formule]  │ [formule]  │ [formule]    │         │
│  └────────────┴────────────┴──────────────┘         │
│                                                       │
│  😊 SATISFACTION                                     │
│  ┌──────────────┬─────────────────────────┐         │
│  │ Note Moyenne │ Distribution Feedbacks  │         │
│  │ [formule]    │ [graphique]             │         │
│  └──────────────┴─────────────────────────┘         │
│                                                       │
│  📋 DÉTAILS PAR LANGUE                               │
│  [Tableau croisé dynamique]                          │
│                                                       │
└─────────────────────────────────────────────────────┘
```

---

### 📈 SECTION 1 : ACQUISITION & ENGAGEMENT

**Cellule B2 - Titre** : `📈 ACQUISITION & ENGAGEMENT`

**Cellule A4 - DAU (Daily Active Users)** :
```
=QUERY(SESSION_EVENTS!A:B, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY(),"YYYY-MM-DD")&"' LABEL COUNT(DISTINCT B) 'DAU'")
```

**Cellule C4 - MAU (Monthly Active Users)** :
```
=QUERY(SESSION_EVENTS!A:B, "SELECT COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY()-30,"YYYY-MM-DD")&"' LABEL COUNT(DISTINCT B) 'MAU'")
```

**Cellule E4 - DAU/MAU Ratio** :
```
=IF(C4=0, 0, ROUND(A4/C4*100, 2))&"%"
```

**Cellule A6 - Total Sessions Aujourd'hui** :
```
=COUNTIF(SESSION_EVENTS!A:A, TODAY())
```

**Cellule A8 - Durée Moyenne Session (minutes)** :
```
=ROUND(AVERAGE(SESSION_EVENTS!F:F)/60, 1)
```

**Cellule A10 - Nb Recherches Total** :
```
=SUM(SESSION_EVENTS!G:G)
```

**Cellule A12 - Répartition Filtres** :
```
=QUERY(SESSION_EVENTS!H:H, "SELECT H, COUNT(H) WHERE H<>'' GROUP BY H LABEL H 'Type Filtre', COUNT(H) 'Utilisations'")
```

---

### 💰 SECTION 2 : MONÉTISATION

**Cellule B14 - Titre** : `💰 MONÉTISATION`

**Cellule A16 - Revenus Total (€)** :
```
=TEXT(SUM(MONETISATION_EVENTS!F:F), "0.00 €")
```

**Cellule C16 - Revenus Aujourd'hui (€)** :
```
=TEXT(SUMIF(MONETISATION_EVENTS!A:A, TODAY(), MONETISATION_EVENTS!F:F), "0.00 €")
```

**Cellule E16 - Revenus Mois en Cours (€)** :
```
=TEXT(SUMIFS(MONETISATION_EVENTS!F:F, MONETISATION_EVENTS!A:A, ">="&DATE(YEAR(TODAY()), MONTH(TODAY()), 1)), "0.00 €")
```

**Cellule A18 - ARPU (Average Revenue Per User)** :
```
=TEXT(SUM(MONETISATION_EVENTS!F:F) / COUNTA(UNIQUE(SESSION_EVENTS!B:B)), "0.00 €")
```

**Cellule C18 - Taux Conversion Premium (%)** :
```
=IF(COUNTA(SESSION_EVENTS!B:B)=0, 0, ROUND(COUNTIF(MONETISATION_EVENTS!G:G, "Premium") / COUNTA(UNIQUE(SESSION_EVENTS!B:B)) * 100, 2))&"%"
```

**Cellule A20 - TTT Consommés Aujourd'hui** :
```
=SUMIF(MONETISATION_EVENTS!A:A, TODAY(), MONETISATION_EVENTS!D:D)
```

**Cellule C20 - TTT Achetés Aujourd'hui** :
```
=SUMIF(MONETISATION_EVENTS!A:A, TODAY(), MONETISATION_EVENTS!E:E)
```

**Cellule A22 - Répartition Achats** :
```
=QUERY(MONETISATION_EVENTS!G:G, "SELECT G, COUNT(G), SUM(F) WHERE G<>'' GROUP BY G LABEL G 'Type Achat', COUNT(G) 'Nb', SUM(F) 'Revenus (€)'")
```

**Cellule A26 - Top Transactions (Top 10)** :
```
=QUERY(MONETISATION_EVENTS!A:I, "SELECT A, B, E, F, G WHERE F>0 ORDER BY F DESC LIMIT 10 LABEL A 'Date', B 'User', E 'TTT', F 'Montant (€)', G 'Type'")
```

---

### 🔁 SECTION 3 : RÉTENTION

**Cellule B30 - Titre** : `🔁 RÉTENTION`

**Cellule A32 - Taux Rétention J7 (%)** :
```
=IF(COUNTA(FIDELISATION_EVENTS!B:B)=0, 0, ROUND(COUNTIF(FIDELISATION_EVENTS!F:F, TRUE) / COUNTA(FIDELISATION_EVENTS!B:B) * 100, 2))&"%"
```

**Cellule C32 - Taux Rétention J30 (%)** :
```
=IF(COUNTA(FIDELISATION_EVENTS!B:B)=0, 0, ROUND(COUNTIF(FIDELISATION_EVENTS!G:G, TRUE) / COUNTA(FIDELISATION_EVENTS!B:B) * 100, 2))&"%"
```

**Cellule E32 - Churn Rate (%)** :
```
=IF(COUNTA(FIDELISATION_EVENTS!B:B)=0, 0, ROUND(COUNTIF(FIDELISATION_EVENTS!H:H, TRUE) / COUNTA(FIDELISATION_EVENTS!B:B) * 100, 2))&"%"
```

**Cellule A34 - Nb Sessions Moyenne par User** :
```
=ROUND(AVERAGE(FIDELISATION_EVENTS!E:E), 1)
```

**Cellule C34 - Nb Users Actifs J7** :
```
=COUNTIF(FIDELISATION_EVENTS!F:F, TRUE)
```

**Cellule E34 - Nb Users Actifs J30** :
```
=COUNTIF(FIDELISATION_EVENTS!G:G, TRUE)
```

**Cellule A36 - Cohorte Nouveaux Users (7 derniers jours)** :
```
=QUERY(FIDELISATION_EVENTS!C:C, "SELECT COUNT(C) WHERE C >= DATE '"&TEXT(TODAY()-7,"YYYY-MM-DD")&"' LABEL COUNT(C) 'Nouveaux Users J7'")
```

**Cellule C36 - Cohorte Nouveaux Users (30 derniers jours)** :
```
=QUERY(FIDELISATION_EVENTS!C:C, "SELECT COUNT(C) WHERE C >= DATE '"&TEXT(TODAY()-30,"YYYY-MM-DD")&"' LABEL COUNT(C) 'Nouveaux Users J30'")
```

---

### 😊 SECTION 4 : SATISFACTION

**Cellule B40 - Titre** : `😊 SATISFACTION`

**Cellule A42 - Note Moyenne (1-5)** :
```
=ROUND(AVERAGE(EXPERIENCE_SATISFACTION_EVENTS!E:E), 2)
```

**Cellule C42 - Nb Feedbacks Total** :
```
=COUNTA(EXPERIENCE_SATISFACTION_EVENTS!B:B)
```

**Cellule E42 - Nb Feedbacks Aujourd'hui** :
```
=COUNTIF(EXPERIENCE_SATISFACTION_EVENTS!A:A, TODAY())
```

**Cellule A44 - Distribution Notes (1-5)** :
```
=QUERY(EXPERIENCE_SATISFACTION_EVENTS!E:E, "SELECT E, COUNT(E) WHERE E IS NOT NULL GROUP BY E ORDER BY E LABEL E 'Note', COUNT(E) 'Nb'")
```

**Cellule A48 - Distribution Feedbacks par Type** :
```
=QUERY(EXPERIENCE_SATISFACTION_EVENTS!D:D, "SELECT D, COUNT(D) WHERE D<>'' GROUP BY D ORDER BY COUNT(D) DESC LABEL D 'Type Feedback', COUNT(D) 'Nombre'")
```

**Cellule A52 - Temps Moyen Avant Premier Feedback (min)** :
```
=ROUND(AVERAGE(EXPERIENCE_SATISFACTION_EVENTS!F:F), 0)
```

**Cellule A54 - Derniers Feedbacks (Top 10)** :
```
=QUERY(EXPERIENCE_SATISFACTION_EVENTS!A:G, "SELECT A, B, D, E, G WHERE G<>'' ORDER BY A DESC LIMIT 10 LABEL A 'Date', B 'User', D 'Type', E 'Note', G 'Message'")
```

---

### 📋 SECTION 5 : DÉTAILS PAR LANGUE

**Cellule B60 - Titre** : `📋 RÉPARTITION PAR LANGUE`

**Cellule A62 - Users par Langue** :
```
=QUERY(SESSION_EVENTS!J:J, "SELECT J, COUNT(J) WHERE J<>'' GROUP BY J ORDER BY COUNT(J) DESC LABEL J 'Langue', COUNT(J) 'Nb Users'")
```

**Cellule D62 - Recherches par Langue** :
```
=QUERY(SESSION_EVENTS!G:J, "SELECT J, SUM(G) WHERE J<>'' GROUP BY J ORDER BY SUM(G) DESC LABEL J 'Langue', SUM(G) 'Nb Recherches'")
```

**Cellule G62 - Revenus par Langue** :
```
=QUERY({SESSION_EVENTS!B:B&SESSION_EVENTS!J:J, SESSION_EVENTS!J:J; MONETISATION_EVENTS!B:B&MONETISATION_EVENTS!F:F, MONETISATION_EVENTS!F:F}, "SELECT Col2, SUM(Col3) WHERE Col2<>'' GROUP BY Col2 ORDER BY SUM(Col3) DESC LABEL Col2 'Langue', SUM(Col3) 'Revenus (€)'")
```

---

### 📋 SECTION 6 : DÉTAILS PAR PAYS

**Cellule B70 - Titre** : `🌍 RÉPARTITION PAR PAYS`

**Cellule A72 - Top 10 Pays** :
```
=QUERY(SESSION_EVENTS!K:K, "SELECT K, COUNT(K) WHERE K<>'' GROUP BY K ORDER BY COUNT(K) DESC LIMIT 10 LABEL K 'Pays', COUNT(K) 'Nb Users'")
```

---

### 📈 GRAPHIQUES RECOMMANDÉS

**Graphique 1 - Évolution DAU/MAU (7 derniers jours)** :
- Type : Graphique en ligne
- Données :
  ```
  =QUERY(SESSION_EVENTS!A:B, "SELECT TODATE(A), COUNT(DISTINCT B) WHERE A >= DATE '"&TEXT(TODAY()-7,"YYYY-MM-DD")&"' GROUP BY TODATE(A) ORDER BY TODATE(A) LABEL TODATE(A) 'Date', COUNT(DISTINCT B) 'Users Actifs'")
  ```

**Graphique 2 - Répartition Filtres (Pie Chart)** :
- Type : Camembert
- Données : Cellule A12 (Répartition Filtres)

**Graphique 3 - Revenus par Type d'Achat (Bar Chart)** :
- Type : Histogramme empilé
- Données : Cellule A22 (Répartition Achats)

**Graphique 4 - Distribution Notes Satisfaction (Bar Chart)** :
- Type : Histogramme
- Données : Cellule A44 (Distribution Notes)

**Graphique 5 - Rétention J7 vs J30 (Gauge)** :
- Type : Jauge
- Données : Cellules A32 et C32

---

## 🎨 MISE EN FORME RECOMMANDÉE

### Couleurs par Section

- **📈 Acquisition** : Bleu (#4285F4)
- **💰 Monétisation** : Vert (#34A853)
- **🔁 Rétention** : Orange (#FBBC04)
- **😊 Satisfaction** : Violet (#9C27B0)
- **📋 Détails** : Gris (#5F6368)

### Styles Cellules

**Titres de Section** :
- Police : Arial Black, 14pt
- Couleur : Blanc
- Fond : Couleur de la section
- Alignement : Centré
- Bordures : Épaisses

**KPIs Principaux** :
- Police : Arial, 24pt, Gras
- Couleur : Couleur de la section
- Fond : Blanc
- Bordures : Fines

**Labels** :
- Police : Arial, 10pt
- Couleur : Gris foncé (#5F6368)

**Tableaux** :
- Ligne d'en-tête : Fond gris clair, texte gras
- Lignes alternées : Fond blanc / gris très clair
- Bordures : Fines

---

## 🔄 MISE À JOUR AUTOMATIQUE

### Formules Temps Réel

**Cellule A1 (Dernière mise à jour)** :
```
="📊 TTT ANALYTICS DASHBOARD - Dernière mise à jour : "&TEXT(NOW(), "DD/MM/YYYY HH:MM:SS")
```

### Refresh Automatique

**Script Google Apps Script** (optionnel) :
```javascript
function autoRefreshDashboard() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('DASHBOARD');
  var cell = sheet.getRange('A1');
  cell.setValue('📊 TTT ANALYTICS DASHBOARD - Dernière mise à jour : ' + new Date().toLocaleString('fr-FR'));
  
  // Force recalcul des formules
  SpreadsheetApp.flush();
}

// Trigger : Toutes les heures
```

**Installation Trigger** :
1. Extensions → Apps Script
2. Coller le code ci-dessus
3. Déclencheurs → Ajouter un déclencheur
4. Fonction : `autoRefreshDashboard`
5. Événement : Déclencheur temporel → Toutes les heures

---

## 📥 EXPORT & PARTAGE

### Partage Recommandé

**Accès Lecture Seule** :
- Marketing, Product : Accès "Lecteur" sur onglet DASHBOARD uniquement
- Finance : Accès "Lecteur" sur DASHBOARD + MONETISATION_EVENTS

**Accès Éditeur** :
- Service Account Google (backend) : Accès "Éditeur" sur tous les onglets
- Dev Team : Accès "Éditeur" sur tous les onglets

### Export Automatique (Email quotidien)

**Script Google Apps Script** :
```javascript
function sendDailyReport() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet();
  var dashboard = sheet.getSheetByName('DASHBOARD');
  
  var emailBody = `
📊 TTT Analytics - Rapport Quotidien
Date : ${new Date().toLocaleDateString('fr-FR')}

📈 ACQUISITION
- DAU : ${dashboard.getRange('A4').getValue()}
- MAU : ${dashboard.getRange('C4').getValue()}
- DAU/MAU : ${dashboard.getRange('E4').getValue()}

💰 MONÉTISATION
- Revenus Aujourd'hui : ${dashboard.getRange('C16').getValue()}
- Revenus Total : ${dashboard.getRange('A16').getValue()}

🔁 RÉTENTION
- Rétention J7 : ${dashboard.getRange('A32').getValue()}
- Rétention J30 : ${dashboard.getRange('C32').getValue()}

😊 SATISFACTION
- Note Moyenne : ${dashboard.getRange('A42').getValue()} / 5
- Feedbacks Aujourd'hui : ${dashboard.getRange('E42').getValue()}

---
Voir dashboard complet : ${sheet.getUrl()}
  `;
  
  MailApp.sendEmail({
    to: 'team@ttt-app.com',
    subject: '📊 TTT Analytics - Rapport Quotidien',
    body: emailBody
  });
}

// Trigger : Tous les jours à 9h00
```

---

## ✅ CHECKLIST DE VALIDATION

Avant de considérer le template complet :

- [ ] 5 onglets créés avec colonnes correctes
- [ ] Validation des données configurée (listes, checkboxes)
- [ ] Formats de cellules corrects (date, devise, booléen)
- [ ] Formules DASHBOARD testées avec données de test
- [ ] Graphiques créés et liés aux bonnes plages
- [ ] Styles et couleurs appliqués
- [ ] Service Account partagé avec accès "Éditeur"
- [ ] Test envoi manuel d'event via API (1 ligne ajoutée)
- [ ] Script auto-refresh configuré (optionnel)
- [ ] Script email quotidien configuré (optionnel)

---

**Version** : 1.0  
**Date** : 20 Janvier 2025  
**Créé par** : Équipe TTT Dev
