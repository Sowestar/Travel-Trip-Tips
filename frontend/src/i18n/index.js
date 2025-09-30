import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Import direct des traductions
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
    cleanCode: true
  });

export default i18n;