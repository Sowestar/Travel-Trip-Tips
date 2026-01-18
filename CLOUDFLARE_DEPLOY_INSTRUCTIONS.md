# Cloudflare Configuration for traveltripntips.com

## 1. Deploy Worker (SEO HTMLRewriter)

### Steps:
1. Go to Cloudflare Dashboard > Workers & Pages
2. Click "Create application" > "Create Worker"
3. Name it: `ttt-seo-rewriter`
4. Paste the code from `/app/CLOUDFLARE_WORKER_SEO.js`
5. Click "Save and Deploy"

### Add Route:
1. Go to Workers & Pages > ttt-seo-rewriter > Settings > Triggers
2. Add route: `traveltripntips.com/*`
3. Add route: `www.traveltripntips.com/*`

---

## 2. WAF Rule - Bypass JS Challenge for Verified Bots

### Create Rule:
1. Go to Cloudflare Dashboard > Security > WAF
2. Click "Create rule"
3. Rule name: `Allow Verified Bots`

### Expression:
```
(cf.client.bot) or (cf.verified_bot_category in {"Search Engine Crawler" "Search Engine Optimization" "Accessibility" "Feed Fetcher"})
```

### Action: `Skip` with options:
- ✅ Skip all remaining custom rules
- ✅ Skip rate limiting
- ✅ Skip JS Challenge

### Or use Expression Builder:
- Field: `Verified Bot Category`
- Operator: `is in`
- Value: Select all search engine categories

---

## 3. Validation Commands

After deploying, run these curl commands to validate:

```bash
# Test /en - should return lang="en" and canonical ending with /en
curl -s "https://traveltripntips.com/en" | grep -E 'html.*lang=|link.*canonical'

# Expected output:
# <html lang="en">
# <link rel="canonical" href="https://traveltripntips.com/en" />

# Test /es
curl -s "https://traveltripntips.com/es" | grep -E 'html.*lang=|link.*canonical'

# Expected:
# <html lang="es">
# <link rel="canonical" href="https://traveltripntips.com/es" />

# Test /de/about
curl -s "https://traveltripntips.com/de/about" | grep -E 'html.*lang=|link.*canonical'

# Expected:
# <html lang="de">
# <link rel="canonical" href="https://traveltripntips.com/de/about" />

# Test OG tags
curl -s "https://traveltripntips.com/en" | grep -E 'og:url|og:locale'

# Expected:
# <meta property="og:url" content="https://traveltripntips.com/en" />
# <meta property="og:locale" content="en_US" />
```

---

## 4. Bot Verification Test

```bash
# Simulate Googlebot (should not get JS challenge)
curl -A "Googlebot/2.1 (+http://www.google.com/bot.html)" \
     -s -o /dev/null -w "%{http_code}" \
     "https://traveltripntips.com/en"

# Should return 200, not 503 (JS challenge)
```

---

## Summary

| Component | Action |
|-----------|--------|
| Worker | Deploy `CLOUDFLARE_WORKER_SEO.js` |
| Route | `traveltripntips.com/*` |
| WAF Rule | Skip challenges for verified bots |
| Validation | `curl` commands above |

---

## Troubleshooting

### Worker not applying:
1. Check route is correct (no typos)
2. Verify worker is deployed (green status)
3. Clear Cloudflare cache: Caching > Purge Everything

### Still getting lang="fr":
1. Check Worker logs in Cloudflare Dashboard
2. Verify the route pattern matches
3. Try with `?nocache=1` to bypass CDN cache

### Bot still getting JS challenge:
1. Verify WAF rule is enabled (green toggle)
2. Check rule order (bot rule should be first)
3. Test with different bot user-agents
