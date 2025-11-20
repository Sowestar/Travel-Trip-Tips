import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { PlusCircle, Loader, Search, X, Rss } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import BlogCard from '../components/BlogCard';
import NavigationBar from '../components/NavigationBar';
import AdSenseBlock from '../components/ui/AdSenseBlock';
import FeedbackModal from '../components/ui/FeedbackModal';
import SettingsModal from '../components/SettingsModal';
import OptimizedPremiumModal from '../components/ui/OptimizedPremiumModal';
import OptimizedTTTShopModal from '../components/ui/OptimizedTTTShopModal';
import './BlogPage.css';

const getUserSession = () => {
  let session = localStorage.getItem('user_session');
  if (!session) {
    session = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('user_session', session);
  }
  return session;
};

const BlogPage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0 });
  const [pagination, setPagination] = useState({ skip: 0, total: 0, hasMore: false });
  const [showRssMenu, setShowRssMenu] = useState(false);
  const [showCopyNotification, setShowCopyNotification] = useState(false);
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const userSession = getUserSession();

  useEffect(() => {
    loadArticles();
  }, [i18n.language]);

  // Close RSS menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (showRssMenu && !event.target.closest('.rss-container')) {
        setShowRssMenu(false);
      }
    };
    
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [showRssMenu]);

  useEffect(() => {
    // Load minimal status for NavigationBar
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

  const loadArticles = async (search = '', reset = true) => {
    try {
      if (reset) {
        setLoading(true);
      }
      const API = process.env.REACT_APP_BACKEND_URL;
      const skip = reset ? 0 : pagination.skip;
      let url = `${API}/api/blog/published?limit=50&skip=${skip}&language=${i18n.language}`;
      if (search) url += `&search=${encodeURIComponent(search)}`;
      const response = await axios.get(url);
      if (response.data.success) {
        if (reset) {
          setArticles(response.data.posts);
        } else {
          setArticles(prev => [...prev, ...response.data.posts]);
        }
        setPagination({
          skip: response.data.skip + response.data.count,
          total: response.data.total,
          hasMore: response.data.has_more
        });
      }
    } catch (error) {
      console.error('Error loading articles:', error);
    } finally {
      setLoading(false);
      setIsSearching(false);
      setLoadingMore(false);
    }
  };

  const loadMoreArticles = async () => {
    setLoadingMore(true);
    await loadArticles(searchQuery, false);
  };

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      setIsSearching(true);
      loadArticles(searchQuery);
    }
  };

  const handleClearSearch = () => {
    setSearchQuery('');
    loadArticles('', true);
  };

  const handleWriteClick = () => {
    if (!userSession) {
      alert(t('login_to_write'));
      return;
    }
    navigate('/share-experience');
  };

  // Insert AdSense block after each 3 articles
  const renderArticlesWithAds = () => {
    const result = [];
    const AD_INTERVAL = 3;
    articles.forEach((article, index) => {
      result.push(<BlogCard key={article.id} article={article} />);
      if ((index + 1) % AD_INTERVAL === 0 && index < articles.length - 1) {
        result.push(
          <div key={`ad-${index}`} className="article-ad-wrapper">
            <AdSenseBlock
              blockId="infeed_activity_list"
              blockName={`Blog Infeed Ad ${Math.floor((index + 1) / AD_INTERVAL)}`}
              slot="1384356162"
              format="fluid"
              layoutKey="-6t+ed+2i-1n-4w"
              fullWidthResponsive={false}
              style={{ margin: '16px 0' }}
            />
          </div>
        );
      }
    });
    return result;
  };

  const getRSSFeedURL = () => {
    const API = process.env.REACT_APP_BACKEND_URL;
    return `${API}/api/blog/rss.xml?language=${i18n.language}`;
  };

  const handleRssClick = (e) => {
    e.preventDefault();
    setShowRssMenu(!showRssMenu);
  };

  const copyRssUrl = async () => {
    const url = getRSSFeedURL();
    try {
      await navigator.clipboard.writeText(url);
      setShowCopyNotification(true);
      setTimeout(() => setShowCopyNotification(false), 3000);
    } catch (err) {
      // Fallback for browsers that don't support clipboard API
      const textArea = document.createElement('textarea');
      textArea.value = url;
      textArea.style.position = 'fixed';
      textArea.style.opacity = '0';
      document.body.appendChild(textArea);
      textArea.select();
      try {
        document.execCommand('copy');
        setShowCopyNotification(true);
        setTimeout(() => setShowCopyNotification(false), 3000);
      } catch (e) {
        console.error('Copy failed:', e);
      }
      document.body.removeChild(textArea);
    }
    setShowRssMenu(false);
  };

  const openRssInNewTab = () => {
    window.open(getRSSFeedURL(), '_blank');
    setShowRssMenu(false);
  };

  return (
    <div className={`blog-page ${theme}`}>
      <div className="blog-container">
        {/* Header */}
        <div className="blog-header">
          <h1>📰 {t('community_blog')}</h1>
          <p>{t('blog_description')}</p>
          
          {/* RSS Button - Apple Style with Menu */}
          <div className="rss-container">
            <button 
              onClick={handleRssClick}
              className="rss-button"
              aria-label={t('subscribe_to_rss', 'Subscribe')}
            >
              <Rss className="rss-icon" />
              <span className="rss-text">{t('subscribe_to_rss', { defaultValue: i18n.language === 'fr' ? 'S\'abonner' : i18n.language === 'es' ? 'Suscribirse' : i18n.language === 'de' ? 'Abonnieren' : 'Subscribe' })}</span>
            </button>
            
            {showRssMenu && (
              <div className="rss-menu">
                <button onClick={copyRssUrl} className="rss-menu-item">
                  <span className="rss-menu-icon">📋</span>
                  <span>{i18n.language === 'fr' ? 'Copier le lien RSS' : i18n.language === 'es' ? 'Copiar enlace RSS' : i18n.language === 'de' ? 'RSS-Link kopieren' : 'Copy RSS link'}</span>
                </button>
                <button onClick={openRssInNewTab} className="rss-menu-item">
                  <span className="rss-menu-icon">🔗</span>
                  <span>{i18n.language === 'fr' ? 'Ouvrir le flux RSS' : i18n.language === 'es' ? 'Abrir feed RSS' : i18n.language === 'de' ? 'RSS-Feed öffnen' : 'Open RSS feed'}</span>
                </button>
                <div className="rss-menu-divider"></div>
                <div className="rss-menu-info">
                  <small>{i18n.language === 'fr' ? 'Collez ce lien dans votre lecteur RSS favori (Feedly, Inoreader, etc.)' : i18n.language === 'es' ? 'Pegue este enlace en su lector RSS favorito (Feedly, Inoreader, etc.)' : i18n.language === 'de' ? 'Fügen Sie diesen Link in Ihren bevorzugten RSS-Reader ein (Feedly, Inoreader, etc.)' : 'Paste this link into your favorite RSS reader (Feedly, Inoreader, etc.)'}</small>
                </div>
              </div>
            )}
          </div>

          {/* Copy Notification */}
          {showCopyNotification && (
            <div className="copy-notification">
              ✅ {i18n.language === 'fr' ? 'Lien RSS copié !' : i18n.language === 'es' ? '¡Enlace RSS copiado!' : i18n.language === 'de' ? 'RSS-Link kopiert!' : 'RSS link copied!'}
            </div>
          )}
        </div>

        {/* Search Bar */}
        <div className="blog-search">
          <form onSubmit={handleSearch} className="search-form">
            <div className="search-input-wrapper">
              <Search className="search-icon" />
              <input 
                type="text"
                placeholder={t('search_blog_placeholder')}
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="search-input"
              />
              {searchQuery && (
                <button 
                  type="button"
                  onClick={handleClearSearch}
                  className="clear-search-btn"
                  aria-label={t('clear_search')}
                >
                  <X className="h-5 w-5" />
                </button>
              )}
            </div>
            <button 
              type="submit" 
              className="search-btn"
              disabled={!searchQuery.trim() || isSearching}
            >
              {isSearching ? <Loader className="h-5 w-5 animate-spin" /> : t('search')}
            </button>
          </form>
          <p className="search-hint">💡 {t('search_hint')}</p>
        </div>

        {/* Articles Grid with Ads */}
        {loading ? (
          <div className="loading-state">
            <Loader className="h-8 w-8 animate-spin" />
            <p>{t('loading')}</p>
          </div>
        ) : articles.length === 0 ? (
          <div className="empty-state">
            <p>{searchQuery ? t('no_results_found') : t('no_articles_yet')}</p>
            <p>{searchQuery ? t('try_different_search') : t('be_first_contributor')}</p>
            {searchQuery && (
              <button onClick={handleClearSearch} className="btn-secondary">
                {t('clear_search')}
              </button>
            )}
          </div>
        ) : (
          <>
            <div className="articles-grid">
              {renderArticlesWithAds()}
            </div>
            
            {/* Load More Button */}
            {pagination.hasMore && !loading && (
              <div className="load-more-container">
                <button 
                  className="load-more-btn"
                  onClick={loadMoreArticles}
                  disabled={loadingMore}
                >
                  {loadingMore ? (
                    <>
                      <Loader className="h-5 w-5 animate-spin" />
                      <span>{t('loading_more') || 'Chargement...'}</span>
                    </>
                  ) : (
                    <>
                      <span>{t('load_more') || 'Charger plus d\'articles'}</span>
                      <span className="article-count">
                        ({articles.length} / {pagination.total})
                      </span>
                    </>
                  )}
                </button>
              </div>
            )}
          </>
        )}

        {/* Floating Write Button */}
        {userSession && (
          <button 
            className="write-article-btn"
            onClick={handleWriteClick}
            title={t('write_article')}
          >
            <PlusCircle className="h-6 w-6" />
            <span>{t('write_article')}</span>
          </button>
        )}
      </div>

      {/* Bottom Navigation - ensure visible on Blog pages */}
      <NavigationBar 
        userSession={userSession}
        userStatus={userStatus}
        onTTTShopClick={() => setShowTTTShop(true)}
        onPremiumClick={() => setShowPremiumModal(true)}
        onFeedbackClick={() => setShowFeedbackModal(true)}
        onSettingsClick={() => setShowSettingsModal(true)}
      />

      {/* Modals */}
      <OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
      />

      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        userSession={userSession}
      />

      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />

      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />
    </div>
  );
};

export default BlogPage;
