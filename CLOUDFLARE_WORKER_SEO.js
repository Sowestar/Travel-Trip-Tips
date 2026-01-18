/**
 * Cloudflare Worker - SEO HTMLRewriter for traveltripntips.com
 * 
 * Fixes multilingual SEO by rewriting HTML attributes for language routes.
 * Uses HTMLRewriter API (not regex) for reliable HTML manipulation.
 * 
 * DEPLOY: Cloudflare Dashboard > Workers & Pages > Create > Paste this code
 * ROUTE: traveltripntips.com/*
 */

// Supported languages and their configurations
const LANGUAGES = {
  'fr': { locale: 'fr_FR', path: '' },      // Default (no prefix)
  'en': { locale: 'en_US', path: '/en' },
  'es': { locale: 'es_ES', path: '/es' },
  'de': { locale: 'de_DE', path: '/de' }
};

// SEO routes that need rewriting (exact match or prefix match)
const SEO_ROUTES = [
  '/',
  '/en',
  '/es', 
  '/de',
  '/about',
  '/en/about',
  '/es/about',
  '/de/about'
];

// Base URL for canonical/hreflang
const BASE_URL = 'https://traveltripntips.com';

/**
 * Extract language from URL path
 */
function getLanguageFromPath(pathname) {
  const segments = pathname.split('/').filter(Boolean);
  const firstSegment = segments[0];
  
  if (['en', 'es', 'de'].includes(firstSegment)) {
    return firstSegment;
  }
  return 'fr'; // Default
}

/**
 * Check if path is an SEO route that needs rewriting
 */
function isSEORoute(pathname) {
  const normalizedPath = pathname.replace(/\/$/, '') || '/';
  return SEO_ROUTES.includes(normalizedPath);
}

/**
 * Build canonical URL for a given path
 */
function buildCanonicalUrl(pathname) {
  const normalizedPath = pathname.replace(/\/$/, '') || '/';
  if (normalizedPath === '/') {
    return BASE_URL + '/';
  }
  return BASE_URL + normalizedPath;
}

// ============ HTMLRewriter Handlers ============

/**
 * Rewrite <html lang="..."> attribute
 */
class HtmlLangHandler {
  constructor(lang) {
    this.lang = lang;
  }
  
  element(element) {
    element.setAttribute('lang', this.lang);
  }
}

/**
 * Rewrite <link rel="canonical" href="...">
 */
class CanonicalHandler {
  constructor(canonicalUrl) {
    this.canonicalUrl = canonicalUrl;
  }
  
  element(element) {
    if (element.getAttribute('rel') === 'canonical') {
      element.setAttribute('href', this.canonicalUrl);
    }
  }
}

/**
 * Rewrite <meta property="og:url" content="...">
 */
class OgUrlHandler {
  constructor(url) {
    this.url = url;
  }
  
  element(element) {
    if (element.getAttribute('property') === 'og:url') {
      element.setAttribute('content', this.url);
    }
  }
}

/**
 * Rewrite <meta property="og:locale" content="...">
 */
class OgLocaleHandler {
  constructor(locale) {
    this.locale = locale;
  }
  
  element(element) {
    if (element.getAttribute('property') === 'og:locale') {
      element.setAttribute('content', this.locale);
    }
  }
}

/**
 * Rewrite <meta name="twitter:url" content="...">
 */
class TwitterUrlHandler {
  constructor(url) {
    this.url = url;
  }
  
  element(element) {
    if (element.getAttribute('name') === 'twitter:url' || 
        element.getAttribute('property') === 'twitter:url') {
      element.setAttribute('content', this.url);
    }
  }
}

// ============ Main Worker ============

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const pathname = url.pathname;
    
    // Only process SEO routes
    if (!isSEORoute(pathname)) {
      return fetch(request);
    }
    
    // Fetch original response
    const response = await fetch(request);
    
    // Only rewrite HTML responses
    const contentType = response.headers.get('content-type') || '';
    if (!contentType.includes('text/html')) {
      return response;
    }
    
    // Extract language and build URLs
    const lang = getLanguageFromPath(pathname);
    const langConfig = LANGUAGES[lang];
    const canonicalUrl = buildCanonicalUrl(pathname);
    
    // Apply HTMLRewriter transformations
    const rewriter = new HTMLRewriter()
      .on('html', new HtmlLangHandler(lang))
      .on('link[rel="canonical"]', new CanonicalHandler(canonicalUrl))
      .on('meta[property="og:url"]', new OgUrlHandler(canonicalUrl))
      .on('meta[property="og:locale"]', new OgLocaleHandler(langConfig.locale))
      .on('meta[name="twitter:url"]', new TwitterUrlHandler(canonicalUrl))
      .on('meta[property="twitter:url"]', new TwitterUrlHandler(canonicalUrl));
    
    // Return transformed response
    return rewriter.transform(response);
  }
};
