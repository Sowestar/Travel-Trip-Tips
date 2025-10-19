import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import useTheme from '../../hooks/useTheme';

const EnhancedPremiumFilter = ({ 
  userSession, 
  onOpenPremium, 
  onOpenTTTShop, 
  onOpenAdvancedSearch,
  userStatus = { is_premium: false, ttt_balance: 0, can_search: true }
}) => {
  const { t } = useTranslation();
  const { theme } = useTheme();
  const [showAnimation, setShowAnimation] = useState(false);
  const [lockAnimation, setLockAnimation] = useState(false);

  // Animation d'apparition au montage
  useEffect(() => {
    const timer = setTimeout(() => {
      setShowAnimation(true);
    }, 300);
    return () => clearTimeout(timer);
  }, []);

  // Animation verrou quand TTT épuisés
  useEffect(() => {
    if (!userStatus.can_search && !userStatus.is_premium) {
      setLockAnimation(true);
      const timer = setTimeout(() => setLockAnimation(false), 600);
      return () => clearTimeout(timer);
    }
  }, [userStatus.can_search, userStatus.is_premium]);

  const handlePremiumClick = () => {
    if (userStatus.is_premium) {
      // Utilisateur Premium - ouvrir les filtres avancés
      // TODO: Implémenter l'ouverture des filtres Premium
      console.log('🔓 Opening Premium Advanced Filters');
    } else if (userStatus.can_search) {
      // Utilisateur avec TTT - proposer upgrade Premium
      onOpenPremium();
    } else {
      // TTT épuisés - shake animation + proposer options
      const element = document.querySelector('.premium-filter-block');
      if (element) {
        element.classList.add('shake-animation');
        setTimeout(() => {
          element.classList.remove('shake-animation');
        }, 1000);
      }
    }
  };

  const isPremiumUser = userStatus.is_premium;
  const hasNoTTT = !userStatus.can_search && !userStatus.is_premium;

  return (
    <div className={`premium-filter-container ${showAnimation ? 'fade-slide-in' : ''}`}>
      {/* Bloc Premium Filter Principal */}
      <div 
        className={`premium-filter-block ${hasNoTTT ? 'disabled' : ''} ${showAnimation ? 'premium-halo-animation' : ''}`}
        onClick={handlePremiumClick}
      >
        <div className="premium-filter-content">
          <div className="premium-filter-icon">
            {isPremiumUser ? '🔓' : '✨'}
          </div>
          
          <div className="premium-filter-text">
            <div className="premium-filter-title">
              {t('advanced_search_premium')}
            </div>
            <div className="premium-filter-description">
              {t('personalized_off_beaten_path')}
            </div>
          </div>

          {hasNoTTT && (
            <div className={`premium-lock-overlay ${lockAnimation ? 'lock-animation' : ''}`}>
              🔒
            </div>
          )}
        </div>
      </div>

      {/* Message TTT Épuisés */}
      {hasNoTTT && (
        <div className="ttt-exhausted-message">
          <div className="ttt-exhausted-title">
            {t('no_ttt_available')}
          </div>
          <div className="ttt-exhausted-description">
            {t('upgrade_premium_unlimited_access')}
          </div>
          
          <div className="ttt-action-buttons">
            <button 
              className="ttt-action-button premium-shine"
              onClick={onOpenPremium}
            >
              {t('upgrade_premium_monthly')}
            </button>
            
            <button 
              className="ttt-action-button secondary"
              onClick={onOpenTTTShop}
            >
              {t('buy_additional_ttt')}
            </button>
          </div>
          
          <div className="ttt-exhausted-description" style={{ marginTop: '12px', fontSize: '12px' }}>
            💡 {t('free_filter_available')}
          </div>
        </div>
      )}

      {/* Indicateur Premium Status */}
      {isPremiumUser && (
        <div className="premium-status-indicator fade-slide-in" style={{ 
          background: 'var(--premium-gradient)', 
          color: 'white', 
          padding: '8px 16px', 
          borderRadius: '20px', 
          fontSize: '12px', 
          fontWeight: '600',
          textAlign: 'center',
          marginTop: '8px'
        }}>
          👑 {t('premium_user')} - {t('unlimited_access')}
        </div>
      )}
    </div>
  );
};

export default EnhancedPremiumFilter;