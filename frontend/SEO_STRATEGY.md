# SEO Strategy for Travel Trip N Tips (React SPA)

## Current State (January 2026)

Travel Trip N Tips is a **client-side React SPA**. SEO is handled via:

1. **Static meta tags** in `index.html` (single source of truth)
2. **Dynamic updates** via `SEOHead` React component for route changes
3. **Cloudflare Worker** for server-side HTML rewriting (lang, canonical, og:locale)
4. **Static sitemap.xml** with hreflang for multilingual pages

### Indexable Pages
| URL | Languages | Type |
|-----|-----------|------|
| `/` | fr (default), en, es, de | Homepage |
| `/about` | fr, en, es, de | About page |
| `/legal`, `/terms`, `/privacy` | fr | Legal pages |

### Non-Indexed Pages (noindex meta)
- `/results`, `/profile`, `/activity/*`
- `/contact`, `/conseils-exclusifs`
- `/payment-*`, `/share-experience`

---

## Hreflang Strategy

**URL-based language structure:**
```
fr (default): https://traveltripntips.com/
en: https://traveltripntips.com/en
es: https://traveltripntips.com/es
de: https://traveltripntips.com/de
```

**NOT using query parameters** (`?lang=`).

Hreflang tags are:
1. Static in `index.html` (for crawlers seeing initial HTML)
2. Dynamic via `SEOHead` (for SPA route changes)
3. Rewritten by Cloudflare Worker (ensures correct values per route)

---

## Canonical URL Strategy

- **Homepage**: Canonical points to language-specific URL
  - `/en` → canonical: `https://traveltripntips.com/en`
- **App routes** (noindex): Generic canonical is acceptable since they're not indexed

---

## Future Improvements

### Option A: Prerender Service (Bot-Only)

For improved SEO without full SSR migration:

1. **Add environment variables:**
   ```
   PRERENDER_ENABLED=false
   PRERENDER_SERVICE_URL=https://service.prerender.io/
   PRERENDER_TOKEN=your-token
   ```

2. **Bot detection in Cloudflare Worker:**
   ```javascript
   const isBot = /googlebot|bingbot|slurp|duckduckbot/i.test(userAgent);
   if (isBot && PRERENDER_ENABLED) {
     return fetch(`${PRERENDER_SERVICE_URL}${originalUrl}`);
   }
   ```

3. **Services to consider:**
   - Prerender.io
   - Rendertron (self-hosted)
   - Cloudflare Workers + HTMLRewriter (current approach)

### Option B: SSR/SSG for Key Pages (Next.js Migration)

For 3-5 marketing pages only:

1. **Create a separate Next.js app** for:
   - `/` (homepage)
   - `/about`
   - `/destinations` (future)

2. **Keep React SPA** for app functionality:
   - `/results`, `/profile`, `/activity/*`

3. **Proxy routing** at Cloudflare level:
   - Marketing pages → Next.js
   - App pages → React SPA

---

## Verification Checklist

### Local Testing
```bash
# Build the app
cd /app/frontend && yarn build

# Check files exist
ls -la build/robots.txt build/sitemap.xml

# Verify single title
grep -c "<title>" build/index.html
# Expected: 1

# Verify canonical
grep "canonical" build/index.html
# Expected: 1 line with href="https://traveltripntips.com/"
```

### Production Testing (after deploy)

**robots.txt:**
```bash
curl -I https://traveltripntips.com/robots.txt
# Expected: HTTP 200, Content-Type: text/plain
```

**sitemap.xml:**
```bash
curl -I https://traveltripntips.com/sitemap.xml
# Expected: HTTP 200, Content-Type: application/xml or text/xml
```

**HTML validation (Linux/Mac):**
```bash
curl -sL https://traveltripntips.com/ | grep -E "<title>|canonical|og:url|hreflang"
```

**HTML validation (Windows):**
```cmd
curl -sL https://traveltripntips.com/ | findstr /i "title canonical og:url hreflang"
```

**Lighthouse SEO:**
- Run Lighthouse in Chrome DevTools
- SEO score should be 90+
- No "document has duplicate titles" warning
- No "document does not have valid hreflang" errors

---

## Files Reference

| File | Purpose |
|------|---------|
| `/public/index.html` | Static SEO meta tags (single source of truth) |
| `/public/robots.txt` | Crawler directives + sitemap reference |
| `/public/sitemap.xml` | Complete sitemap with hreflang |
| `/src/components/SEOHead.jsx` | Dynamic meta tag updates for SPA routes |
| `CLOUDFLARE_WORKER_SEO.js` | Server-side HTML rewriting |

---

## Best Practices Reminder

> **For true per-URL HTML coherence, SSR/SSG is required.**
> 
> Current SPA approach with Cloudflare Worker rewriting is a pragmatic solution
> that works for most crawlers but may not be 100% reliable for all edge cases.
> 
> Plan to migrate critical marketing pages to SSR/SSG when resources allow.
