import React from 'react';
import './Header.css';

const Header = ({ onLogoClick, showInstallButton = false }) => {
  return (
    <header className="app-header">
      <div className="header-content">
        <button 
          className={`logo-button ${showInstallButton ? 'install-pulse' : ''}`}
          onClick={onLogoClick}
          aria-label="Install TTT App"
          title="Installer l'application"
        >
          <div className="logo-container">
            <span className="logo-text">TTT</span>
            <span className="logo-tagline">Travel Trip N Tips</span>
          </div>
          {showInstallButton && (
            <span className="install-indicator">📱</span>
          )}
        </button>
      </div>
    </header>
  );
};

export default Header;
