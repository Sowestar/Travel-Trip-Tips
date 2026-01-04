# 📧 Message pour le Support Emergent

**À envoyer à :**
- Email : support@emergent.sh
- Discord : https://discord.gg/VzKfwCXC4A

---

## Objet : Routing production — /blog/* must hit backend SSR (social previews + SEO)

**Job ID** : `7cbb0d17-77df-4e33-b3bb-7807c8157597`
**Domaine** : https://traveltripntips.com

---

### Contexte

Sur notre domaine de production https://traveltripntips.com, les URLs d'articles `/blog/{slug}` sont servies par le frontend React (index.html SPA). Les bots sociaux (Telegram/Facebook/WhatsApp) ne rendent pas JavaScript, donc ils ne voient pas les meta tags OG/Twitter et **affichent la carte homepage au lieu de l'article**.

### Ce qui fonctionne déjà

Nous avons une route backend SSR opérationnelle qui retourne un HTML complet avec tous les meta tags :

```
GET /api/blog-seo/article/{slug}
```

**Test de validation** :
```bash
curl -A "TelegramBot" "https://traveltripntips.com/api/blog-seo/article/10-destinations-de-reve-a-decouvrir-avant-2026" | grep og:title
# → <meta property="og:title" content="10 destinations de rêve...">
```

### Problème de routage actuel

En production, l'infrastructure route :
- `/api/*` → backend ✅
- `/*` → frontend (React SPA) ❌ pour `/blog/*`

### Demande

Nous avons besoin d'un **routage personnalisé** en production :

1. **Router `GET /blog/*` vers le backend (FastAPI)** au lieu du frontend
   - Idéalement sans redirect : `/blog/{slug}` → 200 text/html (SSR direct)
   
2. **(Optionnel)** Router aussi `GET /robots.txt` et `GET /sitemap.xml` vers le backend

3. **Confirmer** qu'aucun WAF/challenge ne bloque les User-Agents des bots sociaux

### Critères GO/NO-GO

Après activation du routage, ces tests doivent passer :

```bash
# Test 1: Route retourne SSR HTML (pas index.html SPA)
curl -I "https://traveltripntips.com/blog/10-destinations-de-reve-a-decouvrir-avant-2026"
# → HTTP 200 + Content-Type: text/html

# Test 2: Meta tags article dans le source (pas homepage)
curl -s "https://traveltripntips.com/blog/10-destinations-de-reve-a-decouvrir-avant-2026" | grep og:type
# → <meta property="og:type" content="article">
# ❌ NE DOIT PAS contenir "enable javascript" ou og:type="website"

# Test 3: Bot social reçoit le même contenu
curl -A "TelegramBot" -s "https://traveltripntips.com/blog/10-destinations-de-reve-a-decouvrir-avant-2026" | grep og:title
# → <meta property="og:title" content="10 destinations de rêve...">
```

### Configuration souhaitée

Règle de routage type :
```
/blog/* → backend service (FastAPI sur port 8001)
```

Ou équivalent nginx :
```nginx
location ~ ^/blog/(.+)$ {
    proxy_pass http://backend;
}
```

### Impact business

Sans ce routage, les previews sur Telegram/Facebook/WhatsApp/LinkedIn affichent la carte homepage générique au lieu de l'article, ce qui **réduit significativement le taux de clic** sur les partages sociaux.

---

Merci de nous indiquer si cette configuration est possible et comment l'activer.

Cordialement,
[Votre nom]
