# Configuration du Webhook Stripe pour TTT

## ✅ Statut Actuel

- ✅ Clés API Stripe configurées (LIVE/Production)
- ✅ Endpoint de checkout fonctionnel
- ⚠️ Webhook à configurer pour recevoir les confirmations de paiement

---

## 🔗 Configuration du Webhook Stripe

### Étape 1 : Accéder au Dashboard Stripe

1. Allez sur https://dashboard.stripe.com/
2. Connectez-vous avec votre compte
3. Assurez-vous d'être en **mode LIVE** (toggle en haut à droite)

### Étape 2 : Créer le Webhook

1. Dans le menu de gauche, cliquez sur **Développeurs** → **Webhooks**
2. Cliquez sur **+ Ajouter un point de terminaison** (ou **Add endpoint**)

### Étape 3 : Configurer l'URL du Webhook

**URL à utiliser** :
```
https://www.traveltripntips.com/api/webhook/stripe
```

**Description** (optionnel) :
```
TTT Payment Confirmations
```

### Étape 4 : Sélectionner les Événements

Cochez les événements suivants (essentiels pour le bon fonctionnement) :

#### ✅ Événements à activer :
- `checkout.session.completed` - ✅ OBLIGATOIRE
- `checkout.session.expired`
- `payment_intent.succeeded`
- `payment_intent.payment_failed`
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`

**Recommandation** : Vous pouvez aussi sélectionner "Recevoir tous les événements" pour une couverture complète.

### Étape 5 : Récupérer le Secret du Webhook

1. Une fois le webhook créé, Stripe affichera un **secret de signature**
2. Il commence par `whsec_...`
3. **Copiez cette valeur**

### Étape 6 : Configurer le Secret dans l'Application

Vous devez me fournir le secret webhook pour que je le configure dans le fichier `.env`.

**Format attendu** :
```
whsec_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 🧪 Tester le Webhook

### Option 1 : Test depuis le Dashboard Stripe

1. Allez dans **Développeurs → Webhooks**
2. Cliquez sur votre webhook
3. Cliquez sur **Envoyer un événement test**
4. Sélectionnez `checkout.session.completed`
5. Cliquez sur **Envoyer l'événement test**

### Option 2 : Test avec un Vrai Paiement de Test

Vous pouvez utiliser les cartes de test Stripe :
- **Carte qui réussit** : `4242 4242 4242 4242`
- **Date d'expiration** : N'importe quelle date future
- **CVC** : N'importe quel 3 chiffres
- **Code postal** : N'importe quel code

---

## 🔍 Vérifier que le Webhook Fonctionne

### Dans Stripe Dashboard :

1. Allez dans **Développeurs → Webhooks**
2. Cliquez sur votre webhook
3. Consultez l'onglet **Tentatives récentes**
4. Vous devriez voir :
   - ✅ Statut : 200 OK (succès)
   - ❌ Statut : 4xx ou 5xx (erreur)

### Dans les Logs Backend TTT :

Après un paiement réussi, vous devriez voir dans les logs :
```bash
tail -f /var/log/supervisor/backend.*.log | grep webhook
```

Messages attendus :
```
INFO: Webhook received: checkout.session.completed
INFO: Payment successful for user: xxx
INFO: TTT credits added: +10 TTT
```

---

## 📋 Que Se Passe-t-il Après un Paiement ?

### Flux Complet :

1. **Utilisateur clique sur "Acheter"** dans l'app TTT
2. **Redirection vers Stripe Checkout**
3. **Utilisateur saisit ses informations de paiement**
4. **Paiement traité par Stripe**
5. **Stripe envoie un webhook** → `https://www.traveltripntips.com/api/webhook/stripe`
6. **Notre backend reçoit le webhook** :
   - Vérifie la signature
   - Met à jour le statut du paiement dans MongoDB
   - **Crédite les TTT** sur le compte utilisateur
   - Ou **active l'abonnement Premium** selon le type d'achat
7. **Utilisateur redirigé vers** `/payment-success`
8. **L'app affiche** le nouveau solde TTT ou le statut Premium

---

## ⚠️ Important - Sécurité

### Le Webhook Secret est CRITIQUE :

- ✅ Il **vérifie** que les webhooks viennent bien de Stripe
- ✅ Il **empêche** les faux paiements frauduleux
- ❌ **Sans lui**, n'importe qui pourrait envoyer de faux webhooks

**Status actuel** :
```
STRIPE_WEBHOOK_SECRET=whsec_PLACEHOLDER_TO_CONFIGURE
```

⚠️ **Les paiements fonctionnent MAIS les confirmations ne seront pas traitées tant que le webhook secret n'est pas configuré.**

---

## 🔄 Après Configuration

Une fois le webhook secret configuré, il faudra :

1. Me fournir le secret : `whsec_...`
2. Je le configurerai dans `.env`
3. Redémarrage du backend
4. Test d'un paiement complet

---

## 📊 Packages Configurés

### TTT Credits :
- **10 TTT** - 1,99 €
- **25 TTT** - 3,99 € (le plus populaire)
- **50 TTT** - 6,99 €

### Premium Subscription :
- **Premium Mensuel** - 4,99 €/mois
- **Premium Annuel** - 49,99 €/an (économie de 17%)

---

## 🆘 En Cas de Problème

### Webhook ne reçoit rien :
1. Vérifier que l'URL est correcte
2. Vérifier que l'app est accessible depuis Internet
3. Vérifier les logs Stripe pour les erreurs

### Paiements réussissent mais crédits non ajoutés :
1. Vérifier le webhook secret dans `.env`
2. Vérifier les logs backend pour les erreurs webhook
3. Vérifier que les événements corrects sont activés

### Erreur de signature :
- Le webhook secret est incorrect
- Fournir le bon secret depuis le dashboard Stripe

---

**Date de configuration** : 26 novembre 2025
**Status** : ⚠️ Webhook secret à configurer
