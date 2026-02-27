import React, { useState, useEffect, useCallback } from 'react';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import { MapPin, Globe, Sparkles, Users, BookOpen, ExternalLink, RefreshCw } from 'lucide-react';
import { getBlogUrl } from './BlogRedirect';

// Use internal proxy to avoid CORS issues (server-side fetch)
const BLOG_PROXY_URL = `${process.env.REACT_APP_BACKEND_URL}/api/blog-preview`;

/**
 * EditorialHomeBlock - Multilingual editorial content block
 * 
 * Features:
 * - Fully translated H1 and editorial content (FR/EN/ES/DE)
 * - Latest articles fetched via server-side proxy (no CORS)
 * - Proper handling: empty vs error states
 * - SEO & AdSense compliance
 */
const EditorialHomeBlock = () => {
  const { t, i18n } = useTranslation();
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isEmpty, setIsEmpty] = useState(false);

  const loadLatestArticles = useCallback(async () => {
    setLoading(true);
    setError(null);
    setIsEmpty(false);
    
    try {
      // Use internal proxy to avoid CORS issues
      const lang = i18n.language || 'fr';
      const proxyUrl = `${BLOG_PROXY_URL}?limit=6&lang=${lang}`;
      
      const response = await axios.get(proxyUrl, {
        timeout: 12000,
        headers: { 'Accept': 'application/json' }
      });
      
      // Handle response from proxy
      if (response.data && response.data.status === 'success') {
        const articlesData = response.data.articles || [];
        
        if (articlesData.length === 0) {
          // Empty but not an error
          setIsEmpty(true);
          setArticles([]);
        } else {
          const transformedArticles = articlesData.map(article => ({
            id: article.slug || article.id,
            slug: article.slug,
            title: article.title,
            excerpt: article.excerpt || '',
            image: article.image || '/og-default-blog.jpg',
            category: article.category || t('editorial.category_travel', 'Travel'),
            publishedAt: article.publishedAt
          }));
          setArticles(transformedArticles);
        }
      } else if (response.data && response.data.status === 'error') {
        // API returned error
        setError(t('editorial.blog_unavailable', 'Blog temporarily unavailable'));
        setArticles([]);
      } else {
        // Unexpected response format
        setArticles([]);
        setIsEmpty(true);
      }
    } catch (err) {
      // Network error or timeout
      console.error('Blog proxy error:', err.message);
      setError(t('editorial.blog_unavailable', 'Blog temporarily unavailable'));
      setArticles([]);
    } finally {
      setLoading(false);
    }
  }, [i18n.language, t]);

  // Reload articles when language changes
  useEffect(() => {
    loadLatestArticles();
  }, [loadLatestArticles]);

  const getExcerpt = (content, maxLength = 120) => {
    if (!content) return '';
    const stripped = content.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
    if (stripped.length <= maxLength) return stripped;
    return stripped.substring(0, maxLength).replace(/\s+\S*$/, '') + '...';
  };

  return (
    <section className="editorial-home-block" data-testid="editorial-home-block">
      {/* ====== MAIN EDITORIAL SECTION ====== */}
      <div className="max-w-4xl mx-auto px-4 py-12">
        
        {/* H1 - Translated */}
        <h1 className="text-3xl md:text-4xl font-bold text-center mb-8 text-gray-900">
          {t('editorial.main_title', 'Travel Trip N Tips: Your Personalized and Intelligent Travel Guide')}
        </h1>

        {/* Editorial content - Fully translated */}
        <article className="prose prose-lg max-w-none mb-12 text-gray-700 leading-relaxed">
          
          <div className="grid md:grid-cols-2 gap-8 mb-8">
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <Globe className="h-6 w-6 text-blue-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">
                  {t('editorial.what_is_ttt', 'What is Travel Trip N Tips?')}
                </h2>
              </div>
              <p className="m-0">
                {t('editorial.what_is_ttt_desc', 'Travel Trip N Tips (TTT) is a next-generation travel platform that revolutionizes how you plan your adventures. Unlike traditional travel guides that offer the same recommendations to everyone, TTT creates personalized itineraries based on your interests, budget, and travel style.')}
              </p>
            </div>

            <div className="bg-gradient-to-br from-purple-50 to-pink-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <Users className="h-6 w-6 text-purple-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">
                  {t('editorial.who_is_for', 'Who is TTT for?')}
                </h2>
              </div>
              <p className="m-0">
                {t('editorial.who_is_for_desc', 'Whether you are a solo traveler seeking authenticity, a couple planning a romantic getaway, a family looking for kid-friendly activities, or a group of friends craving adventures, TTT adapts to your specific needs to offer the best experiences.')}
              </p>
            </div>
          </div>

          <div className="bg-white border border-gray-200 p-6 rounded-xl mb-8 shadow-sm">
            <div className="flex items-center gap-3 mb-4">
              <Sparkles className="h-6 w-6 text-amber-500" />
              <h2 className="text-xl font-semibold text-gray-900 m-0">
                {t('editorial.how_works', 'How does Travel Trip N Tips work?')}
              </h2>
            </div>
            <p className="mb-4">
              {t('editorial.how_works_intro', 'Our intelligent technology analyzes your preferences to create a tailored travel program. Here is how it works:')}
            </p>
            <ol className="list-decimal list-inside space-y-2 mb-4">
              <li><strong>{t('editorial.step1_title', 'Choose your destination')}</strong> – {t('editorial.step1_desc', 'Enter the city or country you want to explore')}</li>
              <li><strong>{t('editorial.step2_title', 'Define your profile')}</strong> – {t('editorial.step2_desc', 'Indicate your interests: culture, gastronomy, nature, shopping, nightlife...')}</li>
              <li><strong>{t('editorial.step3_title', 'Get your recommendations')}</strong> – {t('editorial.step3_desc', 'TTT instantly generates personalized activities with photos, descriptions, and practical tips')}</li>
              <li><strong>{t('editorial.step4_title', 'Plan your trip')}</strong> – {t('editorial.step4_desc', 'Organize your days, discover local addresses and exclusive deals')}</li>
            </ol>
          </div>

          <div className="grid md:grid-cols-2 gap-8 mb-8">
            <div className="bg-gradient-to-br from-green-50 to-emerald-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <MapPin className="h-6 w-6 text-green-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">
                  {t('editorial.why_choose', 'Why choose TTT?')}
                </h2>
              </div>
              <ul className="list-none p-0 m-0 space-y-2">
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>{t('editorial.benefit1_title', 'Advanced personalization')}</strong> – {t('editorial.benefit1_desc', 'No more generic guides, every suggestion is tailored to you')}</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>{t('editorial.benefit2_title', 'Authentic local content')}</strong> – {t('editorial.benefit2_desc', 'Discover addresses only locals know')}</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>{t('editorial.benefit3_title', 'Save time')}</strong> – {t('editorial.benefit3_desc', 'No more spending hours searching and comparing')}</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>{t('editorial.benefit4_title', 'Rich travel blog')}</strong> – {t('editorial.benefit4_desc', 'Detailed articles, destination guides, and expert tips')}</span>
                </li>
              </ul>
            </div>

            <div className="bg-gradient-to-br from-orange-50 to-yellow-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <BookOpen className="h-6 w-6 text-orange-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">
                  {t('editorial.our_content', 'Our editorial content')}
                </h2>
              </div>
              <p className="m-0">
                {t('editorial.our_content_desc', 'Beyond the planning tool, TTT offers a complete travel blog with in-depth articles on destinations worldwide. Our passionate writers share their experiences, practical tips, tested itineraries, and recommendations to help you plan the perfect trip. From major European capitals to Asian paradise islands to hidden treasures of Latin America.')}
              </p>
            </div>
          </div>

          <p className="text-center text-lg font-medium text-gray-800 bg-gray-50 p-4 rounded-xl">
            {t('editorial.cta_text', 'Join thousands of travelers who trust Travel Trip N Tips to turn their travel dreams into reality.')} <strong>{t('editorial.cta_action', 'Start your adventure now!')}</strong>
          </p>

        </article>
      </div>

      {/* ====== LATEST TRAVEL ARTICLES SECTION ====== */}
      <div className="bg-gray-50 py-12" data-testid="latest-articles-section">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-2xl md:text-3xl font-bold text-gray-900 flex items-center gap-3">
              <BookOpen className="h-7 w-7 text-blue-600" />
              {t('editorial.latest_articles', 'Latest Travel Articles')}
            </h2>
            <a 
              href={getBlogUrl()} 
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-700 font-medium flex items-center gap-1"
              data-testid="view-all-articles-link"
            >
              {t('editorial.view_blog', 'View blog')} <ExternalLink className="h-4 w-4" />
            </a>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="bg-white rounded-xl p-4 animate-pulse">
                  <div className="bg-gray-200 h-40 rounded-lg mb-4"></div>
                  <div className="bg-gray-200 h-4 rounded w-3/4 mb-2"></div>
                  <div className="bg-gray-200 h-3 rounded w-full"></div>
                </div>
              ))}
            </div>
          ) : error ? (
            /* ERROR STATE: Blog API failed - show retry button */
            <div className="text-center py-12 bg-white rounded-xl border border-gray-200" data-testid="blog-error-state">
              <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500 mb-4">{error}</p>
              <div className="flex gap-4 justify-center">
                <button 
                  onClick={loadLatestArticles}
                  className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
                  data-testid="blog-retry-btn"
                >
                  <RefreshCw className="h-4 w-4" /> {t('editorial.retry', 'Retry')}
                </button>
                <a 
                  href={getBlogUrl()}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  {t('editorial.visit_blog', 'Visit blog')} <ExternalLink className="h-4 w-4" />
                </a>
              </div>
            </div>
          ) : articles.length > 0 ? (
            /* SUCCESS STATE: Show articles grid */
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="blog-articles-grid">
              {articles.map((article) => (
                <a
                  key={article.id || article.slug}
                  href={getBlogUrl(article.slug)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="group bg-white rounded-xl overflow-hidden shadow-sm hover:shadow-md transition-all duration-300 border border-gray-100"
                  data-testid={`article-card-${article.slug || article.id}`}
                >
                  <div className="aspect-[16/10] overflow-hidden bg-gray-100">
                    <img
                      src={article.image}
                      alt={article.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                      loading="lazy"
                      onError={(e) => { e.target.src = '/og-default-blog.jpg'; }}
                    />
                  </div>
                  <div className="p-4">
                    <span className="inline-block px-2 py-1 bg-blue-100 text-blue-700 text-xs font-medium rounded mb-2">
                      {article.category}
                    </span>
                    <h3 className="font-semibold text-gray-900 mb-2 line-clamp-2 group-hover:text-blue-600 transition-colors">
                      {article.title}
                    </h3>
                    {article.excerpt && (
                      <p className="text-sm text-gray-600 line-clamp-2">
                        {getExcerpt(article.excerpt)}
                      </p>
                    )}
                  </div>
                </a>
              ))}
            </div>
          ) : isEmpty ? (
            /* EMPTY STATE: No articles yet - not an error */
            <div className="text-center py-12 bg-white rounded-xl border border-gray-200" data-testid="blog-empty-state">
              <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500 mb-4">
                {t('editorial.no_articles_yet', 'No articles available at the moment')}
              </p>
              <a 
                href={getBlogUrl()}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
              >
                {t('editorial.visit_blog', 'Visit blog')} <ExternalLink className="h-4 w-4" />
              </a>
            </div>
          ) : (
            /* FALLBACK: Discover blog CTA */
            <div className="text-center py-12 bg-white rounded-xl border border-gray-200">
              <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500 mb-4">
                {t('editorial.discover_blog_cta', 'Discover our travel articles on the new blog!')}
              </p>
              <a 
                href={getBlogUrl()}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
              >
                {t('editorial.visit_blog', 'Visit blog')} <ExternalLink className="h-4 w-4" />
              </a>
            </div>
          )}
        </div>
      </div>
    </section>
  );
};

export default EditorialHomeBlock;
