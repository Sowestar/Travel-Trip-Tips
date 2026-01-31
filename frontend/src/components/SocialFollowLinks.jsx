import React from 'react';
import { useTranslation } from 'react-i18next';
import { ExternalLink } from 'lucide-react';
import { SOCIAL_LINKS } from '../config/socialLinks';
import { trackSocialFollowClick } from '../utils/analytics';
import useTheme from '../hooks/useTheme';

/**
 * 🔗 SocialFollowLinks - Reusable Social Media Links Component
 * 
 * Displays social media follow links with proper accessibility,
 * internationalization, and analytics tracking.
 * 
 * @param {string} variant - Display variant: 'footer' | 'menu' | 'card'
 * @param {boolean} showLabels - Whether to show text labels (default: true except footer compact)
 * @param {number} iconSize - Custom icon size (auto-calculated by variant if not provided)
 * @param {string} className - Additional CSS classes
 */
const SocialFollowLinks = ({ 
  variant = 'footer', 
  showLabels = null,
  iconSize = null,
  className = ''
}) => {
  const { t, i18n } = useTranslation();
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  // Auto-calculate showLabels based on variant if not explicitly set
  const shouldShowLabels = showLabels !== null 
    ? showLabels 
    : variant !== 'footer';

  // Auto-calculate icon size based on variant
  const getIconSize = () => {
    if (iconSize) return iconSize;
    switch (variant) {
      case 'footer': return 20;
      case 'menu': return 24;
      case 'card': return 20;
      default: return 20;
    }
  };

  const size = getIconSize();

  // Handle link click with analytics
  const handleClick = (platform) => {
    trackSocialFollowClick(platform, variant, i18n.language);
  };

  // SVG Icons for each platform (official-style, monochrome for dark mode compatibility)
  const SocialIcon = ({ platform, size, isDark }) => {
    const color = isDark ? '#ffffff' : SOCIAL_LINKS.find(l => l.id === platform)?.color || '#666';
    
    const icons = {
      whatsapp: (
        <svg viewBox="0 0 24 24" width={size} height={size} fill={color} aria-hidden="true">
          <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
        </svg>
      ),
      telegram: (
        <svg viewBox="0 0 24 24" width={size} height={size} fill={color} aria-hidden="true">
          <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/>
        </svg>
      ),
      facebook: (
        <svg viewBox="0 0 24 24" width={size} height={size} fill={color} aria-hidden="true">
          <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
        </svg>
      ),
      instagram: (
        <svg viewBox="0 0 24 24" width={size} height={size} fill={color} aria-hidden="true">
          <path d="M12 0C8.74 0 8.333.015 7.053.072 5.775.132 4.905.333 4.14.63c-.789.306-1.459.717-2.126 1.384S.935 3.35.63 4.14C.333 4.905.131 5.775.072 7.053.012 8.333 0 8.74 0 12s.015 3.667.072 4.947c.06 1.277.261 2.148.558 2.913.306.788.717 1.459 1.384 2.126.667.666 1.336 1.079 2.126 1.384.766.296 1.636.499 2.913.558C8.333 23.988 8.74 24 12 24s3.667-.015 4.947-.072c1.277-.06 2.148-.262 2.913-.558.788-.306 1.459-.718 2.126-1.384.666-.667 1.079-1.335 1.384-2.126.296-.765.499-1.636.558-2.913.06-1.28.072-1.687.072-4.947s-.015-3.667-.072-4.947c-.06-1.277-.262-2.149-.558-2.913-.306-.789-.718-1.459-1.384-2.126C21.319 1.347 20.651.935 19.86.63c-.765-.297-1.636-.499-2.913-.558C15.667.012 15.26 0 12 0zm0 2.16c3.203 0 3.585.016 4.85.071 1.17.055 1.805.249 2.227.415.562.217.96.477 1.382.896.419.42.679.819.896 1.381.164.422.36 1.057.413 2.227.057 1.266.07 1.646.07 4.85s-.015 3.585-.074 4.85c-.061 1.17-.256 1.805-.421 2.227-.224.562-.479.96-.899 1.382-.419.419-.824.679-1.38.896-.42.164-1.065.36-2.235.413-1.274.057-1.649.07-4.859.07-3.211 0-3.586-.015-4.859-.074-1.171-.061-1.816-.256-2.236-.421-.569-.224-.96-.479-1.379-.899-.421-.419-.69-.824-.9-1.38-.165-.42-.359-1.065-.42-2.235-.045-1.26-.061-1.649-.061-4.844 0-3.196.016-3.586.061-4.861.061-1.17.255-1.814.42-2.234.21-.57.479-.96.9-1.381.419-.419.81-.689 1.379-.898.42-.166 1.051-.361 2.221-.421 1.275-.045 1.65-.06 4.859-.06l.045.03zm0 3.678c-3.405 0-6.162 2.76-6.162 6.162 0 3.405 2.76 6.162 6.162 6.162 3.405 0 6.162-2.76 6.162-6.162 0-3.405-2.757-6.162-6.162-6.162zM12 16c-2.21 0-4-1.79-4-4s1.79-4 4-4 4 1.79 4 4-1.79 4-4 4zm7.846-10.405c0 .795-.646 1.44-1.44 1.44-.795 0-1.44-.646-1.44-1.44 0-.794.646-1.439 1.44-1.439.793-.001 1.44.645 1.44 1.439z"/>
        </svg>
      ),
      x: (
        <svg viewBox="0 0 24 24" width={size} height={size} fill={color} aria-hidden="true">
          <path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/>
        </svg>
      )
    };
    
    return icons[platform] || null;
  };

  // Render based on variant
  const renderFooter = () => (
    <div className={`flex items-center gap-4 ${className}`}>
      <span className="text-sm font-medium text-gray-600 dark:text-gray-400">
        {t('socialFollow.title', 'Follow TTT')}
      </span>
      <div className="flex items-center gap-3">
        {SOCIAL_LINKS.map((link) => (
          <a
            key={link.id}
            href={link.url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={() => handleClick(link.id)}
            aria-label={t(`socialFollow.openOn.${link.id}`, `Open ${link.name}`)}
            className="social-link-footer p-2 rounded-full transition-all duration-200 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            style={{ 
              backgroundColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.05)'
            }}
            data-testid={`social-link-footer-${link.id}`}
          >
            <SocialIcon platform={link.id} size={size} isDark={isDark} />
          </a>
        ))}
      </div>
    </div>
  );

  const renderMenu = () => (
    <div className={`flex flex-col gap-1 ${className}`}>
      <div className="px-3 py-2 text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider">
        {t('socialFollow.title', 'Follow TTT')}
      </div>
      {SOCIAL_LINKS.map((link) => (
        <a
          key={link.id}
          href={link.url}
          target="_blank"
          rel="noopener noreferrer"
          onClick={() => handleClick(link.id)}
          aria-label={t(`socialFollow.openOn.${link.id}`, `Open ${link.name}`)}
          className="flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors hover:bg-gray-100 dark:hover:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-inset"
          data-testid={`social-link-menu-${link.id}`}
        >
          <SocialIcon platform={link.id} size={size} isDark={isDark} />
          {shouldShowLabels && (
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
              {link.name}
            </span>
          )}
          <ExternalLink className="w-4 h-4 ml-auto text-gray-400" aria-hidden="true" />
        </a>
      ))}
    </div>
  );

  const renderCard = () => (
    <div className={`bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-200 dark:border-gray-700 ${className}`}>
      <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
        {t('socialFollow.title', 'Follow TTT')}
      </h3>
      <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
        {t('socialFollow.description', 'Get updates and new itineraries on our social channels.')}
      </p>
      <div className="flex flex-wrap gap-2">
        {SOCIAL_LINKS.map((link) => (
          <a
            key={link.id}
            href={link.url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={() => handleClick(link.id)}
            aria-label={t(`socialFollow.openOn.${link.id}`, `Open ${link.name}`)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-gray-200 dark:border-gray-600 text-sm font-medium transition-all duration-200 hover:border-gray-400 dark:hover:border-gray-500 hover:shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800"
            style={{ color: isDark ? '#fff' : link.color }}
            data-testid={`social-link-card-${link.id}`}
          >
            <SocialIcon platform={link.id} size={size} isDark={isDark} />
            {shouldShowLabels && <span>{link.name}</span>}
          </a>
        ))}
      </div>
    </div>
  );

  // Return appropriate variant
  switch (variant) {
    case 'footer':
      return renderFooter();
    case 'menu':
      return renderMenu();
    case 'card':
      return renderCard();
    default:
      return renderFooter();
  }
};

export default SocialFollowLinks;
