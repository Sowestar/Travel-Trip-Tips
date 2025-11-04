import React from 'react';
import { Link } from 'react-router-dom';
import useTheme from '../hooks/useTheme';
import './GlobalFooter.css';

const GlobalFooter = () => {
  const { theme } = useTheme();
  const currentYear = new Date().getFullYear();

  return (
    <footer className={`global-footer ${theme}`}>
      <div className="footer-content">
        <p className="footer-copyright">
          © {currentYear} TravelTripNTips
        </p>
        <nav className="footer-links" aria-label="Legal navigation">
          <Link to="/legal">Mentions légales</Link>
          <span>·</span>
          <Link to="/terms">Conditions d'utilisation</Link>
          <span>·</span>
          <Link to="/privacy">Politique de confidentialité</Link>
        </nav>
      </div>
    </footer>
  );
};

export default GlobalFooter;
