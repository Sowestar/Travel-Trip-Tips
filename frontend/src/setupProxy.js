/**
 * 🔒 SEO Proxy Configuration for Social Sharing
 * 
 * CRITICAL: ALL /blog/* requests must be proxied to the backend
 * so that social crawlers (WhatsApp, Facebook, Twitter, LinkedIn)
 * receive the SSR HTML with proper og:* meta tags.
 * 
 * Without this, React SPA serves generic index.html with homepage tags.
 */

const { createProxyMiddleware } = require('http-proxy-middleware');

// Social bot user agents that MUST receive SSR content
const SOCIAL_BOT_UAS = [
  'facebookexternalhit',
  'Facebot',
  'Twitterbot',
  'WhatsApp',
  'LinkedInBot',
  'Slackbot',
  'TelegramBot',
  'Discordbot',
  'Pinterest',
  'Googlebot',
  'bingbot',
];

// Check if request is from a social bot or crawler
function isSocialBot(userAgent) {
  if (!userAgent) return false;
  const ua = userAgent.toLowerCase();
  return SOCIAL_BOT_UAS.some(bot => ua.includes(bot.toLowerCase()));
}

module.exports = function(app) {
  // CRITICAL: Proxy ALL /blog/* requests to backend for SSR
  // This ensures social crawlers get proper meta tags
  app.use('/blog', (req, res, next) => {
    const userAgent = req.headers['user-agent'] || '';
    const path = req.path; // e.g., "/top-ttt-visite-guidee..."
    const fullPath = `/blog${path}`;
    
    // Log for debugging
    const isBot = isSocialBot(userAgent);
    if (isBot) {
      console.log(`🤖 Social Bot detected: ${userAgent.substring(0, 50)}...`);
    }
    console.log(`🔀 SEO Proxy: Routing ${fullPath} to backend SSR`);
    
    // Proxy ALL /blog/* to backend for SSR
    const proxy = createProxyMiddleware({
      target: 'http://localhost:8001',
      changeOrigin: true,
      logLevel: 'warn',
      // Preserve the full path
      pathRewrite: (pathReq, reqObj) => {
        return `/blog${pathReq}`;
      },
    });
    
    return proxy(req, res, next);
  });
  
  // Standard /api proxy
  app.use('/api', createProxyMiddleware({
    target: 'http://localhost:8001',
    changeOrigin: true,
  }));
};
