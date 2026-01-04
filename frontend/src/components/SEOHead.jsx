import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * SEOHead Component
 * Dynamically updates SEO meta tags based on current route
 * 
 * APP PAGES: /results, /profile, /generate → noindex
 * EDITORIAL PAGES: /blog, /conseils-exclusifs → index
 */

// Pages that should be noindex (application pages, not editorial content)
const NOINDEX_PAGES = [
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
  '/app/'
];

const SEOHead = ({ title, description, keywords, image, type = 'website', noindex = false }) => {
  const location = useLocation();
  const baseUrl = 'https://traveltripntips.com';
  const currentUrl = `${baseUrl}${location.pathname}${location.search}`;
  
  // Auto-detect noindex for app pages
  const shouldNoindex = noindex || NOINDEX_PAGES.some(page => location.pathname.startsWith(page));
  
  // Debug log
  console.log('SEOHead:', { path: location.pathname, noindex, shouldNoindex, NOINDEX_PAGES });
  
  useEffect(() => {
    // Update document title
    if (title) {
      document.title = `${title} | Travel Trip N Tips`;
    }
    
    // Update meta description
    if (description) {
      updateMetaTag('name', 'description', description);
      updateMetaTag('property', 'og:description', description);
      updateMetaTag('property', 'twitter:description', description);
    }
    
    // Update meta keywords
    if (keywords) {
      updateMetaTag('name', 'keywords', keywords);
    }
    
    // Update robots meta tag (noindex for app pages)
    if (shouldNoindex) {
      updateMetaTag('name', 'robots', 'noindex, nofollow');
    } else {
      updateMetaTag('name', 'robots', 'index, follow, max-image-preview:large');
    }
    
    // Update canonical URL
    updateOrCreateLink('canonical', currentUrl);
    
    // Update Open Graph tags
    updateMetaTag('property', 'og:title', title || document.title);
    updateMetaTag('property', 'og:url', currentUrl);
    updateMetaTag('property', 'og:type', type);
    
    if (image) {
      updateMetaTag('property', 'og:image', image);
      updateMetaTag('property', 'twitter:image', image);
    }
    
    // Update Twitter Card tags
    updateMetaTag('property', 'twitter:title', title || document.title);
    updateMetaTag('property', 'twitter:url', currentUrl);
    
  }, [title, description, keywords, image, type, currentUrl, shouldNoindex]);
  
  return null; // This component doesn't render anything
};

/**
 * Helper function to update or create meta tags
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
 * Helper function to update or create link tags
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

export default SEOHead;
