import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { X, Gem, Zap, Sparkles, CreditCard, CheckCircle } from 'lucide-react';
import useTheme from '../../hooks/useTheme';

const OptimizedTTTShopModal = ({ 
  isOpen, 
  onClose, 
  userSession,
  userStatus = { ttt_balance: 0, is_premium: false },
  onPurchaseSuccess 
}) => {
  const { t, i18n } = useTranslation();
  const { theme, isDark } = useTheme();
  const [selectedPack, setSelectedPack] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [purchasedAmount, setPurchasedAmount] = useState(0);

  // Block background interactions when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
      document.body.style.pointerEvents = 'auto';
      document.body.classList.add('ttt-modal-open');
    } else {
      document.body.style.overflow = 'unset';
      document.body.style.pointerEvents = 'auto';
      document.body.classList.remove('ttt-modal-open');
    }

    return () => {
      document.body.style.overflow = 'unset';
      document.body.style.pointerEvents = 'auto';
      document.body.classList.remove('ttt-modal-open');
    };
  }, [isOpen]);

  // TTT Packages with improved pricing
  const tttPackages = [
    {
      id: 'ttt_10',
      amount: 10,
      price: 1.99,
      icon: '🟢',
      popular: false,
      displayText: t('ttt_pack_10')
    },
    {
      id: 'ttt_25', 
      amount: 25,
      price: 3.99,
      icon: '🔵',
      popular: true, // Most popular option
      displayText: t('ttt_pack_25')
    },
    {
      id: 'ttt_50',
      amount: 50,
      price: 6.99,
      icon: '🟣',
      popular: false,
      displayText: t('ttt_pack_50')
    }
  ];

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  const handlePackageSelect = (pack) => {
    setSelectedPack(pack);
  };

  const handlePurchase = async () => {
    if (!selectedPack) return;
    
    setIsLoading(true);
    
    try {
      console.log(`🛒 Purchasing ${selectedPack.amount} TTT for €${selectedPack.price}`);
      
      // Real Stripe integration - Create checkout session
      const API = process.env.REACT_APP_BACKEND_URL || import.meta.env.REACT_APP_BACKEND_URL;
      
      const checkoutResponse = await fetch(`${API}/api/stripe/create-checkout-session`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_session: userSession,
          package_type: selectedPack.id,
          origin_url: window.location.origin
        })
      });

      if (!checkoutResponse.ok) {
        throw new Error('Failed to create checkout session');
      }

      const checkoutData = await checkoutResponse.json();
      
      // Redirect to Stripe checkout
      window.location.href = checkoutData.checkout_url;
      
    } catch (error) {
      console.error('Error purchasing TTT credits:', error);
      
      // Show error message to user
      alert(`Erreur lors de l'achat: ${error.message}`);
      
    } finally {
      setIsLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="ttt-shop-modal-overlay" onClick={handleBackdropClick}>
      <div className={`ttt-shop-modal-container ${isDark ? 'dark-theme' : 'light-theme'}`}>
        
        {/* Success Animation Overlay */}
        {showSuccess && (
          <div className="ttt-success-overlay">
            <div className="ttt-success-content">
              <CheckCircle className="ttt-success-icon" />
              <h2 className="ttt-success-title">
                {t('credits_added_success')}
              </h2>
              <p className="ttt-success-amount">
                +{purchasedAmount} TTT
              </p>
            </div>
          </div>
        )}

        {/* Close Button */}
        <button 
          className="ttt-modal-close-btn"
          onClick={onClose}
          aria-label={t('close_btn')}
        >
          <X className="h-6 w-6" />
        </button>

        {/* Header Section */}
        <div className="ttt-modal-header">
          <div className="ttt-modal-title">
            <Gem className="ttt-title-icon" />
            <h1>{t('buy_ttt_credits_title')}</h1>
          </div>
          <p className="ttt-modal-subtitle">
            {t('buy_ttt_credits_subtitle')}
          </p>
        </div>

        {/* Current Balance Display */}
        <div className="ttt-current-balance">
          <Sparkles className="h-4 w-4 ttt-balance-icon" />
          <span>{t('current_ttt_balance', { count: userStatus.ttt_balance })}</span>
        </div>

        {/* TTT Packages */}
        <div className="ttt-packages-section">
          {tttPackages.map((pack) => (
            <div 
              key={pack.id}
              className={`ttt-package-item ${selectedPack?.id === pack.id ? 'selected' : ''} ${pack.popular ? 'popular' : ''}`}
              onClick={() => handlePackageSelect(pack)}
            >
              {pack.popular && (
                <div className="ttt-popular-badge">
                  <Zap className="h-3 w-3" />
                  Populaire
                </div>
              )}
              
              <div className="ttt-package-content">
                <div className="ttt-package-icon">
                  {pack.icon}
                </div>
                <div className="ttt-package-details">
                  <span className="ttt-package-text">
                    {pack.displayText}
                  </span>
                  <span className="ttt-package-value">
                    {pack.amount} TTT = €{pack.price}
                  </span>
                </div>
                <div className="ttt-package-select-indicator">
                  {selectedPack?.id === pack.id && (
                    <CheckCircle className="h-5 w-5 text-green-500" />
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Action Buttons */}
        <div className="ttt-action-buttons">
          <button 
            className={`ttt-buy-btn ${!selectedPack || isLoading ? 'disabled' : ''}`}
            onClick={handlePurchase}
            disabled={!selectedPack || isLoading}
          >
            <CreditCard className="h-4 w-4 mr-2" />
            {isLoading ? 'Traitement...' : t('buy_btn')}
            {selectedPack && !isLoading && (
              <span className="ttt-buy-price">€{selectedPack.price}</span>
            )}
          </button>
          
          <button 
            className="ttt-cancel-btn"
            onClick={onClose}
          >
            {t('cancel_btn')}
          </button>
        </div>

        {/* Footer Info */}
        <div className="ttt-modal-footer">
          <p className="ttt-footer-text">
            💳 Paiement sécurisé via Stripe, Apple Pay ou Google Pay
          </p>
        </div>
      </div>
    </div>
  );
};

export default OptimizedTTTShopModal;