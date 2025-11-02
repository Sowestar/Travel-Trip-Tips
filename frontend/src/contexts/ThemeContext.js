import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within ThemeProvider');
  }
  return context;
};

export const ThemeProvider = ({ children }) => {
  // Modes: 'light', 'dark', 'auto'
  const [themeMode, setThemeMode] = useState(() => {
    const saved = localStorage.getItem('themePreference');
    return saved || 'auto';
  });

  // Actual applied theme: 'light' or 'dark'
  const [appliedTheme, setAppliedTheme] = useState('light');

  // Detect system preference
  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    const handleChange = () => {
      if (themeMode === 'auto') {
        setAppliedTheme(mediaQuery.matches ? 'dark' : 'light');
      }
    };

    handleChange(); // Initial check
    mediaQuery.addEventListener('change', handleChange);
    
    return () => mediaQuery.removeEventListener('change', handleChange);
  }, [themeMode]);

  // Apply theme to DOM
  useEffect(() => {
    const theme = themeMode === 'auto' ? appliedTheme : themeMode;
    document.documentElement.setAttribute('data-theme', theme);
    document.documentElement.classList.remove('light', 'dark');
    document.documentElement.classList.add(theme);
  }, [themeMode, appliedTheme]);

  // Change theme mode
  const setTheme = (mode) => {
    setThemeMode(mode);
    localStorage.setItem('themePreference', mode);
    
    if (mode !== 'auto') {
      setAppliedTheme(mode);
    } else {
      const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
      setAppliedTheme(mediaQuery.matches ? 'dark' : 'light');
    }
  };

  const value = {
    themeMode,
    appliedTheme: themeMode === 'auto' ? appliedTheme : themeMode,
    setTheme,
    isDark: (themeMode === 'auto' ? appliedTheme : themeMode) === 'dark'
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};
