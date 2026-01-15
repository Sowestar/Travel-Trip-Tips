import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import haptics from '../utils/haptics';
import { getBlogUrl } from './BlogRedirect';
import './NavigationBar.css';

const NavigationBar = ({ 
  userSession, 
  userStatus = { is_premium: false, ttt_balance: 0 },
  onTTTShopClick,
  onPremiumClick,
  onFeedbackClick,
  onSettingsClick,
  onLogoClick  // New prop for PWA install
}) => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();

  const handleGoBack = () => {
    haptics.light();
    if (window.history.length > 1) {
      navigate(-1);
    } else {
      navigate('/');
    }
  };

  const navItems = [
    {
      id: 'back',
      icon: '←',
      label: t('back'),
      onClick: handleGoBack,
      show: location.pathname !== '/',
      className: 'nav-item-back'
    },
    {
      id: 'home',
      icon: '🗺️',
      label: t('home'),
      path: '/',
      onClick: () => navigate('/')
    },
    {
      id: 'credits',
      icon: '💰',
      label: userStatus.is_premium ? 'Premium' : `${userStatus.ttt_balance || 0} TTT`,
      onClick: userStatus.is_premium ? null : onTTTShopClick,
      className: userStatus.is_premium ? 'nav-item-premium-badge' : 'nav-item-credits'
    },
    {
      id: 'premium',
      icon: '💎',
      label: t('premium'),
      onClick: onPremiumClick,
      show: !userStatus.is_premium,
      className: 'nav-item-premium'
    },
    {
      id: 'feedback',
      icon: '💬',
      label: t('feedback_simple'),
      onClick: onFeedbackClick,
      className: 'nav-item-feedback'
    },
    {
      id: 'blog',
      icon: '📰',
      label: t('blog'),
      onClick: () => window.open(getBlogUrl(), '_blank'),
      className: 'nav-item-blog'
    },
    {
      id: 'settings',
      icon: '⚙️',
      label: t('settings'),
      onClick: onSettingsClick,
      className: 'nav-item-settings'
    }
  ];

  const isActive = (item) => {
    if (item.path) {
      return location.pathname === item.path;
    }
    return false;
  };

  return (
    <nav className="navigation-bar">
      <div className="navigation-container">
        {navItems.map((item) => {
          // Don't show premium button if user is premium
          if (item.show === false) return null;

          const active = isActive(item);
          
          return (
            <button
              key={item.id}
              className={`nav-item ${item.className || ''} ${active ? 'nav-item-active' : ''} ${
                !item.onClick && !item.path ? 'nav-item-disabled' : ''
              }`}
              onClick={() => {
                // Vibration sélection pour navigation
                haptics.selection();
                if (item.onClick) {
                  item.onClick();
                }
              }}
              disabled={!item.onClick && !item.path}
            >
              <div className="nav-icon">{item.icon}</div>
              <div className="nav-label">{item.label}</div>
            </button>
          );
        })}
      </div>
    </nav>
  );
};

export default NavigationBar;
