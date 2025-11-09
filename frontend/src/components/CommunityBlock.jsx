import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import useTheme from '../hooks/useTheme';
import './CommunityBlock.css';

const CommunityBlock = () => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();

  return (
    <div className={`community-block ${theme}`}>
      <div className="community-content">
        <div className="community-text">
          <h2>🧑‍🧒‍🧒 {t('join_community')}</h2>
          <p>{t('community_description')}</p>
          <button 
            className="discover-blog-btn"
            onClick={() => navigate('/blog')}
          >
            📰 {t('discover_blog')}
          </button>
        </div>
        <div className="community-image">
          {/* Placeholder for Unsplash image */}
          <div className="image-placeholder">
            🌍
          </div>
        </div>
      </div>
    </div>
  );
};

export default CommunityBlock;
