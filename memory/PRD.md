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
- Pattern matched: `^/blog/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(_[a-z]{2})?$`
- Single redirect chain: `/blog/{uuid}` → 301 → `/blog/{slug}` → 200
- Headers: `Cache-Control: public, max-age=86400`, `X-Robots-Tag: noindex`, empty body
- Frontend proxy configured via `setupProxy.js` to route ALL `/blog/*` to backend

### 4. Social Sharing Previews - FIXED (Jan 4, 2026)
**Problem**: WhatsApp/Facebook showed generic homepage card instead of article preview.
**Root Cause**: `/blog/{slug}` was served by React SPA (generic index.html), not backend SSR.

**Solution Implemented**:
- `setupProxy.js` now routes ALL `/blog/*` to backend (not just UUIDs)
- Backend serves SSR HTML **directly** at `/blog/{slug}` - NO REDIRECTS
- Meta tags rendered server-side in initial HTML response
- Host-aware: works on both production and preview domains

**Features**:
- Open Graph tags: og:type, og:site_name, og:title, og:description, og:url, og:image (1200x630), og:locale
- Twitter Card: summary_large_image with all required tags
- JSON-LD structured data
- 404 response (not homepage) for non-existent slugs
- Debug endpoint: `/api/debug/og?url=<encoded_url>`

## What's Been Implemented

### January 4, 2026
- [x] Fixed social sharing: `/blog/{slug}` now serves SSR directly (no redirect)
- [x] Updated `setupProxy.js` to route ALL /blog/* to backend
- [x] Added `/api/debug/og` endpoint for testing social bot fetches
- [x] Host-aware SSR (works on preview and production domains)
- [x] 404 response for non-existent articles (not homepage fallback)

### Previous Sessions
- [x] Created `seo_redirect_middleware.py` for UUID 301 redirects
- [x] Intelligent Image System V5-Final
- [x] SEO Canonical Domain Fix (non-www)

## GO/NO-GO Tests Passed
```
✅ TEST A: /blog/{slug} → HTTP 200 + text/html (no redirect)
✅ TEST B: og:type=article, og:title=article title (not homepage)
✅ TEST C: Social bot (facebookexternalhit) → HTTP 200
✅ TEST D: og:image → HTTP 200 + image/jpeg
✅ TEST E: /api/debug/og → returns article meta tags
```

## Key Files Modified
- `/app/frontend/src/setupProxy.js` - Routes ALL /blog/* to backend
- `/app/backend/server.py` - Added direct SSR route + debug endpoint
- `/app/backend/routes/blog_seo.py` - SSR template with all meta tags

## Prioritized Backlog

### P1 - High Priority
- [ ] Populate Golden Set with validated Cloudinary URLs

### P2 - Medium Priority
- [ ] Refactor `server.py` into smaller modules

### P3 - Low Priority
- [ ] Add multi-language support for blog articles
