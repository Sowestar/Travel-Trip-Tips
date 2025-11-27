import React, { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import AdSenseContentValidator from './AdSenseContentValidator';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

/**
 * Generic AdSense Block Component with:
 * - Content validation (ensures sufficient content before showing ads)
 * - Lazy loading (Intersection Observer)
 * - RGPD consent check
 * - Premium user bypass
 * - Test mode with mock ads
 * - Analytics tracking (ad_viewed, ad_clicked)
 */
const AdSenseBlock = ({
  blockId,
  blockName,
  slot,
  format = 'auto',
  layoutKey = null,
  layout = null,
  className = '',
  style = {},
  fullWidthResponsive = true,
  testMode = false
}) => {
  const { t } = useTranslation();
  const adRef = useRef(null);
  const [isVisible, setIsVisible] = useState(false);
  const [hasConsent, setHasConsent] = useState(null); // null = not checked yet, true = accepted, false = refused
  const [isPremium, setIsPremium] = useState(false);
  const [adLoaded, setAdLoaded] = useState(false);
  const [isTestMode, setIsTestMode] = useState(testMode);
  const [consentAnswered, setConsentAnswered] = useState(false); // Track if user answered consent
  const trackedRef = useRef(false);

  const userSession = localStorage.getItem('user_session') || '';

  // Check consent, premium status, and test mode
  useEffect(() => {
    const checkUserStatus = async () => {
      try {
        // Get AdSense config (including test mode)
        const configResponse = await axios.get(`${API}/adsense/config`);
        setIsTestMode(configResponse.data.test_mode || testMode);

        // Check if user is premium
        if (userSession) {
          const premiumResponse = await axios.get(`${API}/premium/status/${userSession}`);
          if (premiumResponse.data.is_premium) {
            setIsPremium(true);
            setConsentAnswered(true);
            return; // Don't show ads to premium users
          }

          // Check RGPD consent
          const consentResponse = await axios.get(`${API}/adsense/consent/${userSession}`);
          if (consentResponse.data.has_consent) {
            // User has answered consent question
            setConsentAnswered(true);
            setHasConsent(consentResponse.data.consent); // true = accept, false = refuse
          } else {
            // User hasn't answered yet - wait for consent banner
            setConsentAnswered(false);
            setHasConsent(null);
          }
        } else {
          // No session yet - wait for consent banner
          setConsentAnswered(false);
          setHasConsent(null);
        }
      } catch (error) {
        console.error('Error checking user status for AdSense:', error);
        setConsentAnswered(false);
        setHasConsent(null);
      }
    };

    checkUserStatus();
  }, [userSession, testMode]);

  // Intersection Observer for lazy loading
  useEffect(() => {
    // Don't show ads if user hasn't answered consent yet OR if premium
    if (!consentAnswered || isPremium) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting && !isVisible) {
            setIsVisible(true);
          }
        });
      },
      {
        rootMargin: '200px', // Load 200px before visible
        threshold: 0.1
      }
    );

    if (adRef.current) {
      observer.observe(adRef.current);
    }

    return () => {
      if (adRef.current) {
        observer.unobserve(adRef.current);
      }
    };
  }, [consentAnswered, isPremium, isVisible]);

  // Track ad_viewed event
  useEffect(() => {
    if (isVisible && consentAnswered && !isPremium && !trackedRef.current) {
      trackAdEvent('ad_viewed');
      trackedRef.current = true;
    }
  }, [isVisible, consentAnswered, isPremium]);

  // Load AdSense ad
  useEffect(() => {
    if (!isVisible || !consentAnswered || isPremium || adLoaded || isTestMode) return;

    const loadAd = () => {
      try {
        const insElement = adRef.current?.querySelector('.adsbygoogle');
        
        if (!insElement) {
          console.error(`AdSense: <ins> element not found for ${blockName}`);
          return;
        }

        // Check if already initialized
        if (insElement.getAttribute('data-adsbygoogle-status')) {
          console.log(`⚠️ AdSense ${blockName} already initialized, skipping`);
          setAdLoaded(true);
          return;
        }

        // Check if container has dimensions
        const rect = adRef.current.getBoundingClientRect();
        if (rect.width === 0 || rect.height === 0) {
          console.error(`AdSense: Container has no dimensions for ${blockName} (width: ${rect.width}, height: ${rect.height})`);
          return;
        }

        if (window.adsbygoogle && adRef.current) {
          (window.adsbygoogle = window.adsbygoogle || []).push({});
          setAdLoaded(true);
          console.log(`✅ AdSense ${blockName} loaded successfully`);
        }
      } catch (error) {
        console.error(`AdSense loading error for ${blockName}:`, error);
      }
    };

    // Small delay to ensure DOM is ready and has dimensions
    const timer = setTimeout(loadAd, 300);
    return () => clearTimeout(timer);
  }, [isVisible, consentAnswered, isPremium, adLoaded, isTestMode, blockName]);

  const trackAdEvent = async (eventType) => {
    try {
      await axios.post(`${API}/adsense/track`, {
        user_session: userSession,
        event_type: eventType,
        block_id: blockId,
        block_name: blockName
      });
      console.log(`📊 AdSense ${eventType}: ${blockName}`);
    } catch (error) {
      console.error('Error tracking AdSense event:', error);
    }
  };

  const handleAdClick = () => {
    trackAdEvent('ad_clicked');
  };

  // Don't render for premium users
  if (isPremium) {
    return null;
  }

  // In TEST MODE, always show (even without consent) for development
  // In PRODUCTION MODE, wait for consent
  if (!isTestMode && !consentAnswered) {
    return null;
  }

  // Test mode - show mock ad
  if (isTestMode) {
    return (
      <div
        ref={adRef}
        className={`adsense-test-block ${className}`}
        style={{
          ...style,
          border: '2px dashed #4285f4',
          backgroundColor: '#f8f9fa',
          borderRadius: '8px',
          padding: '20px',
          textAlign: 'center',
          minHeight: '250px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center'
        }}
      >
        <div style={{ fontSize: '48px', marginBottom: '10px' }}>📢</div>
        <div style={{ fontWeight: 'bold', color: '#4285f4', marginBottom: '5px' }}>
          TEST MODE - {blockName}
        </div>
        <div style={{ fontSize: '12px', color: '#666' }}>
          Slot: {slot} | Format: {format}
        </div>
        <div style={{ fontSize: '12px', color: '#999', marginTop: '10px' }}>
          {hasConsent === true && 'Personalized ads (consent accepted)'}
          {hasConsent === false && 'Non-personalized ads (consent refused)'}
          {hasConsent === null && 'Waiting for consent...'}
        </div>
        <div style={{ fontSize: '12px', color: '#999' }}>
          Real ads will appear in production
        </div>
      </div>
    );
  }

  // Real AdSense ad (personalized if consent=true, non-personalized if consent=false)
  return (
    <AdSenseContentValidator minWordCount={300} minElements={5}>
      <div
        ref={adRef}
        className={`adsense-block ${className}`}
        style={{
          ...style,
          minHeight: '250px',
          display: isVisible ? 'block' : 'none'
        }}
        onClick={handleAdClick}
      >
        {isVisible && (
          <ins
            className="adsbygoogle"
            style={{
              display: 'block',
              width: '100%',
              minHeight: '250px'
            }}
            data-ad-client="ca-pub-9482993566608598"
            data-ad-slot={slot}
            data-ad-format={format}
            {...(layoutKey && { 'data-ad-layout-key': layoutKey })}
            {...(layout && { 'data-ad-layout': layout })}
            {...(fullWidthResponsive && { 'data-full-width-responsive': 'true' })}
            {...(hasConsent === false && { 'data-npa': '1' })} // Non-personalized ads when consent refused
          />
        )}
      </div>
    </AdSenseContentValidator>
  );
};

export default AdSenseBlock;
