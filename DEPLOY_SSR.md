# 🚀 Guide de Déploiement SSR pour Social Sharing

## Problème Résolu
Les previews Telegram/Facebook/WhatsApp affichaient la carte homepage au lieu de l'article car :
- En production, `/blog/{slug}` retourne `index.html` (SPA React)
- Les bots sociaux ne rendent pas JavaScript
- Ils voient donc les meta tags génériques de la homepage

## Solution Implémentée

### 1. Backend SSR Route
Le backend a maintenant une route `/blog/{slug}` qui retourne du HTML SSR complet avec :
- `og:type="article"`
- `og:title`, `og:description`, `og:url`
- `og:image` en JPEG (pas webp) pour compatibilité Telegram
- `og:image:secure_url`, `og:image:type="image/jpeg"`
- `og:image:width="1200"`, `og:image:height="630"`
- `twitter:card="summary_large_image"`

### 2. Configuration Nginx Requise

**⚠️ CRITIQUE : En production, vous devez configurer nginx pour router `/blog/*` vers le backend.**

Copiez `/app/nginx.conf.production` et appliquez-le :

```bash
# Sur le serveur de production
cp /app/nginx.conf.production /etc/nginx/sites-available/traveltripntips.conf
ln -sf /etc/nginx/sites-available/traveltripntips.conf /etc/nginx/sites-enabled/
nginx -t
nginx -s reload
```

La section clé est :
```nginx
location ~ ^/blog/(.+)$ {
    proxy_pass http://backend;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

### 3. Alternative Cloudflare Workers (si pas accès nginx)

Si vous utilisez Cloudflare et n'avez pas accès à nginx, créez un Worker :

```javascript
addEventListener('fetch', event => {
  event.respondWith(handleRequest(event.request))
})

async function handleRequest(request) {
  const url = new URL(request.url)
  
  // Route /blog/{slug} to backend for SSR
  if (url.pathname.match(/^\/blog\/[^\/]+$/)) {
    const backendUrl = `https://your-backend.com${url.pathname}`
    return fetch(backendUrl, {
      method: request.method,
      headers: request.headers,
    })
  }
  
  // All other requests go to origin
  return fetch(request)
}
```

## Tests de Validation

Après déploiement, exécutez ces tests :

```bash
# 1. Route correcte
curl -I "https://traveltripntips.com/blog/{slug}"
# → HTTP 200 + Content-Type: text/html

# 2. Meta tags dans le source
curl -s "https://traveltripntips.com/blog/{slug}" | grep 'og:type'
# → <meta property="og:type" content="article">

# 3. Bot Telegram
curl -A "TelegramBot" "https://traveltripntips.com/blog/{slug}" | grep 'og:title'
# → Doit contenir le titre de l'article

# 4. OG Image accessible
curl -I "{og:image URL}"
# → HTTP 200 + Content-Type: image/jpeg

# 5. Debug endpoint
curl "https://traveltripntips.com/api/debug/og?url=https://traveltripntips.com/blog/{slug}"
# → Retourne les meta tags extraits
```

## Fichiers Modifiés

- `/app/backend/server.py` - Route SSR `/blog/{slug}`
- `/app/backend/routes/blog_seo.py` - Templates SSR + JPEG pour images
- `/app/nginx.conf.production` - Configuration nginx à déployer
- `/app/frontend/src/setupProxy.js` - Proxy dev (ne fonctionne pas en prod)

## Checklist Déploiement

- [ ] Copier `nginx.conf.production` sur le serveur
- [ ] Tester avec `nginx -t`
- [ ] Recharger nginx : `nginx -s reload`
- [ ] Vérifier : `curl -I https://traveltripntips.com/blog/{slug}`
- [ ] Tester partage sur Telegram
- [ ] Purger cache Cloudflare si nécessaire
