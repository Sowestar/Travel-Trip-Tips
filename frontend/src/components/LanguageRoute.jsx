import { useEffect } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

const SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de'];
const DEFAULT_LANGUAGE = 'fr';

/**
 * LanguageRoute - Wrapper component that handles language detection from URL
 * and syncs with i18n
 */
export const LanguageRoute = ({ children }) => {
  const { lang } = useParams();
  const { i18n } = useTranslation();
  const location = useLocation();
  
  useEffect(() => {
    // If lang param exists and is valid, change language
    if (lang && SUPPORTED_LANGUAGES.includes(lang)) {
      if (i18n.language !== lang) {
        i18n.changeLanguage(lang);
      }
    }
  }, [lang, i18n]);
  
  return children;
};

/**
 * Hook to get the current language from URL or i18n
 */
export const useLanguage = () => {
  const { i18n } = useTranslation();
  const location = useLocation();
  
  // Extract language from URL
  const pathSegments = location.pathname.split('/').filter(Boolean);
  const urlLang = SUPPORTED_LANGUAGES.includes(pathSegments[0]) ? pathSegments[0] : null;
  
  return {
    currentLang: urlLang || i18n.language || DEFAULT_LANGUAGE,
    isUrlBased: !!urlLang,
    supportedLanguages: SUPPORTED_LANGUAGES,
    defaultLanguage: DEFAULT_LANGUAGE
  };
};

/**
 * Generate localized URL for a given path
 * @param {string} path - Base path (e.g., '/about')
 * @param {string} lang - Target language
 * @returns {string} - Localized path
 */
export const getLocalizedPath = (path, lang) => {
  // Remove any existing language prefix
  const cleanPath = path.replace(/^\/(fr|en|es|de)/, '');
  const normalizedPath = cleanPath || '/';
  
  if (lang === DEFAULT_LANGUAGE) {
    return normalizedPath;
  }
  
  return normalizedPath === '/' ? `/${lang}` : `/${lang}${normalizedPath}`;
};

/**
 * LanguageSwitcher component for changing languages
 */
export const LanguageSwitcher = ({ className = '' }) => {
  const { i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const { currentLang } = useLanguage();
  
  const handleLanguageChange = (newLang) => {
    // Get current path without language prefix
    const pathSegments = location.pathname.split('/').filter(Boolean);
    const hasLangPrefix = SUPPORTED_LANGUAGES.includes(pathSegments[0]);
    const basePath = hasLangPrefix 
      ? '/' + pathSegments.slice(1).join('/') || '/'
      : location.pathname;
    
    // Generate new path
    const newPath = getLocalizedPath(basePath, newLang);
    
    // Change i18n language
    i18n.changeLanguage(newLang);
    
    // Navigate to new path
    navigate(newPath + location.search);
  };
  
  const languages = [
    { code: 'fr', label: 'FR', flag: '🇫🇷' },
    { code: 'en', label: 'EN', flag: '🇬🇧' },
    { code: 'es', label: 'ES', flag: '🇪🇸' },
    { code: 'de', label: 'DE', flag: '🇩🇪' }
  ];
  
  return (
    <div className={`language-switcher flex items-center gap-1 ${className}`}>
      {languages.map(({ code, label, flag }) => (
        <button
          key={code}
          onClick={() => handleLanguageChange(code)}
          className={`px-2 py-1 text-sm rounded transition-colors ${
            currentLang === code 
              ? 'bg-blue-600 text-white' 
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
          aria-label={`Switch to ${label}`}
          data-testid={`lang-switch-${code}`}
        >
          <span className="mr-1">{flag}</span>
          {label}
        </button>
      ))}
    </div>
  );
};

export default LanguageRoute;
