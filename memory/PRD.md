# Travel Trip N Tips - PRD (Product Requirements Document)

## Original Problem Statement
Build a sophisticated "Intelligent Image System" to ensure all images in a travel application are contextually relevant. The application also required a full SEO overhaul for Google compliance, including server-side rendering for the blog and proper URL redirections.

## Core Features

### 1. Intelligent Image System (Completed)
- Rule-based image validation system integrated into `server.py`
- Activity visibility validator ensuring observable activities in images
- Golden Set of approved images as fallback
- Multi-source image search (Unsplash, Pexels)

### 2. Blog SEO Architecture (Completed)
- **Server-Side Rendering (SSR)** for blog articles via `blog_seo.py`
- **SEO-friendly slugs** instead of UUIDs
- **Dedicated blog sitemap** at `/api/blog/sitemap-seo.xml`
- **Canonical URL enforcement** (non-www domain)

### 3. HTTP 301 Redirects - ASGI Middleware (Completed - Jan 4, 2026)
- **Server-side-only 301 redirect** via ASGI middleware (`seo_redirect_middleware.py`)
- Intercepts `/blog/{uuid}` BEFORE any route handler
- Single redirect chain: `/blog/{uuid}` → 301 → `/blog/{slug}` → 200

### 4. Social Sharing Previews - PRODUCTION FIX (Jan 4, 2026)

**Problem**: En production, `/blog/{slug}` retourne le HTML SPA générique (index.html).
Les bots Telegram/Facebook ne rendent pas JavaScript → ils voient les meta tags homepage.

**Solution Backend (Implémentée)**:
- Route `/blog/{slug}` dans `server.py` retourne du SSR HTML complet
- Meta tags OG incluent maintenant:
  - `og:image:secure_url` 
  - `og:image:type="image/jpeg"` (compatibilité Telegram)
- Images forcées en JPEG via Cloudinary (`f_jpg`)

**Configuration Production Requise** ⚠️:
- Fichier `nginx.conf.production` créé
- DOIT être déployé sur le serveur pour router `/blog/*` vers le backend
- Sans cette config, les requêtes `/blog/*` vont au frontend SPA

## Fichiers Clés

### SSR & Social Sharing
- `/app/backend/server.py` - Route SSR `/blog/{slug}` + debug endpoint
- `/app/backend/routes/blog_seo.py` - Templates SSR + JPEG images
- `/app/nginx.conf.production` - Config nginx à déployer
- `/app/DEPLOY_SSR.md` - Guide de déploiement

### Middleware & Redirects
- `/app/backend/seo_redirect_middleware.py` - ASGI middleware 301
- `/app/frontend/src/setupProxy.js` - Proxy dev (ne fonctionne pas en prod)

## Tests GO/NO-GO Passés (Preview)

```
✅ /blog/{slug} → HTTP 200 + text/html
✅ og:type="article" (pas "website")
✅ og:image:type="image/jpeg"
✅ og:image → HTTP 200 + Content-Type: image/jpeg
✅ /api/debug/og → retourne meta tags article
```

## Action Requise pour Production

**Pour que les previews fonctionnent sur traveltripntips.com** :

1. Déployer `nginx.conf.production` sur le serveur
2. La section critique route `/blog/*` vers le backend :
```nginx
location ~ ^/blog/(.+)$ {
    proxy_pass http://backend;
}
```
3. Tester avec : `curl -A "TelegramBot" https://traveltripntips.com/blog/{slug}`

## Backlog

### P1 - High Priority
- [ ] **Déployer nginx.conf.production** (bloque les previews Telegram)
- [ ] Populate Golden Set avec URLs Cloudinary validées

### P2 - Medium Priority
- [ ] Refactoriser `server.py` en modules plus petits
