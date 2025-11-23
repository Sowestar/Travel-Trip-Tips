/**
 * Utilitaire pour les effets de vibration (Haptic Feedback)
 * Compatible avec l'API Vibration du navigateur
 * 
 * Patterns de vibration :
 * - light : vibration légère (tap)
 * - medium : vibration moyenne (sélection)
 * - heavy : vibration forte (action importante)
 * - success : pattern de succès
 * - error : pattern d'erreur
 * - warning : pattern d'avertissement
 */

class HapticFeedback {
  constructor() {
    // Vérifier si l'API Vibration est supportée
    this.isSupported = 'vibrate' in navigator;
    
    // Patterns de vibration (en millisecondes)
    this.patterns = {
      light: [10],                          // Tap léger
      medium: [20],                         // Sélection
      heavy: [30],                          // Action importante
      success: [10, 50, 10],               // Double tap court
      error: [20, 100, 20, 100, 20],       // Triple tap
      warning: [15, 80, 15],               // Double tap moyen
      longPress: [50],                      // Pression longue
      selection: [5],                       // Sélection rapide
      notification: [10, 50, 10, 50, 10],  // Notification
      click: [15],                          // Clic standard
      doubleClick: [10, 30, 10]            // Double clic
    };

    // Préférences utilisateur (peut être désactivé)
    this.enabled = this.loadPreference();
  }

  /**
   * Charge la préférence utilisateur depuis localStorage
   */
  loadPreference() {
    const preference = localStorage.getItem('haptic_feedback_enabled');
    return preference === null ? true : preference === 'true';
  }

  /**
   * Sauvegarde la préférence utilisateur
   */
  setEnabled(enabled) {
    this.enabled = enabled;
    localStorage.setItem('haptic_feedback_enabled', enabled.toString());
  }

  /**
   * Vérifie si la vibration est disponible et activée
   */
  canVibrate() {
    return this.isSupported && this.enabled;
  }

  /**
   * Exécute un pattern de vibration
   */
  vibrate(pattern) {
    if (!this.canVibrate()) return;

    try {
      if (typeof pattern === 'string' && this.patterns[pattern]) {
        navigator.vibrate(this.patterns[pattern]);
      } else if (typeof pattern === 'number') {
        navigator.vibrate([pattern]);
      } else if (Array.isArray(pattern)) {
        navigator.vibrate(pattern);
      }
    } catch (error) {
      console.warn('Haptic feedback failed:', error);
    }
  }

  /**
   * Vibration légère (tap, hover)
   */
  light() {
    this.vibrate('light');
  }

  /**
   * Vibration moyenne (sélection, toggle)
   */
  medium() {
    this.vibrate('medium');
  }

  /**
   * Vibration forte (action importante, confirmation)
   */
  heavy() {
    this.vibrate('heavy');
  }

  /**
   * Pattern de succès (action réussie)
   */
  success() {
    this.vibrate('success');
  }

  /**
   * Pattern d'erreur (action échouée)
   */
  error() {
    this.vibrate('error');
  }

  /**
   * Pattern d'avertissement
   */
  warning() {
    this.vibrate('warning');
  }

  /**
   * Vibration pour pression longue
   */
  longPress() {
    this.vibrate('longPress');
  }

  /**
   * Vibration pour sélection rapide
   */
  selection() {
    this.vibrate('selection');
  }

  /**
   * Vibration pour notification
   */
  notification() {
    this.vibrate('notification');
  }

  /**
   * Vibration pour clic standard
   */
  click() {
    this.vibrate('click');
  }

  /**
   * Vibration pour double clic
   */
  doubleClick() {
    this.vibrate('doubleClick');
  }

  /**
   * Vibration personnalisée
   */
  custom(duration) {
    this.vibrate(duration);
  }
}

// Export d'une instance singleton
export const haptics = new HapticFeedback();

// Export pour React hooks
export const useHaptics = () => {
  return {
    vibrate: (pattern) => haptics.vibrate(pattern),
    light: () => haptics.light(),
    medium: () => haptics.medium(),
    heavy: () => haptics.heavy(),
    success: () => haptics.success(),
    error: () => haptics.error(),
    warning: () => haptics.warning(),
    click: () => haptics.click(),
    selection: () => haptics.selection(),
    isSupported: haptics.isSupported,
    enabled: haptics.enabled,
    setEnabled: (enabled) => haptics.setEnabled(enabled)
  };
};

export default haptics;
