// PWA Installation Utility
// Handles Android auto-install and iOS manual instructions

export class PWAInstaller {
  constructor() {
    this.deferredPrompt = null;
    this.isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent);
    this.isAndroid = /android/i.test(navigator.userAgent);
    this.isStandalone =
      window.matchMedia('(display-mode: standalone)').matches ||
      window.navigator.standalone === true;
    
    this.init();
  }

  init() {
    // Listen for beforeinstallprompt event (Android)
    window.addEventListener('beforeinstallprompt', (e) => {
      console.log('[PWA] beforeinstallprompt event fired');
      e.preventDefault();
      this.deferredPrompt = e;
    });

    // Listen for app installed event
    window.addEventListener('appinstalled', () => {
      console.log('[PWA] App was installed successfully');
      this.deferredPrompt = null;
    });
  }

  canInstall() {
    if (this.isStandalone) {
      return false; // Already installed
    }
    
    if (this.isAndroid && this.deferredPrompt) {
      return true;
    }
    
    if (this.isIOS) {
      return true;
    }
    
    return false;
  }

  async promptInstall() {
    if (!this.canInstall()) {
      console.log('[PWA] Cannot install - app already installed or not supported');
      return { installed: false, reason: 'already_installed_or_not_supported' };
    }

    // Android installation
    if (this.isAndroid && this.deferredPrompt) {
      try {
        this.deferredPrompt.prompt();
        const { outcome } = await this.deferredPrompt.userChoice;
        console.log(`[PWA] User response to install prompt: ${outcome}`);
        
        if (outcome === 'accepted') {
          this.deferredPrompt = null;
          return { installed: true, platform: 'android' };
        } else {
          return { installed: false, reason: 'user_cancelled', platform: 'android' };
        }
      } catch (error) {
        console.error('[PWA] Error showing install prompt:', error);
        return { installed: false, reason: 'error', error };
      }
    }

    // iOS installation - show instructions modal
    if (this.isIOS) {
      return { installed: false, reason: 'ios_manual_install', platform: 'ios' };
    }

    return { installed: false, reason: 'unknown' };
  }

  getInstallInstructions(language = 'fr') {
    const instructions = {
      fr: {
        title: "Installer TTT",
        steps: [
          "Appuyez sur le bouton Partager",
          "Choisissez : Ajouter à l'écran d'accueil"
        ],
        shareIcon: "⬆️",
        addIcon: "➕"
      },
      en: {
        title: "Install TTT",
        steps: [
          "Tap the Share button",
          "Choose Add to Home Screen"
        ],
        shareIcon: "⬆️",
        addIcon: "➕"
      },
      es: {
        title: "Instalar TTT",
        steps: [
          "Toca el botón Compartir",
          "Selecciona Añadir a la pantalla de inicio"
        ],
        shareIcon: "⬆️",
        addIcon: "➕"
      },
      de: {
        title: "TTT installieren",
        steps: [
          "Tippen Sie auf die Teilen-Schaltfläche",
          "Wählen Sie Zum Home-Bildschirm hinzufügen"
        ],
        shareIcon: "⬆️",
        addIcon: "➕"
      }
    };

    return instructions[language] || instructions.en;
  }
}

// Singleton instance
let pwaInstallerInstance = null;

export const getPWAInstaller = () => {
  if (!pwaInstallerInstance) {
    pwaInstallerInstance = new PWAInstaller();
  }
  return pwaInstallerInstance;
};
