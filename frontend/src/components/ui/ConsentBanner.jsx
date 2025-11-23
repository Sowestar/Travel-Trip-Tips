import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from './button';
import { Card, CardContent } from './card';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

/**
 * RGPD Consent Banner for AdSense
 * Shows on first visit, saves consent to backend
 */
const ConsentBanner = () => {
  const { t } = useTranslation();
  const [isVisible, setIsVisible] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const userSession = localStorage.getItem('user_session') || '';

  useEffect(() => {
    const checkConsent = async () => {
      try {
        // First check localStorage for quick access
        const localConsent = localStorage.getItem('adsense_consent');
        if (localConsent !== null) {
          console.log('📋 Consent found in localStorage:', localConsent);
          setIsVisible(false);
          return;
        }

        // Get or create user session
        let currentSession = userSession || localStorage.getItem('user_session');
        if (!currentSession) {
          // Generate session if not exists
          currentSession = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
          localStorage.setItem('user_session', currentSession);
          console.log('🆕 New user session created:', currentSession);
        }

        // Check backend for consent
        const response = await axios.get(`${API}/adsense/consent/${currentSession}`);
        if (response.data.has_consent) {
          // Save to localStorage for future quick access
          localStorage.setItem('adsense_consent', response.data.consent.toString());
          setIsVisible(false);
        } else {
          setIsVisible(true);
        }
      } catch (error) {
        console.error('Error checking consent:', error);
        // Only show banner if we truly don't have consent info
        const localConsent = localStorage.getItem('adsense_consent');
        if (localConsent === null) {
          setIsVisible(true);
        }
      }
    };

    checkConsent();
  }, [userSession]);

  const handleConsent = async (consent) => {
    setIsLoading(true);
    try {
      const currentSession = userSession || localStorage.getItem('user_session');
      
      if (!currentSession) {
        console.error('No user session found');
        setIsLoading(false);
        return;
      }

      await axios.post(`${API}/adsense/consent`, {
        user_session: currentSession,
        consent: consent
      });

      // Save to localStorage for quick access
      localStorage.setItem('adsense_consent', consent.toString());
      localStorage.setItem('adsense_consent_date', new Date().toISOString());
      
      console.log(consent ? '✅ AdSense consent accepted' : '❌ AdSense consent refused');
      
      // Hide banner immediately
      setIsVisible(false);
      
      // Reload page after a short delay to show/hide ads
      setTimeout(() => {
        window.location.reload();
      }, 300);
      
    } catch (error) {
      console.error('Error saving consent:', error);
      setIsLoading(false);
      // Still hide the banner even if there's an error
      setIsVisible(false);
    }
  };

  if (!isVisible) return null;

  return (
    <div className="fixed bottom-0 left-0 right-0 z-[9999] flex items-end justify-center pointer-events-none">
      {/* Overlay - semi-transparent sur tout l'écran SANS bloquer les clics */}
      <div className="fixed inset-0 bg-black/30 pointer-events-none" />

      {/* Banner - positionné en bas sans cacher le contenu au-dessus */}
      <Card className="relative w-full max-w-4xl mx-4 mb-4 shadow-2xl pointer-events-auto animate-slide-up">
        <CardContent className="p-4 sm:p-6">
          <div className="flex flex-col gap-4">
            {/* Icon and Title */}
            <div className="flex items-start gap-2 sm:gap-3">
              <div className="text-2xl sm:text-3xl">🍪</div>
              <div className="flex-1">
                <h3 className="text-base sm:text-lg font-bold mb-1 sm:mb-2">
                  {t('consent.title') || 'Gestion des cookies et données personnelles'}
                </h3>
                <p className="text-xs sm:text-sm text-gray-600 mb-2">
                  {t('consent.description') || 
                    'Nous utilisons Google AdSense pour afficher des publicités personnalisées. Ces publicités nous aident à maintenir ce service gratuit. En acceptant, vous consentez à l\'utilisation de cookies et au traitement de vos données personnelles conformément au RGPD.'}
                </p>
                <p className="text-[10px] sm:text-xs text-gray-500">
                  {t('consent.learn_more') || 
                    'Vous pouvez consulter notre politique de confidentialité et modifier vos préférences à tout moment dans les paramètres.'}
                </p>
              </div>
            </div>

            {/* Buttons */}
            <div className="flex flex-col sm:flex-row gap-2 sm:gap-3">
              <Button
                onClick={() => handleConsent(true)}
                disabled={isLoading}
                className="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-sm py-2"
              >
                {isLoading ? (
                  <span className="flex items-center justify-center gap-2">
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    {t('consent.processing') || 'Traitement...'}
                  </span>
                ) : (
                  t('consent.accept') || '✓ Accepter et continuer'
                )}
              </Button>
              
              <Button
                onClick={() => handleConsent(false)}
                disabled={isLoading}
                variant="outline"
                className="flex-1 border-gray-300 text-sm py-2"
              >
                {t('consent.refuse') || '✗ Refuser'}
              </Button>
            </div>

            {/* Additional info - masqué sur mobile */}
            <div className="hidden sm:block text-xs text-gray-500 text-center pt-2 border-t">
              {t('consent.premium_info') || 
                '💡 Les utilisateurs Premium ne voient aucune publicité'}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default ConsentBanner;
