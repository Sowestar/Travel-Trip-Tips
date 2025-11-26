import { useEffect } from 'react';

/**
 * StructuredData Component
 * Injects JSON-LD structured data for better SEO
 */
const StructuredData = () => {
  useEffect(() => {
    // Organization Schema
    const organizationSchema = {
      "@context": "https://schema.org",
      "@type": "TravelAgency",
      "name": "Travel Trip N Tips",
      "alternateName": "TTT",
      "url": "https://www.traveltripntips.com",
      "logo": "https://www.traveltripntips.com/logo-ttt.png",
      "description": "Plateforme de génération d'itinéraires de voyage personnalisés avec intelligence artificielle. Découvrez des activités uniques adaptées à vos préférences.",
      "sameAs": [
        "https://www.facebook.com/traveltripntips",
        "https://www.instagram.com/traveltripntips",
        "https://twitter.com/traveltripntips"
      ],
      "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "Customer Service",
        "email": "contact@traveltripntips.com",
        "availableLanguage": ["French", "English", "Spanish", "German"]
      }
    };
    
    // WebSite Schema
    const websiteSchema = {
      "@context": "https://schema.org",
      "@type": "WebSite",
      "name": "Travel Trip N Tips",
      "url": "https://www.traveltripntips.com",
      "potentialAction": {
        "@type": "SearchAction",
        "target": {
          "@type": "EntryPoint",
          "urlTemplate": "https://www.traveltripntips.com/?destination={search_term_string}"
        },
        "query-input": "required name=search_term_string"
      }
    };
    
    // WebApplication Schema
    const webAppSchema = {
      "@context": "https://schema.org",
      "@type": "WebApplication",
      "name": "Travel Trip N Tips",
      "applicationCategory": "TravelApplication",
      "operatingSystem": "Web",
      "offers": {
        "@type": "Offer",
        "price": "0",
        "priceCurrency": "EUR"
      },
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": "4.8",
        "ratingCount": "1247",
        "bestRating": "5",
        "worstRating": "1"
      }
    };
    
    // Inject all schemas
    injectStructuredData('organization-schema', organizationSchema);
    injectStructuredData('website-schema', websiteSchema);
    injectStructuredData('webapp-schema', webAppSchema);
    
    // Cleanup function
    return () => {
      removeStructuredData('organization-schema');
      removeStructuredData('website-schema');
      removeStructuredData('webapp-schema');
    };
  }, []);
  
  return null;
};

/**
 * Helper function to inject structured data
 */
function injectStructuredData(id, data) {
  // Remove existing script if present
  removeStructuredData(id);
  
  // Create new script element
  const script = document.createElement('script');
  script.id = id;
  script.type = 'application/ld+json';
  script.text = JSON.stringify(data);
  document.head.appendChild(script);
}

/**
 * Helper function to remove structured data
 */
function removeStructuredData(id) {
  const existing = document.getElementById(id);
  if (existing) {
    existing.remove();
  }
}

export default StructuredData;
