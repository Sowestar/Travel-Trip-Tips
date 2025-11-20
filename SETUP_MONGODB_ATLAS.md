# 🔧 CONFIGURATION MONGODB ATLAS - GUIDE PAS À PAS

## 📍 SITUATION ACTUELLE

Vous êtes sur l'écran "Connect to TTT" mais vous ne pouvez pas encore vous connecter car :
❌ **"You can't connect yet. Set up your user security permission in the first step."**

---

## ✅ ÉTAPE 1 : CONFIGURER LA SÉCURITÉ (Database Access)

### 1.1 Cliquez sur "Set up connection security" (bouton avec ✅ vert)

OU allez dans le menu gauche :
- **Database Access** (Accès à la base de données)

### 1.2 Créer un utilisateur de base de données

1. Cliquez sur **"+ ADD NEW DATABASE USER"**

2. Remplissez :
   - **Username** : `ttt_admin` (ou votre choix)
   - **Password** : Choisissez un mot de passe fort
     - Option 1 : **Autogenerate Secure Password** (recommandé)
     - Option 2 : Créez votre propre mot de passe
   
   ⚠️ **IMPORTANT** : **COPIEZ ET SAUVEGARDEZ** ce mot de passe ! Vous en aurez besoin.

3. **Database User Privileges** :
   - Sélectionnez : **"Read and write to any database"**
   - (Ou "Atlas admin" si vous voulez les pleins pouvoirs)

4. Cliquez sur **"Add User"**

✅ Vous devriez voir votre utilisateur dans la liste avec un statut "Ready"

---

## ✅ ÉTAPE 2 : CONFIGURER L'ACCÈS RÉSEAU (Network Access)

### 2.1 Aller dans "Network Access"

Menu gauche → **Network Access**

### 2.2 Autoriser l'accès depuis n'importe où (pour simplifier)

1. Cliquez sur **"+ ADD IP ADDRESS"**

2. Choisissez :
   - **ALLOW ACCESS FROM ANYWHERE** (recommandé pour débuter)
   - Cela ajoute `0.0.0.0/0` (tous les IPs)

3. Cliquez sur **"Confirm"**

⚠️ **Note** : Pour plus de sécurité plus tard, vous pourrez restreindre aux IPs spécifiques de votre serveur.

✅ Vous devriez voir `0.0.0.0/0` dans la liste avec un statut "Active"

---

## ✅ ÉTAPE 3 : OBTENIR L'URL DE CONNEXION

### 3.1 Retourner à l'écran de connexion

1. Menu gauche → **Database** (ou **Clusters**)
2. Cliquez sur **"Connect"** sur votre cluster (bouton vert)
3. Choisissez **"Connect your application"** (ou "Drivers")

### 3.2 Copier la Connection String

Vous verrez quelque chose comme :
```
mongodb+srv://<db_username>:<db_password>@ttt.pyuhane.mongodb.net/?appName=TTT
```

### 3.3 Remplacer les valeurs

**AVANT** :
```
mongodb+srv://<db_username>:<db_password>@ttt.pyuhane.mongodb.net/?appName=TTT
```

**APRÈS** (exemple) :
```
mongodb+srv://ttt_admin:VotreMotDePasse123@ttt.pyuhane.mongodb.net/?appName=TTT
```

Remplacez :
- `<db_username>` → Votre username (ex: `ttt_admin`)
- `<db_password>` → Votre mot de passe

⚠️ **IMPORTANT** : Si votre mot de passe contient des caractères spéciaux (@, :, /, etc.), il faut les encoder :
- Utilisez cet outil : https://www.urlencoder.org/
- Ou remplacez manuellement :
  - `@` → `%40`
  - `:` → `%3A`
  - `/` → `%2F`

---

## 📝 RÉCAPITULATIF : CE QU'IL ME FAUT

Une fois les 3 étapes complétées, donnez-moi **l'URL complète** :

```
mongodb+srv://[username]:[password]@ttt.pyuhane.mongodb.net/?appName=TTT
```

**OU** donnez-moi séparément :
- **Username** : _______
- **Password** : _______
- **Cluster URL** : `ttt.pyuhane.mongodb.net`

Et je construirai l'URL pour vous ! 🔧

---

## ✅ CHECKLIST

Avant de me donner l'URL, vérifiez :

- [ ] ✅ **Étape 1** : Utilisateur créé dans "Database Access"
- [ ] ✅ **Étape 2** : `0.0.0.0/0` ajouté dans "Network Access"
- [ ] ✅ **Étape 3** : URL copiée avec username et password remplacés
- [ ] ✅ Mot de passe sauvegardé dans un endroit sûr
- [ ] ✅ Caractères spéciaux du mot de passe encodés si nécessaire

---

## 🆘 EN CAS DE PROBLÈME

### "Je ne trouve pas où créer un utilisateur"

1. Menu gauche → **Database Access**
2. Bouton **"+ ADD NEW DATABASE USER"**

### "Je ne vois pas Network Access"

1. Menu gauche, section **SECURITY**
2. Cliquez sur **Network Access**

### "L'URL ne fonctionne pas"

Vérifiez :
- ✅ Username et password bien remplacés
- ✅ Pas d'espaces dans l'URL
- ✅ Caractères spéciaux encodés
- ✅ Network Access configuré (`0.0.0.0/0`)
- ✅ Utilisateur a les bonnes permissions (Read and Write)

### "Je veux changer le mot de passe"

1. Database Access
2. Cliquez sur **EDIT** sur votre utilisateur
3. **Edit Password** → Nouveau mot de passe
4. **Update User**

---

## 📸 CAPTURES D'ÉCRAN UTILES

Si vous êtes bloqué, vous pouvez me partager des captures d'écran de :
1. L'écran "Database Access" (avec la liste des utilisateurs)
2. L'écran "Network Access" (avec la liste des IPs)
3. La connection string (en masquant le mot de passe !)

---

## 🎯 PROCHAINE ÉTAPE

Une fois que vous avez :
✅ Créé l'utilisateur (Étape 1)
✅ Configuré le réseau (Étape 2)
✅ Copié l'URL de connexion (Étape 3)

**Donnez-moi simplement l'URL complète**, et je lance l'import des 214 articles ! 🚀

---

**Où en êtes-vous ? Avez-vous besoin d'aide pour une étape spécifique ?**
