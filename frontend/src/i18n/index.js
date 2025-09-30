import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Import des modules de traduction
import fr from './locales/fr.json';
import en from './locales/en.json';
import es from './locales/es.json';
import de from './locales/de.json';

// Configuration des ressources
const resources = {
  fr: { translation: fr },
  en: { translation: en },
  es: { translation: es },
  de: { translation: de }
};

// Configuration i18next avec fallback robuste
i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'fr', // Langue par défaut: français
    fallbackLng: 'en', // Fallback: anglais si traduction manquante
    debug: false,
    
    interpolation: {
      escapeValue: false, // React s'occupe déjà de l'échappement
    },
    
    // Options pour éviter les mélanges de langues
    nonExplicitSupportedLngs: false,
    cleanCode: true,
    
    // Cache et performance
    cache: {
      enabled: true,
      prefix: 'ttt-i18n-'
    }
  });

/**
 * Fonction utilitaire pour traduire les contenus externes
 * Utilisée pour les données d'API, base de données, etc.
 * @param {string} key - Clé de traduction
 * @param {object} options - Options d'interpolation
 * @param {string} fallbackText - Texte de fallback si traduction manquante
 * @returns {string} - Texte traduit
 */
export const translateExternal = (key, options = {}, fallbackText = '') => {
  const translated = i18n.t(key, options);
  
  // Si la traduction n'existe pas et qu'on a un fallback
  if (translated === key && fallbackText) {
    return fallbackText;
  }
  
  return translated;
};

/**
 * Fonction pour traduire les données API dynamiques
 * @param {object} data - Données à traduire
 * @param {string} currentLanguage - Langue actuelle
 * @returns {object} - Données traduites
 */
export const translateApiData = (data, currentLanguage = 'fr') => {
  if (!data || typeof data !== 'object') return data;
  
  // Traduction récursive des objets
  const translateValue = (value) => {
    if (typeof value === 'string' && value.startsWith('api.')) {
      return i18n.t(value);
    }
    if (Array.isArray(value)) {
      return value.map(translateValue);
    }
    if (typeof value === 'object' && value !== null) {
      return translateApiData(value, currentLanguage);
    }
    return value;
  };
  
  const translatedData = {};
  for (const [key, value] of Object.entries(data)) {
    translatedData[key] = translateValue(value);
  }
  
  return translatedData;
};

export default i18n;