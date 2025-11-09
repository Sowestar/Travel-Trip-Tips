import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import { ArrowLeft, Calendar, User, MapPin, Loader, Share2, Facebook, Twitter, Mail, Link as LinkIcon } from 'lucide-react';
import { 
  FacebookShareButton, 
  TwitterShareButton, 
  WhatsappShareButton, 
  EmailShareButton,
  TelegramShareButton,
  FacebookIcon,
  TwitterIcon,
  WhatsappIcon,
  EmailIcon,
  TelegramIcon
} from 'react-share';
import useTheme from '../hooks/useTheme';
import './BlogDetailPage.css';

const BlogDetailPage = () => {
  const { articleId } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadArticle();
  }, [articleId, i18n.language]);

  const loadArticle = async () => {
    try {
      setLoading(true);
      const API = process.env.REACT_APP_BACKEND_URL;
      const response = await axios.get(
        `${API}/api/blog/${articleId}?language=${i18n.language}`
      );
      
      if (response.data.success) {
        setArticle(response.data.post);
      } else {
        setError('Article not found');
      }
    } catch (error) {
      console.error('Error loading article:', error);
      setError('Failed to load article');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString(i18n.language, {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const handleShare = () => {
    const url = window.location.href;
    if (navigator.share) {
      navigator.share({
        title: article.title,
        text: article.title,
        url: url
      }).catch(err => console.log('Error sharing:', err));
    } else {
      navigator.clipboard.writeText(url);
      alert(t('link_copied'));
    }
  };

  const handleInstagramShare = () => {
    const url = window.location.href;
    navigator.clipboard.writeText(url);
    alert(t('instagram_share_instruction'));
  };

  const handleTikTokShare = () => {
    const url = window.location.href;
    navigator.clipboard.writeText(url);
    alert(t('tiktok_share_instruction'));
  };

  const handleSnapchatShare = () => {
    const url = window.location.href;
    navigator.clipboard.writeText(url);
    alert(t('snapchat_share_instruction'));
  };

  if (loading) {
    return (
      <div className={`blog-detail-page ${theme}`}>
        <div className="loading-container">
          <Loader className="h-8 w-8 animate-spin" />
          <p>{t('loading')}</p>
        </div>
      </div>
    );
  }

  if (error || !article) {
    return (
      <div className={`blog-detail-page ${theme}`}>
        <div className="error-container">
          <h2>{t('error')}</h2>
          <p>{error || t('article_not_found')}</p>
          <button onClick={() => navigate('/blog')} className="back-btn">
            {t('back_to_blog')}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className={`blog-detail-page ${theme}`}>
      {/* Header with back button */}
      <div className="blog-detail-header">
        <button onClick={() => navigate('/blog')} className="back-button">
          <ArrowLeft className="h-5 w-5" />
          <span>{t('back')}</span>
        </button>
        
        <button onClick={handleShare} className="share-button">
          <Share2 className="h-5 w-5" />
        </button>
      </div>

      {/* Article Container */}
      <article className="blog-detail-container">
        {/* Hero Image or Placeholder */}
        {article.image_urls && article.image_urls.length > 0 ? (
          <div className="blog-detail-hero">
            <img 
              src={article.image_urls[0]} 
              alt={article.title}
              className="blog-detail-hero-image"
            />
          </div>
        ) : (
          <div className="blog-detail-hero blog-detail-hero-placeholder">
            <div className="hero-placeholder-content">
              <div className="hero-placeholder-icon">🌍</div>
              <h2>{article.destination}</h2>
              <p>{t(article.category)}</p>
            </div>
          </div>
        )}

        {/* Article Header */}
        <div className="blog-detail-content">
          {/* Category Badge */}
          <div className="category-badge">
            {t(article.category)}
          </div>

          {/* Title */}
          <h1 className="blog-detail-title">
            {article.title}
            {article.translated && (
              <span className="translation-badge">
                🌐 {t('translated')}
              </span>
            )}
          </h1>

          {/* Meta Information */}
          <div className="blog-detail-meta">
            <div className="meta-item">
              <User className="h-4 w-4" />
              <span>{article.author_name}</span>
            </div>
            
            <div className="meta-item">
              <Calendar className="h-4 w-4" />
              <span>{formatDate(article.created_at)}</span>
            </div>
            
            <div className="meta-item">
              <MapPin className="h-4 w-4" />
              <span>{article.destination}</span>
            </div>
          </div>

          {/* Article Content */}
          <div className="blog-detail-body">
            {article.content.split('\n').map((paragraph, index) => (
              paragraph.trim() && (
                <p key={index} className="blog-paragraph">
                  {paragraph}
                </p>
              )
            ))}
          </div>

          {/* Additional Images */}
          {article.image_urls && article.image_urls.length > 1 && (
            <div className="blog-detail-gallery">
              <h3>{t('more_photos')}</h3>
              <div className="gallery-grid">
                {article.image_urls.slice(1).map((imageUrl, index) => (
                  <div key={index} className="gallery-item">
                    <img 
                      src={imageUrl} 
                      alt={`${article.title} - ${index + 2}`}
                      loading="lazy"
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Author Info */}
          <div className="blog-detail-author">
            <h3>{t('about_author')}</h3>
            <p>
              <strong>{article.author_name}</strong> - {t('travel_enthusiast')}
            </p>
          </div>

          {/* Social Share Section */}
          <div className="blog-detail-share-section">
            <h3>{t('share_article')}</h3>
            <p>{t('share_article_description')}</p>
            <div className="social-share-buttons">
              <FacebookShareButton 
                url={window.location.href}
                quote={article.title}
                className="social-share-btn"
              >
                <div className="share-btn-content facebook">
                  <FacebookIcon size={32} round />
                  <span>Facebook</span>
                </div>
              </FacebookShareButton>

              <TwitterShareButton 
                url={window.location.href}
                title={article.title}
                className="social-share-btn"
              >
                <div className="share-btn-content twitter">
                  <TwitterIcon size={32} round />
                  <span>Twitter</span>
                </div>
              </TwitterShareButton>

              <WhatsappShareButton 
                url={window.location.href}
                title={article.title}
                className="social-share-btn"
              >
                <div className="share-btn-content whatsapp">
                  <WhatsappIcon size={32} round />
                  <span>WhatsApp</span>
                </div>
              </WhatsappShareButton>

              <EmailShareButton 
                url={window.location.href}
                subject={article.title}
                body={`${t('check_out_article')}: ${article.title}`}
                className="social-share-btn"
              >
                <div className="share-btn-content email">
                  <EmailIcon size={32} round />
                  <span>Email</span>
                </div>
              </EmailShareButton>

              <button 
                onClick={handleShare}
                className="social-share-btn"
              >
                <div className="share-btn-content copy-link">
                  <div className="icon-wrapper">
                    <LinkIcon className="h-8 w-8" />
                  </div>
                  <span>{t('copy_link')}</span>
                </div>
              </button>
            </div>
          </div>

          {/* Back to Blog */}
          <div className="blog-detail-footer">
            <button onClick={() => navigate('/blog')} className="btn-primary">
              {t('back_to_blog')}
            </button>
          </div>
        </div>
      </article>
    </div>
  );
};

export default BlogDetailPage;
