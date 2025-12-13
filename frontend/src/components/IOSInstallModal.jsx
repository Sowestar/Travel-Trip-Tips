import React from 'react';
import './IOSInstallModal.css';

const IOSInstallModal = ({ isOpen, onClose, language = 'fr' }) => {
  console.log('🪟 IOSInstallModal render - isOpen:', isOpen, 'language:', language);
  
  if (!isOpen) {
    console.log('❌ Modal not open, returning null');
    return null;
  }
  
  console.log('✅ Modal IS open, rendering...');

  const instructions = {
    fr: {
      title: "Installer TTT",
      subtitle: "Ajoutez TTT à votre écran d'accueil",
      safariOnly: "⚠️ Fonctionne uniquement avec Safari",
      step1: "1. Appuyez sur le bouton Partager",
      step1Icon: "⬆️",
      step2: "2. Choisissez : Ajouter à l'écran d'accueil",
      step2Icon: "➕",
      closeButton: "Fermer"
    },
    en: {
      title: "Install TTT",
      subtitle: "Add TTT to your home screen",
      safariOnly: "⚠️ Works only with Safari",
      step1: "1. Tap the Share button",
      step1Icon: "⬆️",
      step2: "2. Choose Add to Home Screen",
      step2Icon: "➕",
      closeButton: "Close"
    },
    es: {
      title: "Instalar TTT",
      subtitle: "Añade TTT a tu pantalla de inicio",
      safariOnly: "⚠️ Funciona solo con Safari",
      step1: "1. Toca el botón Compartir",
      step1Icon: "⬆️",
      step2: "2. Selecciona Añadir a la pantalla de inicio",
      step2Icon: "➕",
      closeButton: "Cerrar"
    },
    de: {
      title: "TTT installieren",
      subtitle: "TTT zum Home-Bildschirm hinzufügen",
      safariOnly: "⚠️ Funktioniert nur mit Safari",
      step1: "1. Tippen Sie auf die Teilen-Schaltfläche",
      step1Icon: "⬆️",
      step2: "2. Wählen Sie Zum Home-Bildschirm hinzufügen",
      step2Icon: "➕",
      closeButton: "Schließen"
    }
  };

  const texts = instructions[language] || instructions.en;

  return (
    <div className="ios-install-modal-overlay" onClick={onClose}>
      <div className="ios-install-modal" onClick={(e) => e.stopPropagation()}>
        <button className="ios-install-modal-close" onClick={onClose}>
          ✕
        </button>
        
        <div className="ios-install-modal-header">
          <div className="ios-install-modal-icon">📱</div>
          <h2>{texts.title}</h2>
          <p>{texts.subtitle}</p>
        </div>

        {/* Safari uniquement */}
        <div className="ios-install-safari-warning">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="16" cy="16" r="15" fill="#006EE6"/>
            <path d="M16 8L18.5 13L24 13.5L19.5 17.5L21 23L16 20L11 23L12.5 17.5L8 13.5L13.5 13L16 8Z" 
                  fill="white" stroke="white" strokeWidth="1.5" strokeLinejoin="round"/>
          </svg>
          <span>{texts.safariOnly}</span>
        </div>

        <div className="ios-install-modal-body">
          <div className="ios-install-step">
            <div className="ios-install-step-icon">{texts.step1Icon}</div>
            <p>{texts.step1}</p>
          </div>

          <div className="ios-install-step-divider">↓</div>

          <div className="ios-install-step">
            <div className="ios-install-step-icon">{texts.step2Icon}</div>
            <p>{texts.step2}</p>
          </div>
        </div>

        <div className="ios-install-modal-footer">
          <button className="ios-install-modal-button" onClick={onClose}>
            {texts.closeButton}
          </button>
        </div>
      </div>
    </div>
  );
};

export default IOSInstallModal;
