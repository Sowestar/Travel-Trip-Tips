import { useState, useEffect } from 'react';

export const useTheme = () => {
  const [theme, setTheme] = useState('light');
  const [systemPreference, setSystemPreference] = useState('light');

  useEffect(() => {
    // Détection automatique du thème système
    const detectSystemTheme = () => {
      if (window.matchMedia) {
        const darkModeQuery = window.matchMedia('(prefers-color-scheme: dark)');
        const prefersDark = darkModeQuery.matches;
        const detectedTheme = prefersDark ? 'dark' : 'light';
        
        setSystemPreference(detectedTheme);
        
        // Vérifier s'il y a une préférence utilisateur sauvegardée
        const savedTheme = localStorage.getItem('ttt-theme-preference');
        
        if (savedTheme && (savedTheme === 'light' || savedTheme === 'dark')) {
          setTheme(savedTheme);
        } else {
          // Utiliser le thème système par défaut
          setTheme(detectedTheme);
        }
      }
    };

    // Écouter les changements de thème système
    const darkModeQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    const handleThemeChange = (e) => {
      const newSystemTheme = e.matches ? 'dark' : 'light';
      setSystemPreference(newSystemTheme);
      
      // Si pas de préférence utilisateur, suivre le système
      const savedTheme = localStorage.getItem('ttt-theme-preference');
      if (!savedTheme) {
        setTheme(newSystemTheme);
      }
    };

    detectSystemTheme();
    
    if (darkModeQuery.addEventListener) {
      darkModeQuery.addEventListener('change', handleThemeChange);
    } else {
      // Support pour navigateurs plus anciens
      darkModeQuery.addListener(handleThemeChange);
    }

    return () => {
      if (darkModeQuery.removeEventListener) {
        darkModeQuery.removeEventListener('change', handleThemeChange);
      } else {
        darkModeQuery.removeListener(handleThemeChange);
      }
    };
  }, []);

  // Fonction pour changer le thème manuellement (toggle futur)
  const toggleTheme = () => {
    const newTheme = theme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
    localStorage.setItem('ttt-theme-preference', newTheme);
  };

  // Fonction pour revenir au thème système
  const useSystemTheme = () => {
    localStorage.removeItem('ttt-theme-preference');
    setTheme(systemPreference);
  };

  // Appliquer les classes CSS au body
  useEffect(() => {
    const body = document.body;
    
    // Supprimer toutes les classes de thème existantes
    body.classList.remove('theme-light', 'theme-dark');
    
    // Ajouter la classe appropriée
    body.classList.add(`theme-${theme}`);
    
    // Ajouter une propriété CSS custom pour faciliter les transitions
    body.style.setProperty('--current-theme', theme);
    
  }, [theme]);

  return {
    theme,
    systemPreference,
    toggleTheme,
    useSystemTheme,
    isDark: theme === 'dark',
    isLight: theme === 'light'
  };
};

export default useTheme;