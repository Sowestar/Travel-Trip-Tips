import React, { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Globe, ArrowRight } from 'lucide-react';
import axios from 'axios';
import useTheme from '../hooks/useTheme';
import { getBlogUrl } from './BlogRedirect';
import './CommunityBlock.css';

const CommunityBlock = () => {
  const { t, i18n } = useTranslation();
  const { theme } = useTheme();
  const [latest, setLatest] = useState([]);
  const [loading, setLoading] = useState(true);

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
      } finally {
        setLoading(false);
      }
    };
    loadLatest();
  }, [i18n.language]);

  return (
    <div className={`community-block-apple ${theme}`}>
      <div className="community-card-apple">
        <div className="community-header-apple">
          <div className="community-icon-wrapper">
            <Globe className="community-icon" />
          </div>
          <h2 className="community-title-apple">{t('join_community')}</h2>
          <p className="community-description-apple">{t('community_description')}</p>
        </div>

        {loading ? (
          <div className="community-loading">
            <div className="loading-spinner"></div>
          </div>
        ) : latest && latest.length > 0 ? (
          <div className="community-articles-apple">
            {latest.map((article, index) => (
              <a 
                key={article.id} 
                className="article-miniature-apple"
                href={getBlogUrl(article.slug || article.id)}
                target="_blank"
                rel="noopener noreferrer"
              >
                <div className="article-thumb-apple">
                  {article.images && article.images.length > 0 ? (
                    <img src={article.images[0]} alt={article.title} loading="lazy" />
                  ) : (
                    <div className="thumb-placeholder-apple">📰</div>
                  )}
                </div>
                <div className="article-content-apple">
                  <div className="article-title-apple">{article.title}</div>
                  <div className="article-meta-apple">
                    {article.destination || article.category}
                  </div>
                </div>
                <ArrowRight className="article-arrow" />
              </a>
            ))}
          </div>
        ) : (
          <div className="community-empty-apple">{t('no_articles_yet')}</div>
        )}

        <a 
          className="discover-blog-btn-apple"
          href={getBlogUrl()}
          target="_blank"
          rel="noopener noreferrer"
        >
          {t('discover_blog')}
          <ArrowRight className="btn-icon" />
        </a>
      </div>
    </div>
  );
};

export default CommunityBlock;
