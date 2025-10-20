import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Search, Sparkles, Lock, Crown, Gem } from 'lucide-react';
import useTheme from '../../hooks/useTheme';

const FilterSelectionComponent = ({ 
  userSession, 
  onSimpleFilterSelect, 
  onPremiumFilterSelect,
  onOpenTTTShop,
  onOpenPremiumModal
}) => {
  const { t } = useTranslation();
  const { theme, isDark } = useTheme();
  const [userStatus, setUserStatus] = useState({ 
    is_premium: false, 
    ttt_balance: 0, 
    loading: true 
  });
  const [showTooltip, setShowTooltip] = useState(false);
  const [showChoiceModal, setShowChoiceModal] = useState(false);

  // Load user status
  useEffect(() => {
    const loadUserStatus = async () => {
      if (!userSession) {
        setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
        return;
      }
      
      try {
        const API = process.env.REACT_APP_BACKEND_URL || import.meta.env.REACT_APP_BACKEND_URL;
        const response = await fetch(`${API}/api/credits/balance/${userSession}`);
        
        if (response.ok) {
          const data = await response.json();
          setUserStatus({
            is_premium: data.is_premium || false,
            ttt_balance: data.ttt_balance || 0,
            loading: false
          });
        }
      } catch (error) {
        console.error('Error loading user status:', error);
        setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
      }
    };

    loadUserStatus();
  }, [userSession]);

  const canUsePremium = userStatus.is_premium || userStatus.ttt_balance > 0;

  const handleSimpleFilter = () => {
    onSimpleFilterSelect();
  };

  const handlePremiumFilter = () => {
    if (canUsePremium) {
      onPremiumFilterSelect();
    } else {
      // Show choice modal for TTT purchase or Premium upgrade
      setShowChoiceModal(true);
    }
  };

  const handlePremiumTooltip = () => {
    if (!canUsePremium) {
      setShowTooltip(true);
      setTimeout(() => setShowTooltip(false), 3000);
    }
  };

  if (userStatus.loading) {
    return (
      <div className="filter-selection-loading">
        <div className="loading-spinner"></div>
        <p>{t('loading')}...</p>
      </div>
    );
  }

  return (
    <div className="filter-selection-container">
      {/* Header */}
      <div className="filter-selection-header">
        <h2 className="filter-selection-title">
          {t('choose_your_filter')}
        </h2>
        {userStatus.is_premium && (
          <div className="premium-badge">
            <Crown className="h-4 w-4" />
            Premium ✨
          </div>
        )}
      </div>

      {/* Filter Options */}
      <div className="filter-options-grid">
        
        {/* Simple Filter (Always Available) */}
        <div 
          className="filter-option simple-filter"
          onClick={handleSimpleFilter}
        >
          <div className="filter-option-header">
            <Search className="filter-option-icon" />
            <h3 className="filter-option-title">
              {t('simple_filter_title')}
            </h3>
            <div className="filter-option-badge free-badge">
              {t('free')}
            </div>
          </div>
          
          <p className="filter-option-description">
            {t('simple_filter_description')}
          </p>
          
          <div className="filter-option-info">
            <p className="filter-info-text">
              {t('simple_filter_free')}
            </p>
          </div>
          
          <button className="filter-option-button simple-button">
            <Search className="h-4 w-4 mr-2" />
            {t('use_simple_filter')}
          </button>
        </div>

        {/* Premium Filter */}
        <div 
          className={`filter-option premium-filter ${!canUsePremium ? 'disabled' : ''}`}
          onClick={handlePremiumFilter}
          onMouseEnter={handlePremiumTooltip}
          onMouseLeave={() => setShowTooltip(false)}
        >
          <div className="filter-option-header">
            <Sparkles className="filter-option-icon premium-icon" />
            <h3 className="filter-option-title">
              {t('premium_filter_title')}
            </h3>
            {userStatus.is_premium ? (
              <div className="filter-option-badge premium-badge">
                {t('unlimited')}
              </div>
            ) : (
              <div className="filter-option-badge ttt-badge">
                1 TTT
              </div>
            )}
          </div>
          
          <p className="filter-option-description">
            {t('premium_filter_description')}
          </p>
          
          {/* TTT Balance or Premium Status */}
          <div className="filter-option-info">
            {userStatus.is_premium ? (
              <p className="filter-info-text premium-info">
                <Crown className="h-4 w-4 mr-1" />
                {t('unlimited_access')}
              </p>
            ) : userStatus.ttt_balance > 0 ? (
              <p className="filter-info-text ttt-info">
                <Gem className="h-4 w-4 mr-1" />
                {t('ttt_credits_remaining').replace('{count}', userStatus.ttt_balance)}
              </p>
            ) : (
              <p className="filter-info-text no-ttt-info">
                <Lock className="h-4 w-4 mr-1" />
                {t('no_ttt_available')}
              </p>
            )}
          </div>
          
          <button 
            className={`filter-option-button premium-button ${!canUsePremium ? 'disabled' : ''}`}
            disabled={!canUsePremium}
          >
            {canUsePremium ? (
              <>
                <Sparkles className="h-4 w-4 mr-2" />
                {t('use_premium_filter')}
              </>
            ) : (
              <>
                <Lock className="h-4 w-4 mr-2" />
                {t('upgrade_required')}
              </>
            )}
          </button>

          {/* Tooltip for disabled state */}
          {showTooltip && !canUsePremium && (
            <div className="premium-tooltip">
              {t('no_ttt_premium_tooltip')}
            </div>
          )}
        </div>
      </div>

      {/* Choice Modal for Premium/TTT Purchase */}
      {showChoiceModal && (
        <div className="choice-modal-overlay" onClick={() => setShowChoiceModal(false)}>
          <div className="choice-modal-container" onClick={(e) => e.stopPropagation()}>
            <div className="choice-modal-header">
              <h3>{t('unlock_premium_features')}</h3>
              <button 
                onClick={() => setShowChoiceModal(false)}
                className="choice-modal-close"
              >
                ×
              </button>
            </div>
            
            <p className="choice-modal-description">
              {t('no_ttt_premium_tooltip')}
            </p>
            
            <div className="choice-modal-buttons">
              <button 
                className="choice-modal-button ttt-button"
                onClick={() => {
                  setShowChoiceModal(false);
                  onOpenTTTShop();
                }}
              >
                <Gem className="h-4 w-4 mr-2" />
                {t('buy_ttt_credits_btn')}
              </button>
              
              <button 
                className="choice-modal-button premium-button"
                onClick={() => {
                  setShowChoiceModal(false);
                  onOpenPremiumModal();
                }}
              >
                <Crown className="h-4 w-4 mr-2" />
                {t('upgrade_to_premium_btn')}
              </button>
            </div>
            
            <div className="choice-modal-footer">
              <p className="choice-modal-note">
                {t('can_use_simple_filter')}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default FilterSelectionComponent;