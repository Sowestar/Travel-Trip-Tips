import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import { Calendar, User, MapPin, Loader, Share2, Link as LinkIcon } from 'lucide-react';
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
import NavigationBar from '../components/NavigationBar';
import AdSenseBlock from '../components/ui/AdSenseBlock';
import useTheme from '../hooks/useTheme';
import './BlogDetailPage.css';

const getUserSession = () => {
  let session = localStorage.getItem('user_session');
  if (!session) {
    session = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('user_session', session);
  }
  return session;
};

const BlogDetailPage = () => {
  const { articleId } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0 });
  const userSession = getUserSession();

  useEffect(() => {
    const loadUserStatus = async () => {
      try {
        const API = process.env.REACT_APP_BACKEND_URL;
        const res = await axios.get(`${API}/api/credits/balance/${userSession}`);
        setUserStatus({ is_premium: !!res.data.is_premium, ttt_balance: res.data.ttt_balance || 0 });
      } catch (e) {
        setUserStatus({ is_premium: false, ttt_balance: 0 });
      }
    };
    if (userSession) loadUserStatus();
  }, [userSession]);

  // 🔒 SEO: Check if identifier is a UUID (not a slug)
  const isUuidIdentifier = (s) => {
    const uuidPattern = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    const hexPattern = /^[0-9a-f]{24,}$/i;
    return uuidPattern.test(s) || hexPattern.test(s);
  };

  useEffect(() => {
    // 🔒 SEO: If URL contains a UUID, redirect via server-side 301
    // This ensures Google sees a proper HTTP redirect, not JavaScript
    if (isUuidIdentifier(articleId)) {
      const API = process.env.REACT_APP_BACKEND_URL;
      // Navigate to server endpoint that returns 301 redirect
      window.location.href = `${API}/api/blog/seo-redirect/${articleId}`;
      return;
    }
    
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
        const post = response.data.post;
        
        setArticle(post);
        
        // Update SEO meta tags
        updateSEOTags(post);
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
  
  const updateSEOTags = (post) => {
    const baseUrl = 'https://traveltripntips.com';
    const canonicalUrl = post.canonical_url || `${baseUrl}/blog/${post.slug || post.id}`;
    const mainImage = post.image_urls?.[0] || post.images?.[0] || `${baseUrl}/og-image.jpg`;
    const description = post.meta_description || (post.content?.replace(/<[^>]+>/g, '').substring(0, 160) + '...');
    
    // Update title
    document.title = `${post.title} | Travel Trip N Tips`;
    
    // Update canonical
    let canonical = document.querySelector("link[rel='canonical']");
    if (!canonical) {
      canonical = document.createElement('link');
      canonical.setAttribute('rel', 'canonical');
      document.head.appendChild(canonical);
    }
    canonical.setAttribute('href', canonicalUrl);
    
    // Update meta tags
    const metaTags = {
      'description': description,
      'robots': 'index, follow, max-image-preview:large'
    };
    const ogTags = {
      'og:type': 'article',
      'og:title': post.title,
      'og:description': description,
      'og:image': mainImage,
      'og:url': canonicalUrl,
      'article:published_time': post.created_at,
      'article:author': post.author_name || 'TTT Community'
    };
    const twitterTags = {
      'twitter:card': 'summary_large_image',
      'twitter:title': post.title,
      'twitter:description': description,
      'twitter:image': mainImage
    };
    
    Object.entries(metaTags).forEach(([name, content]) => {
      let el = document.querySelector(`meta[name="${name}"]`);
      if (!el) { el = document.createElement('meta'); el.setAttribute('name', name); document.head.appendChild(el); }
      el.setAttribute('content', content);
    });
    
    Object.entries(ogTags).forEach(([property, content]) => {
      let el = document.querySelector(`meta[property="${property}"]`);
      if (!el) { el = document.createElement('meta'); el.setAttribute('property', property); document.head.appendChild(el); }
      el.setAttribute('content', content);
    });
    
    Object.entries(twitterTags).forEach(([name, content]) => {
      let el = document.querySelector(`meta[name="${name}"]`);
      if (!el) { el = document.createElement('meta'); el.setAttribute('name', name); document.head.appendChild(el); }
      el.setAttribute('content', content);
    });
  };

  useEffect(() => {
    // Canonical is now handled in updateSEOTags
  }, [articleId]);

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString(i18n.language, {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  // Get canonical share URL (always use slug-based URL)
  const getShareUrl = () => {
    if (article?.canonical_url) return article.canonical_url;
    const baseUrl = 'https://traveltripntips.com';
    return `${baseUrl}/blog/${article?.slug || articleId}`;
  };

  const handleNativeShare = () => {
    const url = getShareUrl();
    if (navigator.share) {
      navigator.share({ title: article.title, text: article.title, url }).catch(() => {});
    } else {
      navigator.clipboard.writeText(url);
      alert(t('link_copied'));
    }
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
      {/* JSON-LD Schema.org for BlogPosting */}
      {article && (
        <script type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify({
            '@context': 'https://schema.org',
            '@type': 'BlogPosting',
            headline: article.title,
            articleBody: article.content,
            inLanguage: article.language || i18n.language,
            datePublished: article.created_at,
            dateModified: article.updated_at || article.created_at,
            mainEntityOfPage: getShareUrl(),
            image: (article.images && article.images.length > 0) ? article.images : (article.image_url ? [article.image_url] : undefined),
            author: { '@type': 'Person', name: article.author_name || 'TTT Community' },
            publisher: { '@type': 'Organization', name: 'Travel Trip N Tips', logo: { '@type': 'ImageObject', url: 'https://traveltripntips.com/logo-ttt.png' } },
          }) }}
        />
      )}

      {/* Simple header with only a share button as per request (no page-level back) */}
      <div className="blog-detail-header justify-end">
        <button onClick={handleNativeShare} className="share-button" aria-label={t('share')}>
          <Share2 className="h-5 w-5" />
        </button>
      </div>

      {/* Article Container */}
      <article className="blog-detail-container">
        {/* Hero Image or Placeholder */}
        {(article.images && article.images.length > 0) || article.image_url ? (
          <div className="blog-detail-hero">
            <img 
              src={article.images?.[0] || article.image_url} 
              alt={article.image_alt || article.title}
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
          <div className="category-badge">{t(article.category)}</div>

          {/* Title */}
          <h1 className="blog-detail-title">
            {article.title}
            {article.translated && (
              <span className="translation-badge">🌐 {t('translated')}</span>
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
          <div 
            className="blog-detail-body"
            dangerouslySetInnerHTML={{ __html: article.content }}
          />

          {/* Additional Images */}
          {article.images && article.images.length > 1 && (
            <div className="blog-detail-gallery">
              <h3>{t('more_photos')}</h3>
              <div className="gallery-grid">
                {article.images.slice(1).map((imageUrl, index) => (
                  <div key={index} className="gallery-item">
                    <img src={imageUrl} alt={`${article.title} - ${index + 2}`} loading="lazy" />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Link back to main app for SEO linking */}
          <div className="blog-detail-author" style={{marginTop:'24px'}}>
            <h3>{t('discover_more')}</h3>
            <p>
              <a href="/" className="btn-secondary">🌍 {t('go_to_ttt_app')}</a>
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
              <FacebookShareButton url={getShareUrl()} quote={article.title} className="social-share-btn">
                <div className="share-btn-content facebook"><FacebookIcon size={32} round /><span>Facebook</span></div>
              </FacebookShareButton>
              <TwitterShareButton url={getShareUrl()} title={article.title} className="social-share-btn">
                <div className="share-btn-content twitter"><TwitterIcon size={32} round /><span>Twitter</span></div>
              </TwitterShareButton>
              <WhatsappShareButton url={getShareUrl()} title={article.title} className="social-share-btn">
                <div className="share-btn-content whatsapp"><WhatsappIcon size={32} round /><span>WhatsApp</span></div>
              </WhatsappShareButton>
              <EmailShareButton url={getShareUrl()} subject={article.title} body={`${t('check_out_article')}: ${article.title}`} className="social-share-btn">
                <div className="share-btn-content email"><EmailIcon size={32} round /><span>Email</span></div>
              </EmailShareButton>
              <TelegramShareButton url={getShareUrl()} title={article.title} className="social-share-btn">
                <div className="share-btn-content telegram"><TelegramIcon size={32} round /><span>Telegram</span></div>
              </TelegramShareButton>
              <button onClick={() => { navigator.clipboard.writeText(getShareUrl()); alert(t('copy_link')); }} className="social-share-btn">
                <div className="share-btn-content copy-link"><div className="icon-wrapper"><LinkIcon className="h-8 w-8" /></div><span>{t('copy_link')}</span></div>
              </button>
            </div>
          </div>

          {/* In-article AdSense at bottom of article */}
          <div className="blog-detail-inarticle-ad">
            <AdSenseBlock
              blockId="inarticle_tips"
              blockName="Conseils Exclusifs In-Article"
              slot="2422105667"
              format="fluid"
              layout="in-article"
              fullWidthResponsive={false}
              style={{ textAlign: 'center', marginTop: '24px' }}
            />
          </div>

          {/* Back to Blog */}
          <div className="blog-detail-footer">
            <button onClick={() => navigate('/blog')} className="btn-primary">{t('back_to_blog')}</button>
          </div>
        </div>
      </article>

      {/* Bottom Navigation - provide the single back control */}
      <NavigationBar userSession={userSession} userStatus={userStatus} />
    </div>
  );
};

export default BlogDetailPage;
