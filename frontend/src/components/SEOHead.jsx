import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * SEOHead Component
 * Dynamically updates SEO meta tags based on current route
 */
const SEOHead = ({ title, description, keywords, image, type = 'website' }) => {
  const location = useLocation();
  const baseUrl = 'https://www.traveltripntips.com';
  const currentUrl = `${baseUrl}${location.pathname}${location.search}`;
  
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
    
  }, [title, description, keywords, image, type, currentUrl]);
  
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
