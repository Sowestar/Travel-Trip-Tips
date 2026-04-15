# Travel Trip N Tips - PRD (Product Requirements Document)

## Session Update: December 2025

### Image Cache 3-Tier System - COMPLETED

**Solution Implemented:**
A 3-tier image caching system with Cloudinary storage:
- Tier 1: DB_EXACT (SHA256 cacheKey match)
- Tier 2: DB_FUZZY (city/category + scoring)
- Tier 3: PROVIDERS (Unsplash/Pexels + persist)

### Image Service Fix - COMPLETED
Enhanced Pexels fallback, extended culture validation keywords.

---

## Session Update: January 17, 2026

### Multi-Language Content Translation - COMPLETED
- URL-based language detection: `/`, `/en`, `/es`, `/de`
- hreflang implementation with 5 tags
- Sitemap with only indexable pages + hreflang

### Split Blog Architecture - COMPLETED
- `/blog` → `https://blog.traveltripntips.com/`
- Latest articles from external API via `/api/blog-preview` proxy

---

## Session Update: April 15, 2026

### Deployment Fixes - COMPLETED

**Root Causes Identified & Fixed:**

1. **`ModuleNotFoundError: No module named 'fastuuid'`**
   - litellm 1.80.0 (internal Emergent asset) requires `fastuuid`
   - Fix: Added `fastuuid==0.14.0` to requirements.txt

2. **Blocking MongoDB SRV DNS at import time**
   - `AsyncIOMotorClient(MONGO_URL)` at module level blocks on Atlas SRV DNS resolution
   - Fix: Deferred to startup event with `_ensure_mongo()` lazy init

3. **21MB world_cities.json loaded at import**
   - 154K entries consuming ~130MB at import time (294MB peak)
   - Fix: Deferred to startup event, reduced import memory to 168MB

4. **Module-level `create_index()` in route files**
   - `routes/analytics.py` crashed with `OperationFailure: not authorized`
   - All 4 route files had module-level synchronous `MongoClient()` + `create_index()`
   - Fix: Rewrote all route files with lazy init patterns

5. **Module-level service initialization**
   - `ImageCache(db)` and `CountryPhotoCache(db)` at module level
   - Fix: Deferred to startup event

**Files Modified:**
- `/app/backend/server.py` - Lazy MongoDB, deferred world_cities, deferred services
- `/app/backend/seo_redirect_middleware.py` - Fixed DB name to `triptease`, added timeouts
- `/app/backend/routes/analytics.py` - Rewritten with Motor async + lazy init
- `/app/backend/routes/blog.py` - LazyCollection pattern
- `/app/backend/routes/blogAnalytics.py` - LazyCollection pattern
- `/app/backend/routes/blog_seo.py` - LazyCollection pattern
- `/app/backend/requirements.txt` - Added fastuuid==0.14.0

**Production Status:** DEPLOYED & WORKING
- `/api/health` → 200 OK
- `/api/blog-preview` → 200 OK (6 articles)
- Frontend → 200 OK

---

## Architecture Summary

```
/app
├── backend/
│   ├── server.py                    # Main server (lazy MongoDB, deferred init)
│   ├── config.py                    # Centralized env loading
│   ├── image_cache_store.py         # Image cache with try/except indexes
│   ├── image_cache_service.py       # Image cache service
│   ├── seo_redirect_middleware.py   # SEO 301/410 redirects (triptease DB)
│   ├── seo_redirect_mapping.py      # Redirect URL mappings
│   ├── routes/
│   │   ├── analytics.py             # Motor async, lazy init
│   │   ├── blog.py                  # LazyCollection pattern
│   │   ├── blogAnalytics.py         # LazyCollection pattern
│   │   └── blog_seo.py             # LazyCollection pattern
│   └── requirements.txt             # 131 packages incl. fastuuid
├── frontend/
│   └── src/
│       └── setupProxy.js            # Env-based proxy target
└── memory/
    └── PRD.md
```

---

## Backlog

### P1 - Pending
- Next.js Blog SEO fixes (sitemap, canonicals, hreflang for blog.traveltripntips.com)
- SEO noindex missing on `/results` and `/profile` pages
- Golden Set URLs: Replace placeholder Cloudinary URLs

### P2 - Future
- Refactor server.py (9000+ lines) into modules
- Refactor App.js into smaller components
- Re-enable React StrictMode
- Translate legal pages (legal, terms, privacy) to EN/ES/DE
- Golden priority logic in golden_set_manager.py

### Production Notes
- `DB_NAME` in production Atlas is `seo-blog-deploy-test_database` (auto-named by Emergent)
- Blog posts live in `triptease` database
- image_cache_store index creation errors are non-fatal (try/except)
