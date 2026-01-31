import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import useTheme from '../hooks/useTheme';
import { useFeedback } from '../contexts/FeedbackContext';
import { getBlogUrl } from './BlogRedirect';
import SocialFollowLinks from './SocialFollowLinks';
import './GlobalFooter.css';

const GlobalFooter = () => {
  const { theme } = useTheme();
  const { t } = useTranslation();
  const { openFeedbackModal } = useFeedback();
  const currentYear = new Date().getFullYear();

  return (
    <footer className={`global-footer ${theme}`} data-testid="global-footer">
      <div className="footer-content">
        {/* Social Follow Links */}
        <div className="footer-social">
          <SocialFollowLinks variant="footer" showLabels={false} />
        </div>
        
        <p className="footer-copyright">
          © {currentYear} Travel Trip N Tips
        </p>
        <nav className="footer-links" aria-label="Site navigation">
          <Link to="/about">{t('footer.about', 'About')}</Link>
          <span>·</span>
          <button 
            onClick={openFeedbackModal} 
            className="footer-contact-btn"
            data-testid="footer-contact-btn"
          >
            {t('footer.contact', 'Contact')}
          </button>
          <span>·</span>
          <a 
            href={getBlogUrl()} 
            target="_blank" 
            rel="noopener noreferrer"
            data-testid="footer-blog-link"
          >
            {t('footer.blog', 'Blog')}
          </a>
          <span>·</span>
          <Link to="/privacy">{t('footer.privacy', 'Privacy')}</Link>
          <span>·</span>
          <Link to="/terms">{t('footer.terms', 'Terms')}</Link>
          <span>·</span>
          <Link to="/legal">{t('footer.legal', 'Legal')}</Link>
        </nav>
      </div>
    </footer>
  );
};

export default GlobalFooter;
