import { useEffect } from 'react';

/**
 * Global AdSense Script Loader
 * Loads the AdSense script once for the entire app
 */
const AdSenseScript = () => {
  useEffect(() => {
    // Check if script already loaded
    if (document.querySelector('script[src*="adsbygoogle.js"]')) {
      console.log('✅ AdSense script already loaded');
      return;
    }

    const loadAdSenseScript = () => {
      const script = document.createElement('script');
      script.async = true;
      script.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9482993566608598';
      script.crossOrigin = 'anonymous';
      
      script.onload = () => {
        console.log('✅ AdSense script loaded successfully');
      };
      
      script.onerror = () => {
        console.error('❌ Failed to load AdSense script');
      };

      document.head.appendChild(script);
    };

    // Load script after a short delay to not block initial render
    const timer = setTimeout(loadAdSenseScript, 1000);
    
    return () => clearTimeout(timer);
  }, []);

  return null; // This component doesn't render anything
};

export default AdSenseScript;
