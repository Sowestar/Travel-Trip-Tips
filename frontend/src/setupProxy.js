/**
 * 🔒 SEO Proxy Configuration for Social Sharing
 * 
 * Routes social bot requests to backend SSR for proper OG meta tags.
 * Normal users continue to see the React SPA.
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
  'Baiduspider',
  'YandexBot',
  'DuckDuckBot',
  'Applebot',
];

// Check if request is from a social bot or crawler
function isSocialBot(userAgent) {
  if (!userAgent) return false;
  const ua = userAgent.toLowerCase();
  return SOCIAL_BOT_UAS.some(bot => ua.toLowerCase().includes(bot.toLowerCase()));
}

module.exports = function(app) {
  const backendTarget = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
  
  // Route ONLY social bots to backend SSR for /blog/*
  // Normal users see React SPA
  app.use('/blog', (req, res, next) => {
    const userAgent = req.headers['user-agent'] || '';
    const isBot = isSocialBot(userAgent);
    
    // Only proxy social bots to backend SSR
    if (isBot) {
      console.log(`[Bot] Social Bot detected: ${userAgent.substring(0, 50)}...`);
      console.log(`[Bot] Routing to backend SSR for OG tags`);
      
      const proxy = createProxyMiddleware({
        target: backendTarget,
        changeOrigin: true,
        logLevel: 'warn',
        pathRewrite: (pathReq) => `/blog${pathReq}`,
      });
      
      return proxy(req, res, next);
    }
    
    // Normal users: continue to React SPA
    next();
  });
  
  // Standard /api proxy
  app.use('/api', createProxyMiddleware({
    target: backendTarget,
    changeOrigin: true,
  }));
};
