import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import IOSInstallModal from './IOSInstallModal';
import haptics from '../utils/haptics';
import './PWAInstallButton.css';

/**
 * Bouton d'installation PWA
 * - Android/Chrome : Affiche le prompt natif
 * - iOS Safari : Affiche un modal avec instructions
 */
const PWAInstallButton = () => {
  const { t, i18n } = useTranslation();
  const [deferredPrompt, setDeferredPrompt] = useState(null);
  const [showButton, setShowButton] = useState(false);
  const [showIOSModal, setShowIOSModal] = useState(false);
  const [isIOS, setIsIOS] = useState(false);
  const [isInstalled, setIsInstalled] = useState(false);

  useEffect(() => {
    // Détecter iOS
    const userAgent = window.navigator.userAgent.toLowerCase();
    const iOS = /iphone|ipad|ipod/.test(userAgent);
    setIsIOS(iOS);

    // Vérifier si déjà installé
    const checkIfInstalled = () => {
      // Mode standalone = déjà installé
      if (window.matchMedia('(display-mode: standalone)').matches) {
        setIsInstalled(true);
        return true;
      }
      // Check localStorage
      if (localStorage.getItem('pwa_installed') === 'true') {
        setIsInstalled(true);
        return true;
      }
      return false;
    };

    if (checkIfInstalled()) {
      setShowButton(false);
      return;
    }

    // Pour iOS, toujours montrer le bouton (pas de beforeinstallprompt)
    if (iOS) {
      setShowButton(true);
    }

    // Pour Android/Chrome : Capturer l'événement beforeinstallprompt
    const handleBeforeInstallPrompt = (e) => {
      console.log('💾 PWA: beforeinstallprompt event captured');
      e.preventDefault();
      setDeferredPrompt(e);
      setShowButton(true);
    };

    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt);

    // Détecter l'installation réussie
    window.addEventListener('appinstalled', () => {
      console.log('✅ PWA: App installed successfully');
      localStorage.setItem('pwa_installed', 'true');
      setIsInstalled(true);
      setShowButton(false);
      setDeferredPrompt(null);
    });

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt);
    };
  }, []);

  const handleInstallClick = async () => {
    console.log('🔘 PWA Install button clicked');
    console.log('📱 isIOS:', isIOS);
    console.log('🪟 showIOSModal before:', showIOSModal);
    
    // Vibration medium pour l'action d'installation
    haptics.medium();
    
    if (isIOS) {
      // iOS : Afficher le modal avec instructions
      console.log('✅ iOS detected, showing modal...');
      setShowIOSModal(true);
      console.log('🪟 showIOSModal after set:', true);
      return;
    }

    if (!deferredPrompt) {
      console.warn('⚠️ PWA: No install prompt available');
      return;
    }

    // Android/Chrome : Afficher le prompt natif
    console.log('📲 PWA: Showing install prompt');
    deferredPrompt.prompt();

    const { outcome } = await deferredPrompt.userChoice;
    console.log(`👤 PWA: User choice: ${outcome}`);

    if (outcome === 'accepted') {
      // Vibration de succès
      haptics.success();
      localStorage.setItem('pwa_installed', 'true');
      setIsInstalled(true);
    }

    setDeferredPrompt(null);
    setShowButton(false);
  };

  if (isInstalled || !showButton) {
    return null;
  }

  // DEBUG: Log état actuel
  console.log('🔍 PWAInstallButton render state:', {
    showButton,
    isInstalled,
    isIOS,
    showIOSModal
  });
  
  // TEST: Bouton de test pour forcer l'ouverture du modal (temporaire)
  const forceOpenModal = () => {
    console.log('🧪 TEST: Force opening modal');
    setShowIOSModal(true);
  };

  return (
    <>
      {/* BOUTON DE TEST TEMPORAIRE - À SUPPRIMER APRÈS DEBUG */}
      <button
        onClick={forceOpenModal}
        style={{
          position: 'fixed',
          bottom: '20px',
          right: '20px',
          padding: '10px 20px',
          background: 'red',
          color: 'white',
          border: '2px solid white',
          borderRadius: '8px',
          zIndex: 9999,
          fontSize: '12px',
          fontWeight: 'bold'
        }}
      >
        TEST PWA
      </button>
      
      {showButton && (
        <button
          onClick={handleInstallClick}
          className="pwa-install-button"
          aria-label={t('pwa.install') || 'Installer l\'application'}
          title={t('pwa.install') || 'Installer l\'application'}
          style={{
            position: 'relative',
            zIndex: 1000
          }}
        >
          <svg 
            width="20" 
            height="20" 
            viewBox="0 0 24 24" 
            fill="none" 
            stroke="currentColor" 
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
            <polyline points="7 10 12 15 17 10" />
            <line x1="12" y1="15" x2="12" y2="3" />
          </svg>
          <span className="pwa-install-text">
            {isIOS ? '📱' : '💾'} {t('pwa.install') || 'Installer'}
          </span>
        </button>
      )}

      {/* Modal pour iOS - Afficher si showIOSModal est true */}
      <IOSInstallModal
        isOpen={showIOSModal}
        onClose={() => {
          console.log('🔴 Closing iOS modal');
          setShowIOSModal(false);
        }}
        language={i18n.language}
      />
    </>
  );
};

export default PWAInstallButton;
