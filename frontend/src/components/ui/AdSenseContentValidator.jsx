import React, { useEffect, useState } from 'react';

/**
 * AdSense Content Validator
 * 
 * This component ensures Google AdSense ads are only displayed on pages
 * with sufficient publisher content, preventing the policy violation:
 * "Annonces Google diffusées sur des pages ou écrans sans contenu d'éditeur"
 * 
 * Validation criteria:
 * - Minimum word count (300 words)
 * - Sufficient visible content elements
 * - Page is fully loaded
 * - Not on error pages (404, 500, etc.)
 */
const AdSenseContentValidator = ({ children, minWordCount = 300, minElements = 5 }) => {
  const [hasEnoughContent, setHasEnoughContent] = useState(false);
  const [isChecking, setIsChecking] = useState(true);

  useEffect(() => {
    const validatePageContent = () => {
      try {
        // 1. Check if we're on an error page
        const isErrorPage = 
          document.title.toLowerCase().includes('404') ||
          document.title.toLowerCase().includes('error') ||
          document.title.toLowerCase().includes('not found') ||
          window.location.pathname === '/404' ||
          window.location.pathname === '/error';

        if (isErrorPage) {
          console.log('❌ AdSense: Error page detected - ads will not be shown');
          setHasEnoughContent(false);
          setIsChecking(false);
          return;
        }

        // 2. Check word count in main content areas
        const contentSelectors = [
          'main',
          'article',
          '[role="main"]',
          '.content',
          '.main-content',
          '#content',
          'body'
        ];

        let textContent = '';
        for (const selector of contentSelectors) {
          const element = document.querySelector(selector);
          if (element) {
            textContent = element.innerText || element.textContent;
            break;
          }
        }

        // Clean text and count words
        const cleanedText = textContent
          .replace(/\s+/g, ' ')
          .replace(/[^\w\s]/gi, ' ')
          .trim();
        
        const wordCount = cleanedText.split(' ').filter(word => word.length > 0).length;

        // 3. Check number of content elements
        const contentElements = document.querySelectorAll(
          'p, h1, h2, h3, h4, h5, h6, article, section, div[class*="content"]'
        );
        const elementCount = contentElements.length;

        // 4. Validate against criteria
        const hasMinWords = wordCount >= minWordCount;
        const hasMinElements = elementCount >= minElements;
        const pageLoaded = document.readyState === 'complete';

        const isValid = hasMinWords && hasMinElements && pageLoaded;

        if (isValid) {
          console.log(`✅ AdSense: Page has sufficient content (${wordCount} words, ${elementCount} elements)`);
        } else {
          console.log(`❌ AdSense: Insufficient content detected:
            - Word count: ${wordCount}/${minWordCount} ${hasMinWords ? '✅' : '❌'}
            - Elements: ${elementCount}/${minElements} ${hasMinElements ? '✅' : '❌'}
            - Page loaded: ${pageLoaded ? '✅' : '❌'}`);
        }

        setHasEnoughContent(isValid);
        setIsChecking(false);

      } catch (error) {
        console.error('AdSense validation error:', error);
        setHasEnoughContent(false);
        setIsChecking(false);
      }
    };

    // Initial check after a short delay to ensure DOM is ready
    const initialTimer = setTimeout(validatePageContent, 500);

    // Re-check when page loads completely
    if (document.readyState !== 'complete') {
      window.addEventListener('load', validatePageContent);
    } else {
      validatePageContent();
    }

    // Re-check on route changes (for SPA)
    const observer = new MutationObserver((mutations) => {
      // Only re-validate if significant DOM changes occurred
      if (mutations.length > 10) {
        validatePageContent();
      }
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: false
    });

    return () => {
      clearTimeout(initialTimer);
      window.removeEventListener('load', validatePageContent);
      observer.disconnect();
    };
  }, [minWordCount, minElements]);

  // Don't render ads while checking or if insufficient content
  if (isChecking) {
    return null; // Return nothing while checking
  }

  if (!hasEnoughContent) {
    // Optionally log for debugging
    if (process.env.NODE_ENV === 'development') {
      return (
        <div style={{ 
          padding: '10px', 
          background: '#fff3cd', 
          border: '1px solid #ffc107',
          borderRadius: '4px',
          fontSize: '12px',
          color: '#856404'
        }}>
          ⚠️ AdSense: Insufficient content on this page (hidden in production)
        </div>
      );
    }
    return null; // Don't show ads if insufficient content
  }

  // Content is sufficient - render ads
  return <>{children}</>;
};

export default AdSenseContentValidator;
