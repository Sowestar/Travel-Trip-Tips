import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '../contexts/ThemeContext';
import IOSInstallModal from './IOSInstallModal';
import { useTranslation } from 'react-i18next';
import haptics from '../utils/haptics';
import './TTTLogo.css';

const TTTLogo = ({ size = 'medium', clickable = true }) => {
  const navigate = useNavigate();
  const { isDark } = useTheme();
  const { i18n } = useTranslation();
  
  // PWA Installation state
  const [deferredPrompt, setDeferredPrompt] = useState(null);
  const [showIOSModal, setShowIOSModal] = useState(false);
  const [isIOS, setIsIOS] = useState(false);
  const [canInstall, setCanInstall] = useState(false);

  useEffect(() => {
    // Détecter iOS
    const userAgent = window.navigator.userAgent.toLowerCase();
    const iOS = /iphone|ipad|ipod/.test(userAgent);
    setIsIOS(iOS);

    // Vérifier si déjà installé
    const isInstalled = window.matchMedia('(display-mode: standalone)').matches || 
                       localStorage.getItem('pwa_installed') === 'true';
    
    if (isInstalled) {
      setCanInstall(false);
      return;
    }

    // Pour iOS, toujours permettre l'affichage des instructions
    if (iOS) {
      setCanInstall(true);
    }

    // Pour Android/Chrome : Capturer l'événement beforeinstallprompt
    const handleBeforeInstallPrompt = (e) => {
      e.preventDefault();
      setDeferredPrompt(e);
      setCanInstall(true);
      console.log('💾 PWA: Install prompt captured');
    };

    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt);

    // Détecter l'installation réussie
    window.addEventListener('appinstalled', () => {
      localStorage.setItem('pwa_installed', 'true');
      setCanInstall(false);
      setDeferredPrompt(null);
      console.log('✅ PWA: App installed successfully');
    });

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt);
    };
  }, []);

  const handleClick = async () => {
    if (!clickable) return;

    // Si PWA peut être installé, afficher le prompt au lieu de naviguer
    if (canInstall) {
      // Vibration heavy pour action importante (installation PWA)
      haptics.heavy();
      
      if (isIOS) {
        // iOS : Afficher le modal avec instructions
        setShowIOSModal(true);
        console.log('📱 PWA: Showing iOS install modal');
      } else if (deferredPrompt) {
        // Android/Chrome : Afficher le prompt natif
        console.log('📲 PWA: Showing install prompt');
        deferredPrompt.prompt();
        
        const { outcome } = await deferredPrompt.userChoice;
        console.log(`👤 PWA: User choice: ${outcome}`);
        
        if (outcome === 'accepted') {
          // Vibration de succès
          haptics.success();
          localStorage.setItem('pwa_installed', 'true');
          setCanInstall(false);
        }
        
        setDeferredPrompt(null);
      }
    } else {
      // Comportement normal : navigation
      // Vibration légère pour navigation
      haptics.light();
      navigate('/');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const sizeClasses = {
    small: 'ttt-logo-small',
    medium: 'ttt-logo-medium',
    large: 'ttt-logo-large'
  };

  return (
    <>
      <div 
        className={`ttt-logo-container ${sizeClasses[size]} ${clickable ? 'ttt-logo-clickable' : ''} ${canInstall ? 'ttt-logo-installable' : ''}`}
        onClick={handleClick}
        role={clickable ? 'button' : 'img'}
        tabIndex={clickable ? 0 : -1}
        aria-label={canInstall ? "Installer l'application" : "Travel Trip and Tips Logo"}
        title={canInstall ? "📱 Cliquez pour installer l'application" : ""}
      >
        {/* Badge d'installation si disponible */}
        {canInstall && (
          <div className="ttt-logo-install-badge">
            <span className="ttt-logo-install-icon">📲</span>
          </div>
        )}
        
        <div className="ttt-logo-wrapper">
          <img 
            src="/logo-ttt.png" 
            alt="TTT Logo" 
            className="ttt-logo-image"
          />
        </div>
        <div className="ttt-logo-text">
          <span className="ttt-logo-title">Travel Trip & Tips</span>
          <span className="ttt-logo-subtitle">
            AI Travel Companion
            {canInstall && <span className="ttt-logo-install-hint"> • Tap to Install</span>}
          </span>
        </div>
      </div>

      {/* Modal pour iOS */}
      {isIOS && (
        <IOSInstallModal
          isOpen={showIOSModal}
          onClose={() => setShowIOSModal(false)}
          language={i18n.language}
        />
      )}
    </>
  );
};

export default TTTLogo;
