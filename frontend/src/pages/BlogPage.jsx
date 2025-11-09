import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { PlusCircle, Loader, Search, X } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import BlogCard from '../components/BlogCard';
import './BlogPage.css';

const BlogPage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const userSession = localStorage.getItem('user_session');

  useEffect(() => {
    loadArticles();
  }, [i18n.language]);

  const loadArticles = async (search = '') => {
    try {
      setLoading(true);
      const API = process.env.REACT_APP_BACKEND_URL;
      let url = `${API}/api/blog/published?limit=20&language=${i18n.language}`;
      
      if (search) {
        url += `&search=${encodeURIComponent(search)}`;
      }
      
      const response = await axios.get(url);
      
      if (response.data.success) {
        setArticles(response.data.posts);
      }
    } catch (error) {
      console.error('Error loading articles:', error);
    } finally {
      setLoading(false);
      setIsSearching(false);
    }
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
    loadArticles();
  };

  const handleWriteClick = () => {
    if (!userSession) {
      alert(t('login_to_write'));
      return;
    }
    navigate('/share-experience');
  };

  return (
    <div className={`blog-page ${theme}`}>
      <div className="blog-container">
        {/* Header */}
        <div className="blog-header">
          <h1>📰 {t('community_blog')}</h1>
          <p>{t('blog_description')}</p>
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
          <p className="search-hint">
            💡 {t('search_hint')}
          </p>
        </div>

        {/* Articles Grid */}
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
          <div className="articles-grid">
            {articles.map((article) => (
              <BlogCard key={article.id} article={article} />
            ))}
          </div>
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
    </div>
  );
};

export default BlogPage;
