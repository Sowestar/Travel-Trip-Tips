import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import { MapPin, Globe, Sparkles, Users, BookOpen, ChevronRight, ExternalLink } from 'lucide-react';
import { getBlogUrl, BLOG_API_URL } from './BlogRedirect';

const LOCAL_API = process.env.REACT_APP_BACKEND_URL;

/**
 * EditorialHomeBlock - Editorial content block for SEO & AdSense compliance
 * 
 * This component provides:
 * - Clear H1 explaining what Travel Trip N Tips is
 * - 400-600 words of original editorial content
 * - Latest Travel Articles section fetched from external blog subdomain
 * - Fallback to local API if external API is unavailable
 */
const EditorialHomeBlock = () => {
  const { t, i18n } = useTranslation();
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [apiSource, setApiSource] = useState(null); // 'external' or 'local'

  useEffect(() => {
    loadLatestArticles();
  }, [i18n.language]);

  const loadLatestArticles = async () => {
    setLoading(true);
    
    // Try external blog API first (with CORS)
    try {
      const externalUrl = `${BLOG_API_URL}?limit=6`;
      const response = await axios.get(externalUrl, {
        timeout: 5000, // 5 second timeout
        headers: {
          'Accept': 'application/json'
        }
      });
      
      if (response.data && Array.isArray(response.data)) {
        // Transform external API response format
        const transformedArticles = response.data.map(article => ({
          id: article.slug || article.id,
          slug: article.slug,
          title: article.title,
          content: article.excerpt || '',
          excerpt: article.excerpt,
          image_urls: article.image ? [article.image] : [],
          images: article.image ? [article.image] : [],
          category: article.category || 'Voyage',
          publishedAt: article.publishedAt,
          created_at: article.publishedAt
        }));
        setArticles(transformedArticles);
        setApiSource('external');
        setLoading(false);
        return;
      }
    } catch (externalError) {
      console.log('External blog API unavailable, falling back to local:', externalError.message);
    }

    // Fallback to local API
    try {
      const response = await axios.get(`${LOCAL_API}/api/blog/published?limit=12&language=${i18n.language}`);
      if (response.data.success) {
        setArticles(response.data.posts || []);
        setApiSource('local');
      }
    } catch (localError) {
      console.error('Error loading articles from local API:', localError);
      setArticles([]);
    } finally {
      setLoading(false);
    }
  };

  const getExcerpt = (content, maxLength = 120) => {
    if (!content) return '';
    const stripped = content.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
    if (stripped.length <= maxLength) return stripped;
    return stripped.substring(0, maxLength).replace(/\s+\S*$/, '') + '...';
  };

  // Get article URL based on source
  const getArticleUrl = (article) => {
    const slug = article.slug || article.id;
    return getBlogUrl(slug);
  };

  return (
    <section className="editorial-home-block" data-testid="editorial-home-block">
      {/* ====== MAIN EDITORIAL SECTION ====== */}
      <div className="max-w-4xl mx-auto px-4 py-12">
        
        {/* H1 - Clear site explanation */}
        <h1 className="text-3xl md:text-4xl font-bold text-center mb-8 text-gray-900">
          Travel Trip N Tips : Votre Guide de Voyage Personnalisé et Intelligent
        </h1>

        {/* Editorial content - 400-600 words */}
        <article className="prose prose-lg max-w-none mb-12 text-gray-700 leading-relaxed">
          
          <div className="grid md:grid-cols-2 gap-8 mb-8">
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <Globe className="h-6 w-6 text-blue-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">Qu'est-ce que Travel Trip N Tips ?</h2>
              </div>
              <p className="m-0">
                Travel Trip N Tips (TTT) est une plateforme de voyage nouvelle génération qui révolutionne 
                la façon dont vous planifiez vos aventures. Contrairement aux guides de voyage traditionnels 
                qui proposent les mêmes recommandations à tous les visiteurs, TTT crée des itinéraires 
                <strong> personnalisés selon vos centres d'intérêt</strong>, votre budget et votre style de voyage.
              </p>
            </div>

            <div className="bg-gradient-to-br from-purple-50 to-pink-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <Users className="h-6 w-6 text-purple-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">Pour qui est fait TTT ?</h2>
              </div>
              <p className="m-0">
                Que vous soyez un <strong>voyageur solo</strong> en quête d'authenticité, un <strong>couple</strong> planifiant 
                une escapade romantique, une <strong>famille</strong> cherchant des activités adaptées aux enfants, 
                ou un groupe d'amis avides d'aventures, TTT s'adapte à vos besoins spécifiques 
                pour vous proposer les meilleures expériences.
              </p>
            </div>
          </div>

          <div className="bg-white border border-gray-200 p-6 rounded-xl mb-8 shadow-sm">
            <div className="flex items-center gap-3 mb-4">
              <Sparkles className="h-6 w-6 text-amber-500" />
              <h2 className="text-xl font-semibold text-gray-900 m-0">Comment fonctionne Travel Trip N Tips ?</h2>
            </div>
            <p className="mb-4">
              Notre technologie intelligente analyse vos préférences pour créer un programme de voyage sur mesure. 
              Voici comment ça fonctionne :
            </p>
            <ol className="list-decimal list-inside space-y-2 mb-4">
              <li><strong>Choisissez votre destination</strong> – Entrez la ville ou le pays que vous souhaitez explorer</li>
              <li><strong>Définissez votre profil</strong> – Indiquez vos centres d'intérêt : culture, gastronomie, nature, shopping, vie nocturne...</li>
              <li><strong>Recevez vos recommandations</strong> – TTT génère instantanément des activités personnalisées avec photos, descriptions et conseils pratiques</li>
              <li><strong>Planifiez votre voyage</strong> – Organisez vos journées, découvrez les adresses locales et les bons plans exclusifs</li>
            </ol>
          </div>

          <div className="grid md:grid-cols-2 gap-8 mb-8">
            <div className="bg-gradient-to-br from-green-50 to-emerald-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <MapPin className="h-6 w-6 text-green-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">Pourquoi choisir TTT ?</h2>
              </div>
              <ul className="list-none p-0 m-0 space-y-2">
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>Personnalisation avancée</strong> – Fini les guides génériques, chaque suggestion est adaptée à vous</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>Contenu local authentique</strong> – Découvrez des adresses que seuls les habitants connaissent</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>Gain de temps</strong> – Plus besoin de passer des heures à rechercher et comparer</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-500 mt-1">✓</span>
                  <span><strong>Blog voyage riche</strong> – Articles détaillés, guides de destinations et conseils d'experts</span>
                </li>
              </ul>
            </div>

            <div className="bg-gradient-to-br from-orange-50 to-yellow-50 p-6 rounded-xl">
              <div className="flex items-center gap-3 mb-4">
                <BookOpen className="h-6 w-6 text-orange-600" />
                <h2 className="text-xl font-semibold text-gray-900 m-0">Notre contenu éditorial</h2>
              </div>
              <p className="m-0">
                Au-delà de l'outil de planification, TTT propose un <strong>blog voyage complet</strong> avec 
                des articles de fond sur les destinations du monde entier. Nos rédacteurs passionnés 
                partagent leurs expériences, conseils pratiques, itinéraires testés et recommandations 
                pour vous aider à préparer le voyage parfait. Des grandes capitales européennes aux 
                îles paradisiaques d'Asie, en passant par les trésors cachés d'Amérique latine.
              </p>
            </div>
          </div>

          <p className="text-center text-lg font-medium text-gray-800 bg-gray-50 p-4 rounded-xl">
            Rejoignez des milliers de voyageurs qui font confiance à Travel Trip N Tips pour transformer 
            leurs rêves d'évasion en réalité. <strong>Commencez votre aventure dès maintenant !</strong>
          </p>

        </article>
      </div>

      {/* ====== LATEST TRAVEL ARTICLES SECTION ====== */}
      <div className="bg-gray-50 py-12" data-testid="latest-articles-section">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-2xl md:text-3xl font-bold text-gray-900 flex items-center gap-3">
              <BookOpen className="h-7 w-7 text-blue-600" />
              Derniers Articles de Voyage
            </h2>
            <a 
              href={getBlogUrl()} 
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-700 font-medium flex items-center gap-1"
              data-testid="view-all-articles-link"
            >
              Voir tous les articles <ExternalLink className="h-4 w-4" />
            </a>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="bg-white rounded-xl p-4 animate-pulse">
                  <div className="bg-gray-200 h-40 rounded-lg mb-4"></div>
                  <div className="bg-gray-200 h-4 rounded w-3/4 mb-2"></div>
                  <div className="bg-gray-200 h-3 rounded w-full"></div>
                </div>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {articles.slice(0, 6).map((article) => (
                <a
                  key={article.id || article.slug}
                  href={getArticleUrl(article)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="group bg-white rounded-xl overflow-hidden shadow-sm hover:shadow-md transition-all duration-300 border border-gray-100"
                  data-testid={`article-card-${article.slug || article.id}`}
                >
                  {/* Article Image */}
                  <div className="aspect-[16/10] overflow-hidden bg-gray-100">
                    <img
                      src={article.image_urls?.[0] || article.images?.[0] || '/og-default-blog.jpg'}
                      alt={article.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                      loading="lazy"
                      onError={(e) => {
                        e.target.src = '/og-default-blog.jpg';
                      }}
                    />
                  </div>
                  
                  {/* Article Content */}
                  <div className="p-4">
                    <span className="inline-block px-2 py-1 bg-blue-100 text-blue-700 text-xs font-medium rounded mb-2">
                      {article.category || 'Voyage'}
                    </span>
                    <h3 className="font-semibold text-gray-900 mb-2 line-clamp-2 group-hover:text-blue-600 transition-colors">
                      {article.title}
                    </h3>
                    <p className="text-sm text-gray-600 line-clamp-2">
                      {getExcerpt(article.content || article.excerpt)}
                    </p>
                  </div>
                </a>
              ))}
            </div>
          )}

          {articles.length === 0 && !loading && (
            <div className="text-center py-8">
              <p className="text-gray-500 mb-4">
                Les articles du blog seront bientôt disponibles !
              </p>
              <a 
                href={getBlogUrl()}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                Visiter le blog <ExternalLink className="h-4 w-4" />
              </a>
            </div>
          )}

          {/* Source indicator for debugging (hidden in production) */}
          {apiSource && process.env.NODE_ENV === 'development' && (
            <p className="text-xs text-gray-400 text-center mt-4">
              Source: {apiSource === 'external' ? 'blog.traveltripntips.com' : 'local API'}
            </p>
          )}
        </div>
      </div>
    </section>
  );
};

export default EditorialHomeBlock;
