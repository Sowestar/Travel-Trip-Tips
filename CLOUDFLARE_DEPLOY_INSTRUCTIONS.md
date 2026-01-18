# Cloudflare Configuration for traveltripntips.com

## 1. Deploy Worker (SEO HTMLRewriter)

### Steps:
1. Go to Cloudflare Dashboard > Workers & Pages
2. Click "Create application" > "Create Worker"
3. Name it: `ttt-seo-rewriter`
4. Paste the code from `/app/CLOUDFLARE_WORKER_SEO.js`
5. Click "Save and Deploy"

---

## 2. Add Worker Routes (CRITICAL - DO NOT USE /*)

⚠️ **DO NOT use `traveltripntips.com/*`** - This impacts static assets (JS/CSS/API).

### Required Routes (add ALL of these):

| Route | Purpose |
|-------|---------|
| `traveltripntips.com/` | Homepage FR (default) |
| `traveltripntips.com/en*` | Homepage EN + subpages |
| `traveltripntips.com/es*` | Homepage ES + subpages |
| `traveltripntips.com/de*` | Homepage DE + subpages |
| `traveltripntips.com/about*` | About page FR |
| `traveltripntips.com/en/about*` | About page EN |
| `traveltripntips.com/es/about*` | About page ES |
| `traveltripntips.com/de/about*` | About page DE |

### If Route Limit Applies, Prioritize:
1. `traveltripntips.com/en*`
2. `traveltripntips.com/es*`
3. `traveltripntips.com/de*`
4. `traveltripntips.com/about*`

### How to Add Routes:
1. Go to Workers & Pages > `ttt-seo-rewriter` > Settings > Triggers
2. Under "Routes", click "Add route"
3. Add each route above one by one
4. Zone: `traveltripntips.com`

---

## 3. WAF Rule - Bypass Challenges for Verified Bots

### Create Rule:
1. Go to Cloudflare Dashboard > Security > WAF > Custom rules
2. Click "Create rule"

### Rule Configuration:

**Rule name:** `Allow Verified Bots - Skip Challenges`

**Expression (copy exactly):**
```
(http.host eq "traveltripntips.com" and cf.verified_bot_category in {"Search Engine Crawler" "Search Engine Optimization"}) or (http.host eq "www.traveltripntips.com" and cf.verified_bot_category in {"Search Engine Crawler" "Search Engine Optimization"})
```

**Or simplified:**
```
(cf.verified_bot_category in {"Search Engine Crawler" "Search Engine Optimization"})
```

**Action:** `Skip`

**Skip options (check ALL):**
- ✅ All remaining custom rules
- ✅ Rate limiting
- ✅ Super Bot Fight Mode
- ✅ Managed rules (WAF)
- ✅ All managed rules

### Alternative - Using Expression Builder:
1. Field: `Verified Bot Category`
2. Operator: `is in`
3. Value: `Search Engine Crawler`, `Search Engine Optimization`
4. Action: Skip > Check all bypass options

**Goal:** Remove `/cdn-cgi/challenge-platform` scripts from bot-accessed HTML.

---

## 4. Validation Commands (Windows Compatible)

### Test /en (English):
```cmd
curl -sL https://traveltripntips.com/en | findstr /i "html lang canonical og:url og:locale"
```

**Expected output contains:**
- `lang="en"`
- `canonical` with `/en`
- `og:url` with `/en`
- `og:locale` = `en_US`

### Test /es (Spanish):
```cmd
curl -sL https://traveltripntips.com/es | findstr /i "html lang canonical og:url og:locale"
```

**Expected:**
- `lang="es"`
- `canonical` with `/es`
- `og:locale` = `es_ES`

### Test /de (German):
```cmd
curl -sL https://traveltripntips.com/de | findstr /i "html lang canonical og:url og:locale"
```

**Expected:**
- `lang="de"`
- `canonical` with `/de`
- `og:locale` = `de_DE`

### Test /de/about:
```cmd
curl -sL https://traveltripntips.com/de/about | findstr /i "html lang canonical og:url"
```

**Expected:**
- `lang="de"`
- `canonical` with `/de/about`

### Test Default Homepage (/):
```cmd
curl -sL https://traveltripntips.com/ | findstr /i "html lang canonical"
```

**Expected:**
- `lang="fr"`
- `canonical` = `https://traveltripntips.com/`

---

## 5. Bot Challenge Bypass Validation

### Simulate Googlebot:
```cmd
curl -A "Googlebot/2.1 (+http://www.google.com/bot.html)" -sL https://traveltripntips.com/en | findstr /i "challenge-platform"
```

**Expected:** No output (no challenge script)

### Simulate Bingbot:
```cmd
curl -A "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)" -sL https://traveltripntips.com/en | findstr /i "challenge-platform"
```

**Expected:** No output (no challenge script)

---

## 6. Linux/Mac Validation (Alternative)

```bash
# Test /en
curl -sL "https://traveltripntips.com/en" | grep -E 'html.*lang=|canonical|og:url|og:locale'

# Test /es
curl -sL "https://traveltripntips.com/es" | grep -E 'html.*lang=|canonical|og:url|og:locale'

# Test /de
curl -sL "https://traveltripntips.com/de" | grep -E 'html.*lang=|canonical|og:url|og:locale'

# Test bot bypass
curl -A "Googlebot/2.1" -sL "https://traveltripntips.com/en" | grep -i "challenge-platform"
```

---

## Summary Checklist

| Task | Status |
|------|--------|
| Deploy Worker `ttt-seo-rewriter` | ⬜ |
| Add route `traveltripntips.com/` | ⬜ |
| Add route `traveltripntips.com/en*` | ⬜ |
| Add route `traveltripntips.com/es*` | ⬜ |
| Add route `traveltripntips.com/de*` | ⬜ |
| Add route `traveltripntips.com/about*` | ⬜ |
| Add route `traveltripntips.com/en/about*` | ⬜ |
| Add route `traveltripntips.com/es/about*` | ⬜ |
| Add route `traveltripntips.com/de/about*` | ⬜ |
| Create WAF rule for verified bots | ⬜ |
| Validate /en returns lang="en" | ⬜ |
| Validate bot bypass (no challenge) | ⬜ |
| Purge Cloudflare cache | ⬜ |

---

## Troubleshooting

### Worker not applying on /en:
1. Verify route `traveltripntips.com/en*` exists (with asterisk)
2. Check Worker is deployed (green status)
3. Purge cache: Caching > Configuration > Purge Everything

### Still getting lang="fr" on /en:
1. Check Worker logs: Workers > ttt-seo-rewriter > Logs
2. Verify route matches (en* not /en/)
3. Add `?nocache=1` to URL to bypass CDN

### Bots still getting JS challenge:
1. Verify WAF rule is FIRST in rule order
2. Check rule is enabled (green toggle)
3. Verify expression includes both host variants
4. Test with exact Googlebot user-agent string
