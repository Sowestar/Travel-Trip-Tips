import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { X, Sparkles, Zap, Shield, Brain, Clock, Star } from 'lucide-react';
import useTheme from '../../hooks/useTheme';

const OptimizedPremiumModal = ({ 
  isOpen, 
  onClose, 
  onUpgrade, 
  userSession,
  userStatus = { ttt_balance: 0, is_premium: false }
}) => {
  const { t, i18n } = useTranslation();
  const { theme, isDark } = useTheme();
  const [isLanguageSupported, setIsLanguageSupported] = useState(true);
  const [detectedLanguage, setDetectedLanguage] = useState('fr');

  // Language detection and fallback
  useEffect(() => {
    const currentLang = i18n.language || 'fr';
    const supportedLanguages = ['fr', 'en', 'es', 'de'];
    
    setDetectedLanguage(currentLang);
    setIsLanguageSupported(supportedLanguages.includes(currentLang));
    
    // If language not supported, fallback to English
    if (!supportedLanguages.includes(currentLang)) {
      console.log(`Language ${currentLang} not supported, falling back to English`);
      i18n.changeLanguage('en');
    }
  }, [i18n.language]);

  // Block background interactions when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
      document.body.style.pointerEvents = 'auto';
      
      // Add class to body for higher z-index management
      document.body.classList.add('modal-open');
    } else {
      document.body.style.overflow = 'unset';
      document.body.style.pointerEvents = 'auto';
      document.body.classList.remove('modal-open');
    }

    return () => {
      document.body.style.overflow = 'unset';
      document.body.style.pointerEvents = 'auto';
      document.body.classList.remove('modal-open');
    };
  }, [isOpen]);

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  const handleUpgradeClick = async (type) => {
    try {
      console.log(`🎯 Premium upgrade clicked: ${type}`);
      await onUpgrade(type);
    } catch (error) {
      console.error('❌ Error during premium upgrade:', error);
      alert(`Erreur lors de l'abonnement Premium: ${error.message}`);
    }
  };

  const premiumFeatures = [
    {
      icon: <Zap className="h-5 w-5" />,
      text: t('premium_feature_unlimited')
    },
    {
      icon: <Clock className="h-5 w-5" />,
      text: t('premium_feature_itineraries')
    },
    {
      icon: <Shield className="h-5 w-5" />,
      text: t('premium_feature_no_ads')
    },
    {
      icon: <Brain className="h-5 w-5" />,
      text: t('premium_feature_smart')
    }
  ];

  if (!isOpen) return null;

  return (
    <div className="optimized-premium-modal-overlay" onClick={handleBackdropClick}>
      <div className={`optimized-premium-modal-container ${isDark ? 'dark-theme' : 'light-theme'}`}>
        
        {/* Language Fallback Notice */}
        {!isLanguageSupported && (
          <div className="language-fallback-notice">
            <small>Interface not yet available in your language — displayed in English.</small>
          </div>
        )}

        {/* Close Button */}
        <button 
          className="premium-modal-close-btn"
          onClick={onClose}
          aria-label={t('close_btn')}
        >
          <X className="h-6 w-6" />
        </button>

        {/* Header Section */}
        <div className="premium-modal-header">
          <div className="premium-modal-title">
            <Sparkles className="premium-title-icon" />
            <h1>{t('become_premium_member')}</h1>
          </div>
          <p className="premium-modal-subtitle">
            {t('premium_subtitle')}
          </p>
        </div>

        {/* Features List */}
        <div className="premium-features-section">
          {premiumFeatures.map((feature, index) => (
            <div key={index} className="premium-feature-item">
              <div className="premium-feature-icon">
                {feature.icon}
              </div>
              <span className="premium-feature-text">
                {feature.text}
              </span>
            </div>
          ))}
        </div>

        {/* TTT Credits Section */}
        <div className="ttt-credits-section">
          <div className="ttt-credits-info">
            <Star className="h-4 w-4 ttt-credits-icon" />
            <p>{t('ttt_credits_section')}</p>
          </div>
          
          {userStatus.ttt_balance > 0 && (
            <div className="ttt-balance-display">
              <small>
                {t('ttt_credits_remaining', { count: userStatus.ttt_balance })}
              </small>
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="premium-action-buttons">
          <button 
            className="premium-upgrade-btn primary"
            onClick={() => handleUpgradeClick('monthly')}
          >
            <Sparkles className="h-4 w-4 mr-2" />
            {t('upgrade_to_premium_btn')}
          </button>
          
          <button 
            className="premium-upgrade-btn secondary"
            onClick={() => handleUpgradeClick('ttt')}
          >
            {t('buy_ttt_credits_btn')}
          </button>
        </div>

        {/* Footer */}
        <div className="premium-modal-footer">
          <button 
            className="premium-close-text-btn"
            onClick={onClose}
          >
            {t('close_btn')}
          </button>
        </div>
      </div>
    </div>
  );
};

export default OptimizedPremiumModal;