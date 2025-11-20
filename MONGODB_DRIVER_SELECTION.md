# 🔌 SÉLECTION DU DRIVER MONGODB

## 📋 CE QU'IL FAUT CHOISIR

### Driver : **Python** 🐍
### Version : **3.12 or later** (ou la plus récente disponible)

---

## 🎯 POURQUOI CES VALEURS ?

Votre application TTT utilise :
- **Backend** : FastAPI (Python)
- **Driver MongoDB** : `pymongo` (driver Python officiel)
- **Version Python** : 3.x

---

## 📝 ÉTAPES DÉTAILLÉES

### 1. Sélectionnez le Driver

Dans le menu déroulant **"Driver"** :
- Cherchez : **Python**
- Cliquez sur : **Python**

### 2. Sélectionnez la Version

Dans le menu déroulant **"Version"** :
- Choisissez : **3.12 or later** (ou la dernière disponible)
- Si vous ne voyez pas 3.12, prenez la plus récente (3.11, 3.10, etc.)

### 3. Copiez la Connection String

Après avoir sélectionné Python et la version, vous verrez :

```
mongodb+srv://<db_username>:<db_password>@ttt.pyuhane.mongodb.net/?retryWrites=true&w=majority&appName=TTT
```

---

## ✅ CE QUE JE DOIS FAIRE AVEC

### Étape A : Remplacez les placeholders

**AVANT** :
```
mongodb+srv://<db_username>:<db_password>@ttt.pyuhane.mongodb.net/?retryWrites=true&w=majority&appName=TTT
```

**APRÈS** (exemple) :
```
mongodb+srv://ttt_admin:MonMotDePasse123@ttt.pyuhane.mongodb.net/?retryWrites=true&w=majority&appName=TTT
```

Remplacez :
- `<db_username>` → Le username que vous avez créé (ex: `ttt_admin`)
- `<db_password>` → Le mot de passe que vous avez créé

### Étape B : Donnez-moi l'URL complète

Une fois l'URL prête, **copiez-collez la moi ici** !

---

## 🔒 SÉCURITÉ

**Option 1** : Me donner l'URL complète
```
mongodb+srv://username:password@ttt.pyuhane.mongodb.net/?retryWrites=true&w=majority&appName=TTT
```

**Option 2** : Me donner séparément (plus sécurisé)
- **Username** : `ttt_admin`
- **Password** : `MonMotDePasse123`
- **Host** : `ttt.pyuhane.mongodb.net`

Et je construis l'URL pour vous !

---

## ⚠️ CARACTÈRES SPÉCIAUX DANS LE MOT DE PASSE

Si votre mot de passe contient des caractères spéciaux, il faut les encoder :

| Caractère | Encodé |
|-----------|--------|
| @ | %40 |
| : | %3A |
| / | %2F |
| ? | %3F |
| # | %23 |
| [ | %5B |
| ] | %5D |
| % | %25 |

**Exemple** :
- Mot de passe : `MyP@ss:123`
- Encodé : `MyP%40ss%3A123`

**Outil en ligne** : https://www.urlencoder.org/

---

## 📊 RÉSUMÉ VISUEL

```
┌─────────────────────────────────────┐
│  Select your driver                 │
│                                     │
│  Driver:    [Python ▼]             │  ← Sélectionnez Python
│  Version:   [3.12 or later ▼]      │  ← Sélectionnez 3.12+
│                                     │
│  Connection String:                 │
│  ┌───────────────────────────────┐ │
│  │ mongodb+srv://...             │ │  ← Copiez cette URL
│  └───────────────────────────────┘ │
│                                     │
│  [Copy]                             │  ← Cliquez sur Copy
└─────────────────────────────────────┘
```

---

## ✅ CHECKLIST FINALE

Avant de me donner l'URL, vérifiez :

- [ ] Driver sélectionné : **Python**
- [ ] Version sélectionnée : **3.12 or later** (ou plus récente)
- [ ] Connection String copiée
- [ ] `<db_username>` remplacé par votre username
- [ ] `<db_password>` remplacé par votre password
- [ ] Caractères spéciaux encodés si nécessaire
- [ ] URL complète testée (pas d'espace, commence par `mongodb+srv://`)

---

## 🎯 EXEMPLE COMPLET

**Scénario** :
- Username créé : `ttt_admin`
- Password créé : `SecurePass2024!`
- Cluster : `ttt.pyuhane.mongodb.net`

**URL finale** :
```
mongodb+srv://ttt_admin:SecurePass2024!@ttt.pyuhane.mongodb.net/?retryWrites=true&w=majority&appName=TTT
```

⚠️ Si le password a des caractères spéciaux :
```
mongodb+srv://ttt_admin:SecurePass2024%21@ttt.pyuhane.mongodb.net/?retryWrites=true&w=majority&appName=TTT
                                      ^^^ 
                                      ! devient %21
```

---

## 🚀 APRÈS AVOIR L'URL

Je vais :
1. ✅ Tester la connexion à MongoDB
2. ✅ Créer la base de données `traveltripntips`
3. ✅ Créer les collections nécessaires
4. ✅ Importer les 214 articles
5. ✅ Vérifier que tout fonctionne
6. ✅ Mettre à jour votre application pour pointer vers cette base

**Temps estimé** : 5-10 minutes ⏱️

---

**Êtes-vous prêt ? Donnez-moi l'URL complète ou les infos séparées !** 🎯
