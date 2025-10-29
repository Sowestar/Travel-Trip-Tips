import React, { useState, useRef, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { X, MessageCircle, ExternalLink } from 'lucide-react';

const FeedbackModal = ({ isOpen, onClose }) => {
  const { t } = useTranslation();
  const [isLoading, setIsLoading] = useState(true);
  const [iframeError, setIframeError] = useState(false);
  const iframeRef = useRef(null);

  // Google Form URL from environment variable
  const FEEDBACK_FORM_URL = process.env.REACT_APP_FEEDBACK_FORM_URL || 'https://forms.gle/3XiaNQ3kGbZHSEJ76';

  useEffect(() => {
    if (isOpen) {
      setIsLoading(true);
      setIframeError(false);
      
      // Track feedback opened event
      try {
        const feedbackEvents = JSON.parse(localStorage.getItem('feedback_events') || '[]');
        feedbackEvents.push({
          event: 'feedback_opened',
          timestamp: new Date().toISOString(),
          url: window.location.href
        });
        localStorage.setItem('feedback_events', JSON.stringify(feedbackEvents));
        
        // Log to console for analytics
        console.log('📊 Analytics: Feedback form opened', {
          timestamp: new Date().toISOString(),
          page: window.location.pathname
        });
      } catch (error) {
        console.log('Feedback tracking error:', error);
      }
    }
  }, [isOpen]);

  const handleIframeLoad = () => {
    setIsLoading(false);
    setIframeError(false);
  };

  const handleIframeError = () => {
    setIsLoading(false);
    setIframeError(true);
    console.log('Iframe loading error, showing fallback option');
  };

  const openInNewTab = () => {
    // Track external link click
    try {
      const feedbackEvents = JSON.parse(localStorage.getItem('feedback_events') || '[]');
      feedbackEvents.push({
        event: 'feedback_external_link',
        timestamp: new Date().toISOString(),
        url: FEEDBACK_FORM_URL
      });
      localStorage.setItem('feedback_events', JSON.stringify(feedbackEvents));
      
      console.log('📊 Analytics: Feedback opened in new tab');
    } catch (error) {
      console.log('Feedback tracking error:', error);
    }

    // Open in new tab
    window.open(FEEDBACK_FORM_URL, '_blank', 'noopener,noreferrer');
  };

  const isMobile = window.innerWidth <= 768;

  if (!isOpen) return null;

  return (
    <div className="feedback-modal-overlay">
      <div className={`feedback-modal-container ${isMobile ? 'feedback-modal-mobile' : 'feedback-modal-desktop'}`}>
        {/* Header */}
        <div className="feedback-modal-header">
          <div className="feedback-modal-title">
            <MessageCircle className="feedback-modal-icon" />
            <h2>{t('feedback_form')}</h2>
          </div>
          <button onClick={onClose} className="feedback-modal-close">
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Content */}
        <div className="feedback-modal-content">
          {isLoading && (
            <div className="feedback-loading">
              <div className="feedback-loading-spinner"></div>
              <p>Chargement du formulaire...</p>
            </div>
          )}

          {!iframeError ? (
            <iframe
              ref={iframeRef}
              src={FEEDBACK_FORM_URL}
              className="feedback-iframe"
              onLoad={handleIframeLoad}
              onError={handleIframeError}
              title={t('feedback_form')}
              sandbox="allow-scripts allow-forms allow-same-origin"
            />
          ) : (
            <div className="feedback-fallback">
              <div className="feedback-fallback-content">
                <MessageCircle className="feedback-fallback-icon" />
                <h3>Impossible de charger le formulaire</h3>
                <p>Cliquez ci-dessous pour ouvrir le formulaire dans un nouvel onglet</p>
                <button 
                  onClick={openInNewTab}
                  className="feedback-fallback-button"
                >
                  <ExternalLink className="h-4 w-4 mr-2" />
                  Ouvrir le formulaire de feedback
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="feedback-modal-footer">
          <p className="feedback-modal-note">
            💡 {t('share_feedback')}
          </p>
          <button 
            onClick={openInNewTab}
            className="feedback-external-link"
          >
            <ExternalLink className="h-4 w-4 mr-1" />
            Ouvrir dans un nouvel onglet
          </button>
        </div>
      </div>
    </div>
  );
};

export default FeedbackModal;