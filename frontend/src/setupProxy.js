/**
 * 🔒 SEO Proxy Configuration
 * 
 * This setupProxy.js configures the Create React App development server
 * to intercept /blog/{uuid} requests and proxy them to the backend.
 * 
 * This allows the SEORedirectMiddleware in the backend to handle
 * UUID-to-slug 301 redirects before the React SPA catches them.
 */

const { createProxyMiddleware } = require('http-proxy-middleware');

// UUID pattern: 8-4-4-4-12 hex chars with optional language suffix
const UUID_PATTERN = /^\/blog\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(_[a-z]{2})?$/i;
// MongoDB ObjectId pattern: 24 hex chars
const HEX_ID_PATTERN = /^\/blog\/[0-9a-f]{24}(_[a-z]{2})?$/i;

module.exports = function(app) {
  // Proxy /blog/{uuid} requests to backend for 301 redirect
  app.use('/blog', (req, res, next) => {
    const path = req.path;
    const fullPath = `/blog${path}`;
    
    // Check if this is a UUID or hex ID
    if (UUID_PATTERN.test(fullPath) || HEX_ID_PATTERN.test(fullPath)) {
      console.log(`🔀 SEO Proxy: Intercepting UUID path ${fullPath}`);
      
      // Proxy to backend
      const proxy = createProxyMiddleware({
        target: 'http://localhost:8001',
        changeOrigin: true,
        logLevel: 'debug',
      });
      
      return proxy(req, res, next);
    }
    
    // Not a UUID, let React handle it
    next();
  });
  
  // Standard /api proxy
  app.use('/api', createProxyMiddleware({
    target: 'http://localhost:8001',
    changeOrigin: true,
  }));
};
