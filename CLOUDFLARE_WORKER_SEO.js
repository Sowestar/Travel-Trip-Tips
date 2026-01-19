/**
 * Cloudflare Worker - SEO HTMLRewriter for traveltripntips.com
 * 
 * CRITICAL: This Worker fixes the fundamental SPA SEO problem where
 * all routes return the same static HTML (index.html).
 * 
 * Without this Worker, Google sees:
 * - /en with canonical="/" and lang="fr" → WRONG
 * - /es with canonical="/" and lang="fr" → WRONG
 * 
 * With this Worker, Google sees:
 * - /en with canonical="/en" and lang="en" → CORRECT
 * - /es with canonical="/es" and lang="es" → CORRECT
 * 
 * DEPLOY: Cloudflare Dashboard > Workers & Pages
 * ROUTES (targeted, not /*):
 *   - traveltripntips.com/
 *   - traveltripntips.com/en*
 *   - traveltripntips.com/es*
 *   - traveltripntips.com/de*
 *   - traveltripntips.com/about*
 */

const BASE_URL = 'https://traveltripntips.com';

// Language configurations
const LANGUAGES = {
  'fr': { 
    locale: 'fr_FR', 
    title: 'Travel Trip N Tips - Votre guide de voyage personnalisé',
    description: 'Découvrez des activités de voyage personnalisées adaptées à vos envies.'
  },
  'en': { 
    locale: 'en_US', 
    title: 'Travel Trip N Tips - Your Personalized Travel Guide',
    description: 'Discover personalized travel activities tailored to your desires.'
  },
  'es': { 
    locale: 'es_ES', 
    title: 'Travel Trip N Tips - Tu guía de viaje personalizada',
    description: 'Descubre actividades de viaje personalizadas adaptadas a tus deseos.'
  },
  'de': { 
    locale: 'de_DE', 
    title: 'Travel Trip N Tips - Ihr personalisierter Reiseführer',
    description: 'Entdecken Sie personalisierte Reiseaktivitäten nach Ihren Wünschen.'
  }
};

// Routes that need SEO rewriting
const SEO_ROUTES = ['/', '/en', '/es', '/de', '/about', '/en/about', '/es/about', '/de/about'];

/**
 * Extract language from URL path
 */
function getLanguageFromPath(pathname) {
  const segments = pathname.split('/').filter(Boolean);
  if (['en', 'es', 'de'].includes(segments[0])) {
    return segments[0];
  }
  return 'fr';
}

/**
 * Check if path needs SEO rewriting
 */
function isSEORoute(pathname) {
  const normalized = pathname.replace(/\/$/, '') || '/';
  return SEO_ROUTES.some(route => normalized === route || normalized.startsWith(route + '/'));
}

/**
 * Build canonical URL
 */
function buildCanonicalUrl(pathname) {
  const normalized = pathname.replace(/\/$/, '') || '/';
  return normalized === '/' ? BASE_URL + '/' : BASE_URL + normalized;
}

// ============ HTMLRewriter Handlers ============

class HtmlLangHandler {
  constructor(lang) { this.lang = lang; }
  element(element) { element.setAttribute('lang', this.lang); }
}

class TitleHandler {
  constructor(title) { this.title = title; }
  text(text) {
    if (text.text.trim()) {
      text.replace(this.title);
    }
  }
}

class CanonicalHandler {
  constructor(url) { this.url = url; }
  element(element) {
    if (element.getAttribute('rel') === 'canonical') {
      element.setAttribute('href', this.url);
    }
  }
}

class MetaPropertyHandler {
  constructor(property, content) {
    this.property = property;
    this.content = content;
  }
  element(element) {
    if (element.getAttribute('property') === this.property) {
      element.setAttribute('content', this.content);
    }
  }
}

class MetaNameHandler {
  constructor(name, content) {
    this.name = name;
    this.content = content;
  }
  element(element) {
    if (element.getAttribute('name') === this.name) {
      element.setAttribute('content', this.content);
    }
  }
}

// ============ Main Worker ============

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const pathname = url.pathname;
    
    // Skip non-SEO routes (let them pass through unchanged)
    if (!isSEORoute(pathname)) {
      return fetch(request);
    }
    
    // Fetch original response from origin
    const response = await fetch(request);
    
    // Only rewrite HTML responses
    const contentType = response.headers.get('content-type') || '';
    if (!contentType.includes('text/html')) {
      return response;
    }
    
    // Get language config
    const lang = getLanguageFromPath(pathname);
    const config = LANGUAGES[lang];
    const canonicalUrl = buildCanonicalUrl(pathname);
    
    // Apply all HTMLRewriter transformations
    const rewriter = new HTMLRewriter()
      // <html lang="...">
      .on('html', new HtmlLangHandler(lang))
      // <title>...</title>
      .on('title', new TitleHandler(config.title))
      // <link rel="canonical" href="...">
      .on('link[rel="canonical"]', new CanonicalHandler(canonicalUrl))
      // <meta property="og:url">
      .on('meta[property="og:url"]', new MetaPropertyHandler('og:url', canonicalUrl))
      // <meta property="og:title">
      .on('meta[property="og:title"]', new MetaPropertyHandler('og:title', config.title))
      // <meta property="og:description">
      .on('meta[property="og:description"]', new MetaPropertyHandler('og:description', config.description))
      // <meta property="og:locale">
      .on('meta[property="og:locale"]', new MetaPropertyHandler('og:locale', config.locale))
      // <meta name="twitter:url">
      .on('meta[name="twitter:url"]', new MetaNameHandler('twitter:url', canonicalUrl))
      // <meta name="twitter:title">
      .on('meta[name="twitter:title"]', new MetaNameHandler('twitter:title', config.title))
      // <meta name="twitter:description">
      .on('meta[name="twitter:description"]', new MetaNameHandler('twitter:description', config.description));
    
    return rewriter.transform(response);
  }
};
