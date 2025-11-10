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

          {/* Article ID (discreet) */}
          <div className="blog-detail-article-id">
            <small>Article ID: <code>{article.id}</code></small>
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

              <TelegramShareButton 
                url={window.location.href}
                title={article.title}
                className="social-share-btn"
              >
                <div className="share-btn-content telegram">
                  <TelegramIcon size={32} round />
                  <span>Telegram</span>
                </div>
              </TelegramShareButton>

              <button 
                onClick={handleInstagramShare}
                className="social-share-btn"
              >
                <div className="share-btn-content instagram">
                  <div className="icon-wrapper instagram-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                      <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
                    </svg>
                  </div>
                  <span>Instagram</span>
                </div>
              </button>

              <button 
                onClick={handleTikTokShare}
                className="social-share-btn"
              >
                <div className="share-btn-content tiktok">
                  <div className="icon-wrapper tiktok-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                      <path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-5.2 1.74 2.89 2.89 0 0 1 2.31-4.64 2.93 2.93 0 0 1 .88.13V9.4a6.84 6.84 0 0 0-1-.05A6.33 6.33 0 0 0 5 20.1a6.34 6.34 0 0 0 10.86-4.43v-7a8.16 8.16 0 0 0 4.77 1.52v-3.4a4.85 4.85 0 0 1-1-.1z"/>
                    </svg>
                  </div>
                  <span>TikTok</span>
                </div>
              </button>

              <button 
                onClick={handleSnapchatShare}
                className="social-share-btn"
              >
                <div className="share-btn-content snapchat">
                  <div className="icon-wrapper snapchat-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                      <path d="M12.206.793c.99 0 4.347.276 5.93 3.821.529 1.193.403 3.219.299 4.847l-.003.06c-.012.18-.022.345-.03.51.075.045.203.09.401.09.3 0 .605-.153.605-.153.376-.223.867-.348 1.342-.348.585 0 1.008.164 1.008.617 0 .437-.42.754-1.228.754-.195 0-.407-.025-.614-.049-.023-.003-.047-.006-.071-.008.565.713 1.289 1.398 2.14 1.398.376 0 .704-.154.704-.617 0-.3-.254-.585-.585-.585-.074 0-.15.015-.226.03-.076.015-.154.03-.228.03-.285 0-.512-.15-.645-.48-.076-.195-.045-.42-.015-.645.045-.33.09-.66-.015-.93-.21-.54-.765-.795-1.357-.795-.362 0-.764.09-1.11.18-.255.06-.51.135-.735.195l-.016-.585c0-1.035-.045-1.875.015-2.715.105-1.065.33-1.935.66-2.61C17.01 1.508 14.655.793 12.206.793c-1.8 0-4.077.465-5.31 2.25-.225.33-.42.735-.525 1.155-.21.855-.195 1.83-.18 2.79l.015.585c-.225-.06-.48-.135-.735-.195-.345-.09-.75-.18-1.11-.18-.593 0-1.148.255-1.358.795-.105.27-.06.6-.015.93.03.225.06.45-.015.645-.135.33-.36.48-.645.48-.075 0-.15-.015-.228-.03-.075-.015-.15-.03-.226-.03-.33 0-.585.285-.585.585 0 .463.33.617.705.617.855 0 1.575-.685 2.14-1.398-.024.003-.048.006-.07.008-.208.025-.42.049-.615.049-.81 0-1.23-.315-1.23-.754 0-.45.42-.615 1.005-.615.48 0 .975.12 1.35.345 0 0 .3.15.6.15.195 0 .33-.045.405-.09-.015-.165-.015-.33-.03-.51l-.003-.06c-.105-1.628-.24-3.654.3-4.847C7.86 1.068 11.205.793 12.206.793zm5.7 13.854c-.42.15-.705.15-1.005.15-.84 0-1.38-.375-1.845-.735-.345-.27-.645-.48-1.08-.48-.435 0-.735.21-1.08.48-.465.36-1.005.735-1.845.735-.3 0-.585 0-1.005-.15-.105-.03-.225-.06-.375-.105l-.03.015c-.015.06-.03.135-.045.21-.06.3-.12.6-.24.885-.105.24-.15.375-.15.51 0 .195.15.345.405.48.585.27 1.095.51 1.095 1.125 0 .735-1.08 1.125-2.145 1.125-.915 0-1.605-.345-1.605-.885 0-.225.12-.42.375-.585.18-.12.375-.21.555-.3.105-.06.225-.12.33-.18.075-.045.12-.075.135-.105-.015-.03-.015-.045-.015-.075-.045-.195-.09-.405-.135-.6-.045-.21-.075-.42-.12-.63l-.015-.06c-.015-.045-.03-.075-.045-.105-.105-.225-.24-.375-.42-.555-.195-.18-.42-.375-.66-.6-.705-.645-1.425-1.35-1.65-2.385-.135-.585-.045-1.065.27-1.47.225-.285.555-.45.945-.45.12 0 .24.015.36.045.765.165 1.38.45 1.875.66.09.045.18.075.27.105.09-.36.165-.735.225-1.125.09-.57.09-1.14.09-1.71 0-.645-.03-1.305.015-1.935.045-.735.135-1.395.33-2.01.375-1.14 1.065-1.92 2.04-2.28.675-.27 1.485-.39 2.355-.39 2.055 0 4.35.63 5.415 2.97.36.795.555 1.68.6 2.67.03.645.015 1.29.015 1.95 0 .57 0 1.14.09 1.71.06.39.135.765.225 1.125.09-.03.18-.06.27-.105.495-.21 1.11-.495 1.875-.66.12-.03.24-.045.36-.045.39 0 .72.165.945.45.315.405.405.885.27 1.47-.225 1.035-.945 1.74-1.65 2.385-.24.225-.465.42-.66.6-.18.18-.315.33-.42.555-.015.03-.03.06-.045.105l-.015.06c-.045.21-.075.42-.12.63-.045.195-.09.405-.135.6 0 .03 0 .045-.015.075.015.03.06.06.135.105.105.06.225.12.33.18.18.09.375.18.555.3.255.165.375.36.375.585 0 .54-.69.885-1.605.885-1.065 0-2.145-.39-2.145-1.125 0-.615.51-.855 1.095-1.125.255-.135.405-.285.405-.48 0-.135-.045-.27-.15-.51-.12-.285-.18-.585-.24-.885-.015-.075-.03-.15-.045-.21l-.03-.015c-.15.045-.27.075-.375.105z"/>
                    </svg>
                  </div>
                  <span>Snapchat</span>
                </div>
              </button>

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
