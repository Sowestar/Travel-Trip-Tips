# Travel Trip N Tips - PRD (Product Requirements Document)

## Session Update: December 2025

### Image Cache 3-Tier System - COMPLETED ✅

**Problem:**
Excessive API calls to Unsplash/Pexels for image search, causing rate limits and costs.

**Solution Implemented:**
A 3-tier image caching system with Cloudinary storage:

---

#### Resolution Tiers

| Tier | Name | Description | Cloudinary API? |
|------|------|-------------|-----------------|
| 1 | DB_EXACT | SHA256 cacheKey match | NO (MongoDB only) |
| 2 | DB_FUZZY | city/category + scoring | NO (MongoDB only) |
| 3 | PROVIDERS | Unsplash/Pexels → persist | YES (upload only) |

**IMPORTANT:** Tiers 1 & 2 never call Cloudinary API - only MongoDB reads.

---

#### Cache Key Spec

```
normalize(text): lowercase → remove accents → remove punctuation → collapse spaces
cacheKey = SHA256(city | place_identifier | category | sorted_keywords)
```

---

#### Fuzzy Scoring Algorithm

| Signal | Points | Notes |
|--------|--------|-------|
| placeId exact match | +10 | Most reliable |
| Rare token match (sagrada, colosseum, etc.) | +6 | High confidence |
| placeName token overlap | +3/word | Excludes generic tokens |
| Keyword overlap | +1/keyword | Max +5 |
| Anti-repeat penalty | -5 | If used in last N hours |

**Guard Rails:**
- Without placeId: requires 2+ overlaps OR rare token match
- Generic tokens excluded: "cathedral", "church", "old", "town", etc.

---

#### Dedup Rules

1. **Primary:** `cacheKey` (unique index)
2. **Secondary:** `source.provider + source.photoId` (partial unique index)
3. **Alias:** Same image can have multiple `aliasKeys` for variant searches

---

#### Anti-Repeat Spec

- **Type:** Soft penalty (NOT hard reject)
- **Penalty:** -5 points in fuzzy scoring
- **Window:** Configurable via `IMAGE_ANTI_REPEAT_HOURS`
- **Fallback:** If penalized, next best candidate is used

---

#### Failure Modes

| Failure | Behavior |
|---------|----------|
| MongoDB down | Skip cache, use providers directly |
| Cloudinary upload fails | Return external URL, log error, don't crash |
| LLM fails | Use validation-based scoring fallback |
| All providers fail | Return Golden Set or null |

---

#### Observability

- **Logs:** `source_tier` on every image response
- **Stats endpoint:** `/api/image-cache/stats`
- **Metrics:** hit-rate, provider_calls_avoided, storage_mb, by_city, by_category
- **Daily counters:** uploads, bytes uploaded

---

#### Configuration (ENV vars)

```env
ENABLE_CLOUDINARY_CACHE=true
IMAGE_ANTI_REPEAT_HOURS=6
IMAGE_ANTI_REPEAT_PENALTY=5
IMAGE_FUZZY_THRESHOLD=5
CLOUDINARY_MAX_WIDTH=1200
CLOUDINARY_MAX_HEIGHT=800
```

---

#### MongoDB Collection: `image_cache_v2`

**Schema:**
```javascript
{
  cacheKey: String (unique),
  aliasKeys: [String],
  city: String,
  country: String,
  category: String,
  placeId: String,
  placeName: String,
  keywords: [String],
  cloudinary: { publicId, url, width, height, format, bytes },
  source: { provider, photoId, sourceUrl, photographer, license },
  quality: { llmConfidence, llmJustification, validationScore },
  usage: { usedCount, lastUsedAt, firstSeenAt }
}
```

**Indexes:**
- `cacheKey` (unique)
- `city + category` (compound)
- `placeId` (sparse)
- `source.provider + source.photoId` (partial unique)
- `usage.lastUsedAt`
- `aliasKeys` (sparse)

---

#### Migration Notes

- **v1 → v2:** Legacy cache (`image_cache`) coexists with v2 (`image_cache_v2`)
- **Backward compat:** Legacy cache still used as fallback
- **Future:** Batch migration script to move 2442 legacy images to Cloudinary

---

### Image Service Fix - COMPLETED ✅

**Problem:**
Image selection engine showing generic fallback images instead of relevant ones.

**Root Cause:**
The strict validation rules in `category_rules.py` required specific keywords (e.g., "monument", "landmark") but Pexels/Unsplash descriptions use common terms like "Eiffel Tower", "view of", etc.

**Solution Implemented:**
1. **`intelligent_image_service.py`**: Enhanced Pexels fallback
   - Added `UNSPLASH_DISABLED` flag (auto-activates on 429/401/403)
   - Increased Pexels results from 3 to 5
   - Added extended Pexels search if low results
   
2. **`category_rules.py`**: Extended "culture" validation
   - Added 30+ landmark terms (tower, eiffel, colosseum, pyramid, cathedral, etc.)
   - Images now validate correctly with Pexels/Unsplash descriptions

**Verification:**
- `POST /api/intelligent-image-search` → Returns valid Pexels images ✅
- Tour Eiffel, Notre-Dame, parks all return appropriate images

---

## Session Update: January 17, 2026

### Multi-Language Content Translation - COMPLETED ✅

**Problem Statement:**
Pages /en, /es, /de and /en/about, /es/about, /de/about displayed French-only content despite correct hreflang/canonical tags.

**Root Cause:**
i18n was initialized with hardcoded `lng: 'fr'` without detecting language from URL path.

**Solution Implemented:**
1. Modified `/app/frontend/src/i18n.js` to detect language from URL on initialization
2. Updated `/app/frontend/public/index.html` hreflang tags to use URL-based format (not `?lang=`)

**Verification Results:**

| Page | Language | Content | Status |
|------|----------|---------|--------|
| `/en` | English | "Discover unique experiences..." | ✅ |
| `/es` | Spanish | "Descubre experiencias únicas..." | ✅ |
| `/de` | German | "Entdecken Sie einzigartige..." | ✅ |
| `/en/about` | English | "About Travel Trip N Tips" | ✅ |
| `/es/about` | Spanish | "Acerca de Travel Trip N Tips" | ✅ |
| `/de/about` | German | "Über Travel Trip N Tips" | ✅ |

**SEO Tags Unchanged:**
- ✅ hreflang: 5 tags (fr, en, es, de, x-default)
- ✅ Canonical: Self-referencing per language
- ✅ Sitemap: Only indexable pages with hreflang

---

### Previous: Multi-Language SEO Implementation (January 17, 2026)

**Completed:**
- URL-based language structure: `/`, `/en`, `/es`, `/de`
- Indexable pages control (noindex for app routes)
- hreflang implementation with 5 tags
- Sitemap with only indexable pages + hreflang

---

### Previous: Split Blog Architecture (January 15, 2026)

**Completed:**
- `/blog` → `https://blog.traveltripntips.com/`
- `/blog/:slug` → `https://blog.traveltripntips.com/blog/:slug`
- Latest articles from external API

**Pending:**
- 🔴 CORS on blog.traveltripntips.com (duplicate headers)

---

## Files Modified This Session

| File | Changes |
|------|---------|
| `/app/frontend/src/i18n.js` | Added `detectLanguageFromURL()` for URL-based language detection |
| `/app/frontend/public/index.html` | Updated hreflang to URL format (removed `?lang=`) |

---

## Backlog

### P0 - Critical
- Fix CORS headers on blog.traveltripntips.com

### P2 - Future
- Translate legal pages (legal, terms, privacy) to EN/ES/DE
- Refactor App.js (extract page components)

---

## External Blog API Requirements

For the Next.js blog at `blog.traveltripntips.com`:

### Endpoint Required:
```
GET /api/articles/latest?limit=6
```

### Expected Response:
```json
[
  {
    "slug": "article-slug",
    "title": "Article Title",
    "excerpt": "Short description...",
    "image": "https://absolute-url-to-image.jpg",
    "publishedAt": "2026-01-15T10:00:00Z"
  }
]
```

### CORS Headers Required:
```
Access-Control-Allow-Origin: https://traveltripntips.com
Access-Control-Allow-Methods: GET, OPTIONS
Access-Control-Allow-Headers: Accept, Content-Type
```

---

## Previous Session Notes (January 4, 2026)

### P1 - AboutPage Multilingual (COMPLETED ✅)
- AboutPage supports FR/EN/ES/DE languages
- All translation keys added to i18n.js

### P0 - Contact Behavior Consistency (COMPLETED ✅)
- Footer and About page contact buttons open FeedbackModal
- ContactPage has noindex, follow meta tag

### SEO Safeguards (COMPLETED ✅)
- Proper robots meta tags on all pages
- Canonical URLs configured

---

## Architecture Summary

```
/app
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── BlogRedirect.jsx      # NEW - Redirect logic
│   │   │   ├── EditorialHomeBlock.jsx # External API + fallback
│   │   │   ├── GlobalFooter.jsx       # External blog link
│   │   │   ├── NavigationBar.jsx      # External blog button
│   │   │   ├── BlogCard.jsx           # External article links
│   │   │   └── CommunityBlock.jsx     # External blog links
│   │   ├── pages/
│   │   │   ├── AboutPage.jsx          # External footer link
│   │   │   ├── ContactPage.jsx        # External footer link
│   │   │   └── ShareExperiencePage.jsx # External redirect
│   │   └── App.js                     # Route redirects
```

---

## Backlog / Future Tasks

### P0 - Blocked
- **Production SSR Routing**: Requires Emergent support intervention

### P1 - Pending
- **Configure Next.js Blog API**: Create `/api/articles/latest` endpoint with CORS
- **Homepage Content Enhancement**: Add 300-600 words editorial content (partially done in EditorialHomeBlock)
- **Sitemap Generation**: Create dynamic sitemap.xml

### P2 - Future
- **Refactor App.js**: Extract ProfilePage and ResultsPage to separate files
- **Re-enable React StrictMode**
- **Golden Set URLs**: Replace placeholder Cloudinary URLs


---

## Deployment Fixes - April 2026

### Issues Fixed
1. **Missing root `/health` endpoint** - Deployment health check expects `/health` but endpoint was only at `/api/health`. Added `@app.get("/health")` at app level.
2. **Blocking asyncio startup code** - `loop.run_until_complete(init_image_cache_indexes())` could hang if MongoDB unreachable. Moved to `@app.on_event("startup")`.
3. **setupProxy.js hardcoded localhost** - Replaced `http://localhost:8001` with `process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001'`.
4. **MONGO_URL/DB_NAME missing from .env** - Added explicitly to backend/.env for deployment secret management.
5. **Hardcoded DB name in image_cache_store.py** - Changed from `_mongo_client.triptease` to `_mongo_client[os.getenv('DB_NAME', 'triptease')]`.
6. **Hardcoded DB name in image_cache_service.py** - Same fix as above.

### Database Architecture Note
The app uses multiple MongoDB databases:
- `test_database` (DB_NAME default): sessions, users, favorites, search_history, user_credits, etc.
- `triptease`: blog_posts, blog_authors, image_cache_v2, monuments_db
- `travel_app`: activities (6143), search_history, user_credits
Image cache modules (image_cache_store, image_cache_service) default to 'triptease' DB independently.
