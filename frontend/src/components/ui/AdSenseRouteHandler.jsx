import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * AdSense Route Handler
 * 
 * Ce composant gère le rechargement des annonces AdSense lors des changements de route
 * dans une Single Page Application (SPA) React.
 * 
 * Google AdSense nécessite que (adsbygoogle = window.adsbygoogle || []).push({})
 * soit appelé à chaque changement de page pour recharger les annonces.
 * 
 * IMPORTANT: Ce composant est CRITIQUE pour la validation AdSense sur les SPA.
 * Sans lui, les annonces ne s'afficheront pas correctement lors de la navigation.
 */
const AdSenseRouteHandler = () => {
  const location = useLocation();

  useEffect(() => {
    // Attendre que la page soit complètement chargée
    const timer = setTimeout(() => {
      try {
        // Recharger les annonces AdSense pour la nouvelle route
        if (window.adsbygoogle && window.adsbygoogle.loaded) {
          // Push pour recharger les annonces existantes
          (window.adsbygoogle = window.adsbygoogle || []).push({});
          console.log(`📢 AdSense: Annonces rechargées pour la route ${location.pathname}`);
        }
      } catch (error) {
        console.error('Erreur lors du rechargement AdSense:', error);
      }
    }, 500); // Délai pour s'assurer que le DOM est prêt

    return () => clearTimeout(timer);
  }, [location.pathname]); // Se déclenche à chaque changement de route

  // Ce composant ne rend rien
  return null;
};

export default AdSenseRouteHandler;
