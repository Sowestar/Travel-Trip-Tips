# 🔧 FICHIERS NEXT.JS À CORRIGER - BLOG SEO FIX

## Date: Mars 2026
## Urgence: P0 - Bloquant pour SEO

---

## PROBLÈME RACINE

Le blog Next.js utilise `https://traveltripntips.com` comme `metadataBase` alors qu'il devrait utiliser `https://blog.traveltripntips.com`.

**Impact:**
- Toutes les canonicals pointent vers le mauvais domaine
- Tous les hrefLang pointent vers le mauvais domaine
- Le sitemap pointe vers le mauvais domaine
- Google indexe les mauvaises URLs

---

## FICHIERS À MODIFIER

### 1. `app/layout.tsx` (ou `layout.js`) - CRITIQUE

**Chercher:**
```typescript
export const metadata = {
  metadataBase: new URL('https://traveltripntips.com'),
  // ...
}
```

**Remplacer par:**
```typescript
export const metadata: Metadata = {
  metadataBase: new URL('https://blog.traveltripntips.com'),
  title: {
    default: 'Travel Trip N Tips Blog',
    template: '%s | TTT Blog'
  },
  description: 'Travel inspiration and tips - Inspirations et conseils de voyage',
  authors: [{ name: 'TTT Community' }],
  robots: {
    index: true,
    follow: true,
  },
  alternates: {
    canonical: '/',
    languages: {
      'fr': '/fr/',
      'en': '/en/',
      'es': '/es/',
      'de': '/de/',
      'x-default': '/en/',
    },
  },
  openGraph: {
    type: 'website',
    siteName: 'Travel Trip N Tips Blog',
    locale: 'fr_FR',
    url: 'https://blog.traveltripntips.com',
  },
}
```

---

### 2. `app/[lang]/layout.tsx` - Layout par langue

```typescript
import { Metadata } from 'next'

const BLOG_BASE_URL = 'https://blog.traveltripntips.com'

export async function generateMetadata({ params }: { params: { lang: string } }): Promise<Metadata> {
  const lang = params.lang || 'fr'
  
  return {
    metadataBase: new URL(BLOG_BASE_URL),
    alternates: {
      canonical: `/${lang}/`,
      languages: {
        'fr': '/fr/',
        'en': '/en/',
        'es': '/es/',
        'de': '/de/',
        'x-default': '/en/',
      },
    },
    openGraph: {
      url: `${BLOG_BASE_URL}/${lang}/`,
    },
  }
}
```

---

### 3. `app/[lang]/blog/[slug]/page.tsx` - Page article

```typescript
import { Metadata } from 'next'

const BLOG_BASE_URL = 'https://blog.traveltripntips.com'

interface ArticlePageProps {
  params: { lang: string; slug: string }
}

export async function generateMetadata({ params }: ArticlePageProps): Promise<Metadata> {
  const { lang, slug } = params
  
  // Fetch article data
  const article = await getArticle(slug, lang)
  
  if (!article) {
    return {
      title: 'Article not found',
      robots: { index: false, follow: false },
    }
  }
  
  // URL canonique absolue et auto-référente
  const canonicalUrl = `${BLOG_BASE_URL}/${lang}/blog/${slug}`
  
  return {
    metadataBase: new URL(BLOG_BASE_URL),
    title: article.title,
    description: article.excerpt || article.description,
    authors: article.author ? [{ name: article.author }] : undefined,
    alternates: {
      // CRITIQUE: Canonical auto-référente vers blog.traveltripntips.com
      canonical: `/${lang}/blog/${slug}`,
      languages: {
        'fr': `/fr/blog/${slug}`,
        'en': `/en/blog/${slug}`,
        'es': `/es/blog/${slug}`,
        'de': `/de/blog/${slug}`,
      },
    },
    openGraph: {
      type: 'article',
      title: article.title,
      description: article.excerpt,
      url: canonicalUrl,
      images: article.image ? [{ url: article.image }] : undefined,
      publishedTime: article.publishedAt,
      modifiedTime: article.updatedAt,
      authors: article.author ? [article.author] : undefined,
    },
    twitter: {
      card: 'summary_large_image',
      title: article.title,
      description: article.excerpt,
      images: article.image ? [article.image] : undefined,
    },
  }
}
```

---

### 4. `app/sitemap.ts` - Sitemap dynamique

```typescript
import { MetadataRoute } from 'next'

const BLOG_BASE_URL = 'https://blog.traveltripntips.com'
const SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de']

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  // Fetch all published articles
  const articles = await getAllPublishedArticles()
  
  const entries: MetadataRoute.Sitemap = []
  
  // Homepage entries for each language
  for (const lang of SUPPORTED_LANGUAGES) {
    entries.push({
      url: `${BLOG_BASE_URL}/${lang}/`,
      lastModified: new Date(),
      changeFrequency: 'daily',
      priority: 1,
    })
  }
  
  // Article entries for each language
  for (const article of articles) {
    // Skip if article is not published or has no valid slug
    if (article.status !== 'published' || !article.slug) {
      continue
    }
    
    for (const lang of SUPPORTED_LANGUAGES) {
      entries.push({
        url: `${BLOG_BASE_URL}/${lang}/blog/${article.slug}`,
        lastModified: new Date(article.updatedAt || article.publishedAt),
        changeFrequency: 'weekly',
        priority: 0.8,
      })
    }
  }
  
  return entries
}

// Helper function to fetch articles
async function getAllPublishedArticles() {
  try {
    const response = await fetch(`${BLOG_BASE_URL}/api/articles?status=published&limit=1000`, {
      next: { revalidate: 3600 }, // Revalidate every hour
    })
    
    if (!response.ok) {
      console.error('Failed to fetch articles for sitemap')
      return []
    }
    
    const data = await response.json()
    return data.articles || data || []
  } catch (error) {
    console.error('Error fetching articles for sitemap:', error)
    return []
  }
}
```

---

### 5. `app/robots.ts` - Robots.txt dynamique

```typescript
import { MetadataRoute } from 'next'

const BLOG_BASE_URL = 'https://blog.traveltripntips.com'

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: '*',
        allow: [
          '/',
          '/fr/',
          '/en/',
          '/es/',
          '/de/',
          '/fr/blog/',
          '/en/blog/',
          '/es/blog/',
          '/de/blog/',
          '/blog/',
        ],
        disallow: [
          '/api/',
          '/admin/',
          '/preview/',
          '/_next/',
        ],
      },
    ],
    sitemap: `${BLOG_BASE_URL}/sitemap.xml`,
  }
}
```

---

### 6. `next.config.js` - Configuration

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  // IMPORTANT: Ne pas mettre de trailing slash pour éviter les redirections
  trailingSlash: false,
  
  // Variables d'environnement publiques
  env: {
    NEXT_PUBLIC_BLOG_URL: 'https://blog.traveltripntips.com',
    NEXT_PUBLIC_MAIN_SITE_URL: 'https://traveltripntips.com',
  },
  
  // Headers SEO
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          {
            key: 'X-Robots-Tag',
            value: 'index, follow',
          },
        ],
      },
    ]
  },
  
  // Redirections
  async redirects() {
    return [
      // Redirection /blog sans langue vers /fr/blog
      {
        source: '/blog',
        destination: '/fr/blog',
        permanent: true,
      },
      {
        source: '/blog/:slug',
        destination: '/fr/blog/:slug',
        permanent: true,
      },
    ]
  },
}

module.exports = nextConfig
```

---

## VARIABLE D'ENVIRONNEMENT À AJOUTER

Dans `.env.local` ou `.env.production`:

```env
# CRITIQUE: Définir l'URL de base correcte
NEXT_PUBLIC_BLOG_URL=https://blog.traveltripntips.com

# Optionnel: URL du site principal
NEXT_PUBLIC_MAIN_SITE_URL=https://traveltripntips.com
```

---

## CONSTANTE CENTRALISÉE

Créer un fichier `lib/constants.ts`:

```typescript
// Source de vérité unique pour les URLs
export const BLOG_BASE_URL = process.env.NEXT_PUBLIC_BLOG_URL || 'https://blog.traveltripntips.com'
export const MAIN_SITE_URL = process.env.NEXT_PUBLIC_MAIN_SITE_URL || 'https://traveltripntips.com'
export const SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de'] as const
export type SupportedLanguage = typeof SUPPORTED_LANGUAGES[number]

// Helper pour construire les URLs canoniques
export function getCanonicalUrl(path: string): string {
  return `${BLOG_BASE_URL}${path.startsWith('/') ? path : `/${path}`}`
}

export function getArticleCanonicalUrl(lang: string, slug: string): string {
  return `${BLOG_BASE_URL}/${lang}/blog/${slug}`
}
```

---

## CHECKLIST DE DÉPLOIEMENT

Après modification:

- [ ] Build le projet: `npm run build`
- [ ] Vérifier qu'aucune erreur de build
- [ ] Déployer sur Vercel/Cloudflare
- [ ] Attendre propagation (5-10 min)
- [ ] Tester:
  ```bash
  curl -s https://blog.traveltripntips.com/ | grep "canonical"
  curl -s https://blog.traveltripntips.com/sitemap.xml | head -20
  ```
- [ ] Canonical doit être `https://blog.traveltripntips.com`
- [ ] Sitemap doit pointer vers `https://blog.traveltripntips.com`

---

## APRÈS DÉPLOIEMENT

1. Aller dans Google Search Console
2. Soumettre le nouveau sitemap: `https://blog.traveltripntips.com/sitemap.xml`
3. Demander une réindexation des pages principales
4. Attendre 24-48h pour voir les changements
