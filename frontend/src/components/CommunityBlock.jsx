import React, { useEffect, useState, useCallback } from 'react';
import { useTranslation } from 'react-i18next';
import { Globe, ArrowRight, ExternalLink } from 'lucide-react';
import axios from 'axios';
import useTheme from '../hooks/useTheme';
import { getBlogUrl } from './BlogRedirect';
import './CommunityBlock.css';

// Use internal proxy to avoid CORS issues
const BLOG_PROXY_URL = `${process.env.REACT_APP_BACKEND_URL}/api/blog-preview`;

const CommunityBlock = () => {
  const { t, i18n } = useTranslation();
  const { theme } = useTheme();
  const [latest, setLatest] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadLatest = useCallback(async () => {
    try {
      // Use internal proxy to avoid CORS issues
      const lang = i18n.language || 'fr';
      const res = await axios.get(`${BLOG_PROXY_URL}?limit=2&lang=${lang}`, {
        timeout: 10000,
        headers: { 'Accept': 'application/json' }
      });
      
      // Standardized JSON contract: { ok, empty, posts, error }
      const { ok, posts } = res.data;
      
      if (ok && posts && posts.length > 0) {
        const transformedArticles = posts.map(article => ({
          id: article.slug || article.id,
          slug: article.slug,
          title: article.title,
          image: article.image,
          category: article.category || t('category_travel', 'Travel')
        }));
        setLatest(transformedArticles);
      } else {
        setLatest([]);
      }
    } catch (e) {
      console.log('Blog proxy error:', e.message);
      setLatest([]);
    } finally {
      setLoading(false);
    }
  }, [i18n.language, t]);

  // Reload when language changes
  useEffect(() => {
    loadLatest();
  }, [loadLatest]);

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
            {latest.map((article) => (
              <a 
                key={article.id} 
                className="article-miniature-apple"
                href={getBlogUrl(article.slug)}
                target="_blank"
                rel="noopener noreferrer"
              >
                <div className="article-thumb-apple">
                  {article.image ? (
                    <img src={article.image} alt={article.title} loading="lazy" />
                  ) : (
                    <div className="thumb-placeholder-apple">📰</div>
                  )}
                </div>
                <div className="article-content-apple">
                  <div className="article-title-apple">{article.title}</div>
                  <div className="article-meta-apple">
                    {article.category}
                  </div>
                </div>
                <ArrowRight className="article-arrow" />
              </a>
            ))}
          </div>
        ) : (
          <div className="community-empty-apple">
            <p style={{ marginBottom: '12px' }}>{t('discover_new_blog', 'Découvrez notre nouveau blog voyage !')}</p>
          </div>
        )}

        <a 
          className="discover-blog-btn-apple"
          href={getBlogUrl()}
          target="_blank"
          rel="noopener noreferrer"
        >
          {t('discover_blog')}
          <ExternalLink className="btn-icon" style={{ width: '16px', height: '16px' }} />
        </a>
      </div>
    </div>
  );
};

export default CommunityBlock;
