import React from 'react';
import { Link } from 'react-router-dom';
import useTheme from '../hooks/useTheme';
import { useFeedback } from '../contexts/FeedbackContext';
import './GlobalFooter.css';

const GlobalFooter = () => {
  const { theme } = useTheme();
  const { openFeedbackModal } = useFeedback();
  const currentYear = new Date().getFullYear();

  return (
    <footer className={`global-footer ${theme}`}>
      <div className="footer-content">
        <p className="footer-copyright">
          © {currentYear} Travel Trip N Tips
        </p>
        <nav className="footer-links" aria-label="Site navigation">
          <Link to="/about">À propos</Link>
          <span>·</span>
          <button 
            onClick={openFeedbackModal} 
            className="footer-contact-btn"
            data-testid="footer-contact-btn"
          >
            Contact
          </button>
          <span>·</span>
          <Link to="/blog">Blog</Link>
          <span>·</span>
          <Link to="/privacy">Confidentialité</Link>
          <span>·</span>
          <Link to="/terms">CGU</Link>
          <span>·</span>
          <Link to="/legal">Mentions légales</Link>
        </nav>
      </div>
    </footer>
  );
};

export default GlobalFooter;
