/**
 * Bouton PWA en pur JavaScript (sans React)
 * S'ajoute automatiquement au DOM au chargement de la page
 */

(function() {
  'use strict';
  
  console.log('🔧 PWA Button Script loaded');
  
  // Attendre que le DOM soit chargé
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
  
  function init() {
    console.log('🚀 PWA Button init');
    
    // Détecter iOS Safari
    const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent) && !window.MSStream;
    const isSafari = /^((?!chrome|android).)*safari/i.test(navigator.userAgent);
    
    console.log('📱 Device detection:', { isIOS, isSafari });
    
    // Détecter la langue depuis l'attribut HTML ou le navigateur
    const htmlLang = document.documentElement.getAttribute('lang') || 
                     document.documentElement.lang || 
                     navigator.language || 
                     navigator.userLanguage || 
                     'fr';
    const langCode = htmlLang.split('-')[0].toLowerCase(); // 'fr-FR' -> 'fr'
    
    // Traductions
    const translations = {
      fr: {
        install: '📱 Installer TTT',
        title: 'Installer TTT',
        subtitle: 'Ajoutez TTT à votre écran d\'accueil',
        warning: '⚠️ Fonctionne uniquement avec Safari',
        step1: '1. Appuyez sur le bouton <strong>Partager</strong>',
        step2: '2. Choisissez : <strong>Ajouter à l\'écran d\'accueil</strong>',
        close: 'Fermer'
      },
      en: {
        install: '📱 Install TTT',
        title: 'Install TTT',
        subtitle: 'Add TTT to your home screen',
        warning: '⚠️ Works only with Safari',
        step1: '1. Tap the <strong>Share</strong> button',
        step2: '2. Choose: <strong>Add to Home Screen</strong>',
        close: 'Close'
      },
      es: {
        install: '📱 Instalar TTT',
        title: 'Instalar TTT',
        subtitle: 'Añade TTT a tu pantalla de inicio',
        warning: '⚠️ Funciona solo con Safari',
        step1: '1. Pulsa el botón <strong>Compartir</strong>',
        step2: '2. Elige: <strong>Añadir a pantalla de inicio</strong>',
        close: 'Cerrar'
      },
      de: {
        install: '📱 TTT Installieren',
        title: 'TTT Installieren',
        subtitle: 'Fügen Sie TTT zu Ihrem Startbildschirm hinzu',
        warning: '⚠️ Funktioniert nur mit Safari',
        step1: '1. Tippen Sie auf die Schaltfläche <strong>Teilen</strong>',
        step2: '2. Wählen Sie: <strong>Zum Home-Bildschirm</strong>',
        close: 'Schließen'
      }
    };
    
    const t = translations[langCode] || translations.fr;
    console.log('🌐 Language detected:', langCode);
    
    // Créer le bouton (position en haut à droite VISIBLE sur TOUTES les pages)
    const button = document.createElement('button');
    button.id = 'pwa-install-button';
    button.className = 'pwa-install-btn-visible';  // Classe pour debug
    button.innerHTML = t.install;
    button.style.cssText = `
      position: fixed !important;
      top: 15px !important;
      right: 15px !important;
      z-index: 9999999 !important;
      padding: 10px 20px !important;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
      color: white !important;
      border: 2px solid white !important;
      border-radius: 8px !important;
      font-size: 13px !important;
      font-weight: 700 !important;
      cursor: pointer !important;
      box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3) !important;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
      display: block !important;
      visibility: visible !important;
      opacity: 1 !important;
      pointer-events: auto !important;
      transform: translateZ(0) !important;
    `;
    
    // Créer le modal
    const modal = document.createElement('div');
    modal.id = 'pwa-modal-pure';
    modal.style.cssText = `
      display: none;
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.8);
      z-index: 9999999;
      align-items: center;
      justify-content: center;
      padding: 20px;
    `;
    
    modal.innerHTML = `
      <div style="
        background: white;
        border-radius: 16px;
        padding: 24px;
        max-width: 400px;
        width: 100%;
        position: relative;
      ">
        <button id="pwa-close-btn" style="
          position: absolute;
          top: 12px;
          right: 12px;
          background: none;
          border: none;
          font-size: 24px;
          cursor: pointer;
          padding: 4px 8px;
          color: #666;
        ">✕</button>
        
        <div style="text-align: center; margin-bottom: 24px;">
          <div style="font-size: 48px; margin-bottom: 12px;">📱</div>
          <h2 style="font-size: 24px; font-weight: 600; color: #2C3E50; margin: 0 0 8px 0;">
            ${t.title}
          </h2>
          <p style="font-size: 14px; color: #666; margin: 0;">
            ${t.subtitle}
          </p>
        </div>
        
        <div style="
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 12px;
          padding: 12px 16px;
          background: linear-gradient(135deg, #006EE6 0%, #0055CC 100%);
          border-radius: 10px;
          margin-bottom: 24px;
        ">
          <span style="color: white; font-size: 15px; font-weight: 600;">
            ${t.warning}
          </span>
        </div>
        
        <div style="margin-bottom: 24px;">
          <div style="
            display: flex;
            align-items: center;
            padding: 16px;
            background: #f8f9fa;
            border-radius: 12px;
            margin-bottom: 12px;
          ">
            <div style="font-size: 32px; margin-right: 16px; flex-shrink: 0;">⬆️</div>
            <p style="font-size: 16px; color: #333; margin: 0; line-height: 1.5; font-weight: 500;">
              ${t.step1}
            </p>
          </div>
          
          <div style="text-align: center; font-size: 24px; color: #3498db; margin: 8px 0;">↓</div>
          
          <div style="
            display: flex;
            align-items: center;
            padding: 16px;
            background: #f8f9fa;
            border-radius: 12px;
          ">
            <div style="font-size: 32px; margin-right: 16px; flex-shrink: 0;">➕</div>
            <p style="font-size: 16px; color: #333; margin: 0; line-height: 1.5; font-weight: 500;">
              ${t.step2}
            </p>
          </div>
        </div>
        
        <div style="text-align: center;">
          <button id="pwa-close-btn-2" style="
            background: #2C3E50;
            color: white;
            border: none;
            padding: 12px 32px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            width: 100%;
          ">${t.close}</button>
        </div>
      </div>
    `;
    
    // Ajouter au DOM
    document.body.appendChild(button);
    document.body.appendChild(modal);
    
    console.log('✅ PWA Button added to DOM');
    
    // Event listeners
    button.addEventListener('click', function() {
      console.log('🔘 PWA Button clicked');
      modal.style.display = 'flex';
    });
    
    document.getElementById('pwa-close-btn').addEventListener('click', function() {
      console.log('🔴 Modal closed');
      modal.style.display = 'none';
    });
    
    document.getElementById('pwa-close-btn-2').addEventListener('click', function() {
      console.log('🔴 Modal closed (button 2)');
      modal.style.display = 'none';
    });
    
    modal.addEventListener('click', function(e) {
      if (e.target === modal) {
        console.log('🔴 Modal closed (click outside)');
        modal.style.display = 'none';
      }
    });
    
    // Fonction pour détecter et mettre à jour la langue
    function updateLanguage() {
      // Essayer plusieurs sources pour détecter la langue
      // PRIORITÉ 1: localStorage (utilisé par i18next)
      // PRIORITÉ 2: attribut lang du html
      // PRIORITÉ 3: langue du navigateur
      let newLang = 
        localStorage.getItem('i18nextLng') || 
        document.documentElement.lang || 
        document.documentElement.getAttribute('lang') ||
        document.querySelector('html').getAttribute('lang') ||
        navigator.language || 
        'fr';
      
      const newLangCode = newLang.split('-')[0].toLowerCase();
      const newT = translations[newLangCode] || translations.fr;
      
      console.log('🌐 PWA Language update detected:', newLangCode, 'from source:', newLang);
      
      // Mettre à jour le bouton
      button.innerHTML = newT.install;
      
      // Mettre à jour le modal (recréer le contenu avec la nouvelle langue)
      rebuildModal(newT);
    }
    
    // Observer les changements de langue sur l'élément HTML
    const observer = new MutationObserver(function(mutations) {
      mutations.forEach(function(mutation) {
        if (mutation.type === 'attributes' && mutation.attributeName === 'lang') {
          console.log('🔄 HTML lang attribute changed');
          updateLanguage();
        }
      });
    });
    
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['lang']
    });
    
    // ROBUSTE: Écouter les changements de langue de TOUTES les manières possibles
    
    // 1. Écouter les changements dans localStorage (même fenêtre)
    const checkLanguage = function() {
      const currentLang = localStorage.getItem('i18nextLng') || 'fr';
      const currentLangCode = currentLang.split('-')[0].toLowerCase();
      const currentButtonText = button.textContent.trim();
      const expectedText = (translations[currentLangCode] || translations.fr).install;
      
      if (currentButtonText !== expectedText) {
        console.log('🔄 Language mismatch detected:', currentLangCode, 'Expected:', expectedText, 'Got:', currentButtonText);
        updateLanguage();
        return true;
      }
      return false;
    };
    
    // 2. MutationObserver sur localStorage via attribut HTML
    const observer = new MutationObserver(function(mutations) {
      mutations.forEach(function(mutation) {
        if (mutation.type === 'attributes' && mutation.attributeName === 'lang') {
          console.log('🔄 HTML lang attribute changed');
          updateLanguage();
        }
      });
    });
    
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['lang']
    });
    
    // 3. Écouter les événements storage (autres onglets)
    window.addEventListener('storage', function(e) {
      if (e.key === 'i18nextLng') {
        console.log('🔄 localStorage i18nextLng changed (storage event)');
        updateLanguage();
      }
    });
    
    // 4. Écouter un événement custom depuis React
    window.addEventListener('languageChanged', function(e) {
      console.log('🔄 Custom languageChanged event received:', e.detail);
      updateLanguage();
    });
    
    // 5. Polling agressif les 3 premières secondes, puis plus lent
    let checkCount = 0;
    const fastPolling = setInterval(function() {
      checkLanguage();
      checkCount++;
      if (checkCount >= 30) { // 30 checks * 100ms = 3 secondes
        clearInterval(fastPolling);
        // Passer au polling lent
        setInterval(checkLanguage, 2000); // Vérifier toutes les 2 secondes
      }
    }, 100); // Vérifier toutes les 100ms pendant 3 secondes
    
    // Fonction pour reconstruire le modal avec la nouvelle langue
    function rebuildModal(t) {
      const modalContent = modal.querySelector('div');
      modalContent.innerHTML = `
        <button id="pwa-close-btn-new" style="position: absolute; top: 12px; right: 12px; background: none; border: none; font-size: 24px; cursor: pointer; padding: 4px 8px; color: #666;">✕</button>
        <div style="text-align: center; margin-bottom: 24px;">
          <div style="font-size: 48px; margin-bottom: 12px;">📱</div>
          <h2 style="font-size: 24px; font-weight: 600; color: #2C3E50; margin: 0 0 8px 0;">${t.title}</h2>
          <p style="font-size: 14px; color: #666; margin: 0;">${t.subtitle}</p>
        </div>
        <div style="display: flex; align-items: center; justify-content: center; gap: 12px; padding: 12px 16px; background: linear-gradient(135deg, #006EE6 0%, #0055CC 100%); border-radius: 10px; margin-bottom: 24px;">
          <span style="color: white; font-size: 15px; font-weight: 600;">${t.warning}</span>
        </div>
        <div style="margin-bottom: 24px;">
          <div style="display: flex; align-items: center; padding: 16px; background: #f8f9fa; border-radius: 12px; margin-bottom: 12px;">
            <div style="font-size: 32px; margin-right: 16px; flex-shrink: 0;">⬆️</div>
            <p style="font-size: 16px; color: #333; margin: 0; line-height: 1.5; font-weight: 500;">${t.step1}</p>
          </div>
          <div style="text-align: center; font-size: 24px; color: #3498db; margin: 8px 0;">↓</div>
          <div style="display: flex; align-items: center; padding: 16px; background: #f8f9fa; border-radius: 12px;">
            <div style="font-size: 32px; margin-right: 16px; flex-shrink: 0;">➕</div>
            <p style="font-size: 16px; color: #333; margin: 0; line-height: 1.5; font-weight: 500;">${t.step2}</p>
          </div>
        </div>
        <div style="text-align: center;">
          <button id="pwa-close-btn-2-new" style="background: #2C3E50; color: white; border: none; padding: 12px 32px; border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer; width: 100%;">${t.close}</button>
        </div>
      `;
      
      // Re-bind events
      document.getElementById('pwa-close-btn-new').addEventListener('click', () => modal.style.display = 'none');
      document.getElementById('pwa-close-btn-2-new').addEventListener('click', () => modal.style.display = 'none');
    }
  }
})();
