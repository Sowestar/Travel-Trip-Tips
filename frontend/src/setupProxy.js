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
  // Custom middleware to intercept /blog/{uuid} requests
  app.use((req, res, next) => {
    const path = req.path;
    
    // Check if this is a UUID or hex ID blog URL
    if (UUID_PATTERN.test(path) || HEX_ID_PATTERN.test(path)) {
      console.log(`🔀 SEO Proxy: Intercepting UUID path ${path}`);
      
      // Proxy to backend - keep the original path
      const proxy = createProxyMiddleware({
        target: 'http://localhost:8001',
        changeOrigin: true,
        logLevel: 'debug',
      });
      
      return proxy(req, res, next);
    }
    
    // Not a UUID blog URL, continue to next middleware
    next();
  });
  
  // Standard /api proxy
  app.use('/api', createProxyMiddleware({
    target: 'http://localhost:8001',
    changeOrigin: true,
  }));
};
