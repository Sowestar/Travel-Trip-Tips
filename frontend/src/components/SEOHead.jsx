import { useEffect, useMemo } from 'react';
import { useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

/**
 * SEOHead Component - Multi-language SEO with hreflang support
 * 
 * INDEXABLE PAGES:
 * - / (homepage - all languages)
 * - /fr, /en, /es, /de (language homepages)
 * - /about, /:lang/about (about page)
 * - /legal, /terms, /privacy (legal pages)
 * 
 * NOINDEX PAGES (app routes):
 * - /results, /profile, /activity/*, /conseils-exclusifs, /contact, etc.
 */

const SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de'];
const DEFAULT_LANGUAGE = 'fr';
const BASE_URL = 'https://traveltripntips.com';

// Pages that should be indexed (SEO pages)
const INDEXABLE_PATHS = [
  '/',
  '/about',
  '/legal',
  '/terms',
  '/privacy'
];

// Pages that should NEVER be indexed (app/dynamic pages)
const NOINDEX_PATHS = [
  '/results',
  '/profile',
  '/generate',
  '/activity/',
  '/share-experience',
  '/premium',
  '/payment-success',
  '/payment-cancelled',
  '/conseils-exclusifs',
  '/contact',
  '/app/',
  '/blog' // Blog redirects to external subdomain
];

/**
 * Extract language from URL path
 * @param {string} pathname - Current pathname
 * @returns {{ lang: string, basePath: string }}
 */
export function extractLanguageFromPath(pathname) {
  const segments = pathname.split('/').filter(Boolean);
  const firstSegment = segments[0];
  
  if (SUPPORTED_LANGUAGES.includes(firstSegment)) {
    return {
      lang: firstSegment,
      basePath: '/' + segments.slice(1).join('/') || '/'
    };
  }
  
  return {
    lang: DEFAULT_LANGUAGE,
    basePath: pathname
  };
}

/**
 * Check if a path should be indexed
 */
function shouldIndex(pathname) {
  const { basePath } = extractLanguageFromPath(pathname);
  
  // Check if it's an app route (noindex)
  if (NOINDEX_PATHS.some(noindexPath => basePath.startsWith(noindexPath))) {
    return false;
  }
  
  // Check if it's an indexable path
  return INDEXABLE_PATHS.some(indexPath => 
    basePath === indexPath || basePath === indexPath + '/'
  );
}

/**
 * Generate hreflang URLs for a given base path
 */
function generateHreflangUrls(basePath) {
  const urls = {};
  
  SUPPORTED_LANGUAGES.forEach(lang => {
    if (lang === DEFAULT_LANGUAGE) {
      // Default language can be at root or /fr
      urls[lang] = basePath === '/' ? `${BASE_URL}/` : `${BASE_URL}${basePath}`;
    } else {
      urls[lang] = basePath === '/' 
        ? `${BASE_URL}/${lang}` 
        : `${BASE_URL}/${lang}${basePath}`;
    }
  });
  
  // x-default points to the root (default language)
  urls['x-default'] = basePath === '/' ? `${BASE_URL}/` : `${BASE_URL}${basePath}`;
  
  return urls;
}

const SEOHead = ({ 
  title, 
  description, 
  keywords, 
  image, 
  type = 'website', 
  noindex = false,
  article = null // For article-specific meta tags
}) => {
  const location = useLocation();
  const { i18n } = useTranslation();
  const { lang, basePath } = extractLanguageFromPath(location.pathname);
  
  // Determine if this page should be indexed
  const shouldBeIndexed = useMemo(() => {
    if (noindex) return false;
    return shouldIndex(location.pathname);
  }, [location.pathname, noindex]);
  
  // Generate canonical URL (always same language)
  const canonicalUrl = useMemo(() => {
    if (lang === DEFAULT_LANGUAGE) {
      return `${BASE_URL}${basePath}`;
    }
    return `${BASE_URL}/${lang}${basePath === '/' ? '' : basePath}`;
  }, [lang, basePath]);
  
  // Generate hreflang URLs
  const hreflangUrls = useMemo(() => {
    if (!shouldBeIndexed) return null;
    return generateHreflangUrls(basePath);
  }, [basePath, shouldBeIndexed]);
  
  useEffect(() => {
    // Sync i18n language with URL
    if (i18n.language !== lang) {
      i18n.changeLanguage(lang);
    }
  }, [lang, i18n]);
  
  useEffect(() => {
    // Update document title
    const fullTitle = title ? `${title} | Travel Trip N Tips` : 'Travel Trip N Tips';
    document.title = fullTitle;
    
    // Update meta description
    if (description) {
      updateMetaTag('name', 'description', description);
      updateMetaTag('property', 'og:description', description);
      updateMetaTag('name', 'twitter:description', description);
    }
    
    // Update meta keywords
    if (keywords) {
      updateMetaTag('name', 'keywords', keywords);
    }
    
    // Update robots meta tag
    const robotsContent = shouldBeIndexed 
      ? 'index, follow, max-image-preview:large' 
      : 'noindex, follow';
    updateMetaTag('name', 'robots', robotsContent);
    
    // Update canonical URL
    updateOrCreateLink('canonical', canonicalUrl);
    
    // Update hreflang tags (only for indexable pages)
    updateHreflangTags(hreflangUrls);
    
    // Update Open Graph tags
    updateMetaTag('property', 'og:title', fullTitle);
    updateMetaTag('property', 'og:url', canonicalUrl);
    updateMetaTag('property', 'og:type', type);
    updateMetaTag('property', 'og:site_name', 'Travel Trip N Tips');
    updateMetaTag('property', 'og:locale', getOgLocale(lang));
    
    // Add alternate locales for OG
    SUPPORTED_LANGUAGES.filter(l => l !== lang).forEach(altLang => {
      updateMetaTag('property', `og:locale:alternate`, getOgLocale(altLang));
    });
    
    if (image) {
      updateMetaTag('property', 'og:image', image);
      updateMetaTag('name', 'twitter:image', image);
    }
    
    // Update Twitter Card tags
    updateMetaTag('name', 'twitter:card', 'summary_large_image');
    updateMetaTag('name', 'twitter:title', fullTitle);
    updateMetaTag('name', 'twitter:url', canonicalUrl);
    
    // Update HTML lang attribute
    document.documentElement.setAttribute('lang', lang);
    
  }, [title, description, keywords, image, type, canonicalUrl, shouldBeIndexed, hreflangUrls, lang]);
  
  return null;
};

/**
 * Get OG locale format from language code
 */
function getOgLocale(lang) {
  const localeMap = {
    'fr': 'fr_FR',
    'en': 'en_US',
    'es': 'es_ES',
    'de': 'de_DE'
  };
  return localeMap[lang] || 'fr_FR';
}

/**
 * Update or create meta tags
 */
function updateMetaTag(attribute, attributeValue, content) {
  let element = document.querySelector(`meta[${attribute}="${attributeValue}"]`);
  
  if (!element) {
    element = document.createElement('meta');
    element.setAttribute(attribute, attributeValue);
    document.head.appendChild(element);
  }
  
  element.setAttribute('content', content);
}

/**
 * Update or create link tags
 */
function updateOrCreateLink(rel, href) {
  let element = document.querySelector(`link[rel="${rel}"]`);
  
  if (!element) {
    element = document.createElement('link');
    element.setAttribute('rel', rel);
    document.head.appendChild(element);
  }
  
  element.setAttribute('href', href);
}

/**
 * Update hreflang link tags
 */
function updateHreflangTags(hreflangUrls) {
  // Remove existing hreflang tags
  document.querySelectorAll('link[rel="alternate"][hreflang]').forEach(el => el.remove());
  
  if (!hreflangUrls) return;
  
  // Add new hreflang tags
  Object.entries(hreflangUrls).forEach(([lang, url]) => {
    const link = document.createElement('link');
    link.setAttribute('rel', 'alternate');
    link.setAttribute('hreflang', lang);
    link.setAttribute('href', url);
    document.head.appendChild(link);
  });
}

export default SEOHead;
export { SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE, BASE_URL, shouldIndex, extractLanguageFromPath };
