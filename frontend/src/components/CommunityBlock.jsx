import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import useTheme from '../hooks/useTheme';
import './CommunityBlock.css';

const CommunityBlock = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [latest, setLatest] = useState([]);

  useEffect(() => {
    const loadLatest = async () => {
      try {
        const API = process.env.REACT_APP_BACKEND_URL;
        const res = await axios.get(`${API}/api/blog/published?limit=2&language=${i18n.language}`);
        if (res.data && res.data.success) {
          setLatest(res.data.posts || []);
        }
      } catch (e) {
        setLatest([]);
      }
    };
    loadLatest();
  }, [i18n.language]);

  return (
    <div className={`community-block ${theme}`}>
      <div className="community-content">
        <div className="community-text">
          <h2>
            <span className="spinning-globe" aria-hidden>🌍</span> {t('join_community')}
          </h2>
          <p>{t('community_description')}</p>
          <button 
            className="discover-blog-btn"
            onClick={() => navigate('/blog')}
          >
            📰 {t('discover_blog')}
          </button>
        </div>
        <div className="community-latest">
          {latest && latest.length > 0 ? (
            <div className="latest-list">
              {latest.map((a) => (
                <button key={a.id} className="latest-item" onClick={() => navigate(`/blog/${a.id}`)}>
                  <div className="latest-thumb">
                    {a.images && a.images.length > 0 ? (
                      <img src={a.images[0]} alt={a.title} loading="lazy" />
                    ) : (
                      <div className="thumb-placeholder">🖼️</div>
                    )}
                  </div>
                  <div className="latest-info">
                    <div className="latest-title" title={a.title}>{a.title}</div>
                    <div className="latest-meta">{a.destination || a.category}</div>
                  </div>
                </button>
              ))}
            </div>
          ) : (
            <div className="latest-empty">{t('no_articles_yet')}</div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CommunityBlock;
