# Travel Trip N Tips - PRD (Product Requirements Document)

## Session Update: January 15, 2026

### Split Architecture Blog - COMPLETED ✅

**Problem Statement:**
Implement a split architecture where:
- Main React SPA stays on `https://traveltripntips.com`
- Blog moves to a separate Next.js app on `https://blog.traveltripntips.com`

**Implementation Completed:**

#### 1. Route-Level Redirects (COMPLETED ✅)
- Created `/app/frontend/src/components/BlogRedirect.jsx` with:
  - `BlogListRedirect`: `/blog` → `https://blog.traveltripntips.com/` (root, NOT /blog)
  - `BlogArticleRedirect`: `/blog/:slug` → `https://blog.traveltripntips.com/blog/:slug`
- Uses `window.location.replace()` for clean redirects

#### 2. Navigation Links Updated (COMPLETED ✅)
All blog links now point to external subdomain ROOT:
- `GlobalFooter.jsx` - Blog link: `https://blog.traveltripntips.com`
- `NavigationBar.jsx` - Blog button opens external URL in new tab
- `BlogCard.jsx` - Article click opens external URL
- `CommunityBlock.jsx` - All article links and "Discover Blog" button
- `AboutPage.jsx` - Footer blog link
- `ContactPage.jsx` - Footer blog link
- `ShareExperiencePage.jsx` - Post-submission redirect

#### 3. Landing Page Articles Section (COMPLETED ✅)
Updated `EditorialHomeBlock.jsx` and `CommunityBlock.jsx`:
- Fetch from `https://blog.traveltripntips.com/api/articles/latest?limit=6`
- **NO fallback to old local API** - only uses new external blog
- Graceful error handling with "Visit blog" CTA when API unavailable
- All article cards link to: `https://blog.traveltripntips.com/blog/{slug}`

---

## GO/NO-GO Checklist

### ✅ SPA-Side Implementation COMPLETE

| Criteria | Status | Evidence |
|----------|--------|----------|
| `/blog` redirects to blog subdomain ROOT | ✅ PASS | `window.location.replace('https://blog.traveltripntips.com')` |
| `/blog/:slug` redirects to article | ✅ PASS | `window.location.replace('https://blog.traveltripntips.com/blog/[slug]')` |
| Footer blog link correct | ✅ PASS | `href="https://blog.traveltripntips.com" target="_blank"` |
| Navigation bar blog button | ✅ PASS | Opens external URL in new tab |
| Latest articles fetches from new API | ✅ PASS | Uses `BLOG_API_URL` only, no local fallback |
| Article cards link to subdomain | ✅ PASS | `https://blog.traveltripntips.com/blog/{slug}` |
| No secrets in code | ✅ PASS | All URLs are hardcoded public endpoints |

### 🔴 Next.js Blog-Side CORS Issue

| Item | Status | Notes |
|------|--------|-------|
| `/api/articles/latest` CORS | 🔴 ERROR | Returns multiple `Access-Control-Allow-Origin` values - see `/app/CORS_FIX_INSTRUCTIONS.md` |

**Error observed:**
```
Access-Control-Allow-Origin header contains multiple values 
'https://seo-enhancer-5.preview.emergentagent.com, https://traveltripntips.com'
but only one is allowed.
```

**Fix required on Next.js blog:** Return only ONE origin dynamically based on request.

---

## Files Modified This Session

| File | Changes |
|------|---------|
| `/app/frontend/src/components/BlogRedirect.jsx` | Fixed: `/blog` → root, not `/blog` path |
| `/app/frontend/src/components/EditorialHomeBlock.jsx` | Removed local API fallback |
| `/app/frontend/src/components/CommunityBlock.jsx` | Removed local API fallback |
| `/app/CORS_FIX_INSTRUCTIONS.md` | NEW - Instructions for Next.js CORS fix |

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
