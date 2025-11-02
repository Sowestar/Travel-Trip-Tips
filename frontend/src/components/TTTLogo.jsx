import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '../contexts/ThemeContext';
import './TTTLogo.css';

const TTTLogo = ({ size = 'medium', clickable = true }) => {
  const navigate = useNavigate();
  const { isDark } = useTheme();

  const handleClick = () => {
    if (clickable) {
      navigate('/');
      window.scrollTo({ top: 0, behavior: 'smooth' });
      // Optionally reload page
      // window.location.reload();
    }
  };

  const sizeClasses = {
    small: 'ttt-logo-small',
    medium: 'ttt-logo-medium',
    large: 'ttt-logo-large'
  };

  return (
    <div 
      className={`ttt-logo-container ${sizeClasses[size]} ${clickable ? 'ttt-logo-clickable' : ''}`}
      onClick={handleClick}
      role={clickable ? 'button' : 'img'}
      tabIndex={clickable ? 0 : -1}
      aria-label="Travel Trip and Tips Logo"
    >
      <div className="ttt-logo-wrapper">
        <img 
          src="/logo-ttt.png" 
          alt="TTT Logo" 
          className="ttt-logo-image"
        />
      </div>
      <div className="ttt-logo-text">
        <span className="ttt-logo-title">Travel Trip & Tips</span>
        <span className="ttt-logo-subtitle">AI Travel Companion</span>
      </div>
    </div>
  );
};

export default TTTLogo;
