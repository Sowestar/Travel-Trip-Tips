/**
 * 📊 ANALYTICS UTILITY - Event Tracking
 * 
 * Centralized analytics tracking utility.
 * Implements a no-op in development, ready for production analytics integration.
 */

/**
 * Track an analytics event
 * @param {string} eventName - Name of the event
 * @param {object} properties - Event properties
 */
export const trackEvent = (eventName, properties = {}) => {
  // Add timestamp
  const eventData = {
    ...properties,
    timestamp: new Date().toISOString()
  };

  // Development logging
  if (process.env.NODE_ENV === 'development') {
    console.log(`📊 [Analytics] ${eventName}`, eventData);
  }

  // Google Analytics 4 (if available)
  if (typeof window !== 'undefined' && window.gtag) {
    window.gtag('event', eventName, eventData);
  }

  // TODO: Implement additional analytics providers here
  // Examples: Mixpanel, Amplitude, PostHog, etc.
  
  // Future: Send to custom backend endpoint
  // await fetch('/api/analytics', { method: 'POST', body: JSON.stringify({ eventName, ...eventData }) });
};

/**
 * Track social follow click
 * @param {string} platform - Social platform (whatsapp, telegram, facebook, instagram, x)
 * @param {string} placement - UI placement (footer, menu, card)
 * @param {string} locale - Current language locale
 */
export const trackSocialFollowClick = (platform, placement, locale) => {
  trackEvent('social_follow_click', {
    platform,
    placement,
    locale,
    category: 'engagement'
  });
};

export default { trackEvent, trackSocialFollowClick };
