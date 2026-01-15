import { useEffect } from 'react';
import { useParams } from 'react-router-dom';

const BLOG_SUBDOMAIN_URL = 'https://blog.traveltripntips.com';

/**
 * BlogRedirect - Redirects /blog and /blog/:slug to the external blog subdomain
 * 
 * This component handles the split architecture where:
 * - Main SPA: https://traveltripntips.com
 * - Blog Homepage: https://blog.traveltripntips.com/
 * - Blog Articles: https://blog.traveltripntips.com/blog/[slug]
 */

// Redirect for /blog (list page) -> Blog homepage (root)
export const BlogListRedirect = () => {
  useEffect(() => {
    // Redirect to blog subdomain root (not /blog)
    window.location.replace(BLOG_SUBDOMAIN_URL);
  }, []);

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="text-center p-8">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
        <p className="text-gray-600">Redirection vers le blog...</p>
      </div>
    </div>
  );
};

// Redirect for /blog/:slug (article detail page)
export const BlogArticleRedirect = () => {
  const { articleId } = useParams();

  useEffect(() => {
    if (articleId) {
      // Redirect to blog article: https://blog.traveltripntips.com/blog/[slug]
      window.location.replace(`${BLOG_SUBDOMAIN_URL}/blog/${articleId}`);
    } else {
      // Fallback to blog homepage
      window.location.replace(BLOG_SUBDOMAIN_URL);
    }
  }, [articleId]);

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="text-center p-8">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
        <p className="text-gray-600">Redirection vers l&apos;article...</p>
      </div>
    </div>
  );
};

/**
 * Get the URL for the blog or a specific article
 * @param {string|null} slug - Article slug (optional)
 * @returns {string} Full URL to blog homepage or article
 * 
 * Examples:
 * - getBlogUrl() -> https://blog.traveltripntips.com/
 * - getBlogUrl('my-article') -> https://blog.traveltripntips.com/blog/my-article
 */
export const getBlogUrl = (slug = null) => {
  if (slug) {
    return `${BLOG_SUBDOMAIN_URL}/blog/${slug}`;
  }
  // Blog homepage is at the root of the subdomain
  return BLOG_SUBDOMAIN_URL;
};

// API endpoint for fetching latest articles from the new blog
export const BLOG_API_URL = `${BLOG_SUBDOMAIN_URL}/api/articles/latest`;

// Export the subdomain URL for direct access if needed
export const BLOG_BASE_URL = BLOG_SUBDOMAIN_URL;

export default { BlogListRedirect, BlogArticleRedirect, getBlogUrl, BLOG_API_URL, BLOG_BASE_URL };
