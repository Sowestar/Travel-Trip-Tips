import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import useTheme from '../hooks/useTheme';
import './BlogCard.css';

const BlogCard = ({ article }) => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();

  const getExcerpt = (content, maxLength = 150) => {
    // Remove HTML tags for excerpt
    const textOnly = content.replace(/<[^>]*>/g, '').replace(/\s+/g, ' ').trim();
    if (textOnly.length <= maxLength) return textOnly;
    return textOnly.substring(0, maxLength) + '...';
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    // Map i18n language codes to locale strings
    const localeMap = {
      'fr': 'fr-FR',
      'en': 'en-US',
      'es': 'es-ES',
      'de': 'de-DE'
    };
    const locale = localeMap[i18n.language] || 'fr-FR';
    return date.toLocaleDateString(locale, {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const handleReadMore = () => {
    // 🔒 SEO: Use slug for navigation (canonical URL)
    const urlIdentifier = article.slug || article.id;
    navigate(`/blog/${urlIdentifier}`);
  };

  // Generate a gradient placeholder based on category
  const getCategoryGradient = (category) => {
    const gradients = {
      nature: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      culture: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      gastronomie: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      adventure: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
      default: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
    };
    return gradients[category?.toLowerCase()] || gradients.default;
  };

  return (
    <div className={`blog-card ${theme}`}>
      {/* Image or Placeholder */}
      <div className="blog-card-image">
        {(article.images && article.images.length > 0) || article.image_url ? (
          <img 
            src={article.images?.[0] || article.image_url} 
            alt={article.image_alt || article.title}
            loading="lazy"
          />
        ) : (
          <div 
            className="blog-card-placeholder"
            style={{ background: getCategoryGradient(article.category) }}
          >
            <div className="placeholder-content">
              <div className="placeholder-icon">📰</div>
              <div className="placeholder-text">{t(article.category)}</div>
            </div>
          </div>
        )}
        {article.is_premium && (
          <div className="premium-badge">
            ✨ {t('premium_contributor')}
          </div>
        )}
      </div>

      {/* Content */}
      <div className="blog-card-content">
        {/* Category Badge */}
        <div className="blog-card-category">
          {t(`category.${article.category}`)}
        </div>

        {/* Title */}
        <h3 className="blog-card-title">{article.title}</h3>

        {/* Excerpt */}
        <p className="blog-card-excerpt">
          {getExcerpt(article.content)}
        </p>

        {/* Meta */}
        <div className="blog-card-meta">
          <span className="author">
            {t('by_author')} {article.author_name}
          </span>
          <span className="date">
            {formatDate(article.created_at)}
          </span>
        </div>

        {/* Read More Button */}
        <button 
          className="read-more-btn"
          onClick={handleReadMore}
        >
          {t('read_more')} →
        </button>
      </div>
    </div>
  );
};

export default BlogCard;
