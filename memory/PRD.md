# Travel Trip N Tips - PRD (Product Requirements Document)

## Session Update: January 15, 2026

### Split Architecture Implementation (COMPLETED ✅)

**Problem Statement:**
Implement a split architecture where:
- Main React SPA stays on `https://traveltripntips.com`
- Blog moves to a separate Next.js app on `https://blog.traveltripntips.com`

**Implementation:**

#### 1. Route-Level Redirects (COMPLETED ✅)
- Created `/app/frontend/src/components/BlogRedirect.jsx` with:
  - `BlogListRedirect` component for `/blog` → `https://blog.traveltripntips.com/blog`
  - `BlogArticleRedirect` component for `/blog/:slug` → `https://blog.traveltripntips.com/blog/:slug`
  - `getBlogUrl(slug?)` utility function for external links
  - `BLOG_API_URL` constant for the latest articles API
- Uses `window.location.replace()` for clean redirects

#### 2. Navigation Links Updated (COMPLETED ✅)
All blog links now point to external subdomain:
- `GlobalFooter.jsx` - Blog link opens in new tab
- `NavigationBar.jsx` - Blog button opens external URL
- `BlogCard.jsx` - Article click opens external URL
- `CommunityBlock.jsx` - All article links and "Discover Blog" button
- `AboutPage.jsx` - Footer blog link
- `ContactPage.jsx` - Footer blog link
- `ShareExperiencePage.jsx` - Post-submission redirect

#### 3. Landing Page Articles Section (COMPLETED ✅)
Updated `EditorialHomeBlock.jsx`:
- Primary: Fetches from `https://blog.traveltripntips.com/api/articles/latest?limit=6`
- Fallback: Falls back to local API if external unavailable
- Graceful loading states and error handling
- All article cards link to external blog subdomain

---

## GO/NO-GO Checklist

### ✅ GO Criteria Met

| Criteria | Status | Evidence |
|----------|--------|----------|
| `/blog` redirects to blog subdomain | ✅ PASS | Tested: `https://seo-enhancer-5.preview.emergentagent.com/blog` → `https://blog.traveltripntips.com/blog` |
| `/blog/:slug` redirects correctly | ✅ PASS | Tested: `/blog/test-article-slug` → `https://blog.traveltripntips.com/blog/test-article-slug` |
| Footer blog link correct | ✅ PASS | `href="https://blog.traveltripntips.com/blog" target="_blank"` |
| Navigation bar blog opens external | ✅ PASS | Uses `window.open(getBlogUrl(), '_blank')` |
| Latest articles section with fallback | ✅ PASS | Tries external API first, falls back to local |
| No secrets in code | ✅ PASS | All URLs are hardcoded public endpoints |

### 🟡 Pending (External Dependencies)

| Item | Status | Notes |
|------|--------|-------|
| External API CORS | 🟡 PENDING | `GET https://blog.traveltripntips.com/api/articles/latest` returns 404 (endpoint not configured yet) |
| Blog content | 🟡 PENDING | Next.js blog needs content to display |

---

## Files Modified This Session

| File | Changes |
|------|---------|
| `/app/frontend/src/components/BlogRedirect.jsx` | NEW - Redirect components and utilities |
| `/app/frontend/src/components/EditorialHomeBlock.jsx` | Updated to fetch from external API with fallback |
| `/app/frontend/src/components/GlobalFooter.jsx` | Blog link now external |
| `/app/frontend/src/components/NavigationBar.jsx` | Blog button opens external URL |
| `/app/frontend/src/components/BlogCard.jsx` | Article click opens external URL |
| `/app/frontend/src/components/CommunityBlock.jsx` | All blog links external |
| `/app/frontend/src/pages/AboutPage.jsx` | Footer blog link external |
| `/app/frontend/src/pages/ContactPage.jsx` | Footer blog link external |
| `/app/frontend/src/pages/ShareExperiencePage.jsx` | Post-submission redirect to external |
| `/app/frontend/src/App.js` | Routes use redirect components |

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
