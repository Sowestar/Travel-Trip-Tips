import { useEffect } from 'react';
import { useParams } from 'react-router-dom';

const BLOG_SUBDOMAIN_URL = 'https://blog.traveltripntips.com';

/**
 * BlogRedirect - Redirects /blog and /blog/:slug to the external blog subdomain
 * 
 * This component handles the split architecture where:
 * - Main SPA: https://traveltripntips.com
 * - Blog: https://blog.traveltripntips.com
 */

// Redirect for /blog (list page)
export const BlogListRedirect = () => {
  useEffect(() => {
    window.location.replace(`${BLOG_SUBDOMAIN_URL}/blog`);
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
      window.location.replace(`${BLOG_SUBDOMAIN_URL}/blog/${articleId}`);
    } else {
      window.location.replace(`${BLOG_SUBDOMAIN_URL}/blog`);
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

// Utility function for external links
export const getBlogUrl = (slug = null) => {
  if (slug) {
    return `${BLOG_SUBDOMAIN_URL}/blog/${slug}`;
  }
  return `${BLOG_SUBDOMAIN_URL}/blog`;
};

export const BLOG_API_URL = `${BLOG_SUBDOMAIN_URL}/api/articles/latest`;

export default { BlogListRedirect, BlogArticleRedirect, getBlogUrl, BLOG_API_URL };
