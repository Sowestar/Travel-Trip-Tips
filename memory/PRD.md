# Travel Trip N Tips - PRD (Product Requirements Document)

## Session Update: December 2025

### Image Cache 3-Tier System - COMPLETED ✅

**Problem:**
Excessive API calls to Unsplash/Pexels for image search, causing rate limits and costs.

**Solution Implemented:**
A 3-tier image caching system with Cloudinary storage:

1. **Tier 1 (DB_EXACT)**: Exact match by SHA256 cacheKey
2. **Tier 2 (DB_FUZZY)**: Fuzzy match by city/category with scoring algorithm
3. **Tier 3 (PROVIDERS)**: External API call → auto-persist to Cloudinary + MongoDB

**Files Created/Modified:**
- `image_cache_store.py` (NEW): Main cache module with all tier logic
- `intelligent_image_service.py`: Integrated cache lookup before providers, persist after selection
- `config.py`: Added cache configuration variables
- `server.py`: Added index initialization and stats endpoint

**MongoDB Collection:** `image_cache_v2`
- Indexes: cacheKey (unique), city+category, placeId, text(placeName+keywords)

**Configuration:**
```env
ENABLE_CLOUDINARY_CACHE=true
IMAGE_ANTI_REPEAT_HOURS=1  
IMAGE_FUZZY_THRESHOLD=3
```

**Results:**
- First request: PEXELS provider → Cloudinary upload → MongoDB cache
- Second similar request: DB_FUZZY → Cloudinary URL (zero API calls)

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
