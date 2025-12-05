import React, { useEffect, useState, useMemo } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import {
  MapPin, Clock, ExternalLink, Navigation, Share2, ArrowLeft, Ticket, Star,
  Image as ImageIcon, ChevronLeft, ChevronRight, X, Calendar, Users, DollarSign
} from 'lucide-react';
import NavigationBar from '../components/NavigationBar';
import AdSenseBlock from '../components/ui/AdSenseBlock';
import './ActivityDetailPage.css';

const API = process.env.REACT_APP_BACKEND_URL + '/api';

// Helper for translation with fallback
const tKey = (t, i18n, key, fallbacks) => {
  try {
    const val = t(key);
    if (val && val !== key) return val;
  } catch (e) {}
  const lang = (i18n.language || 'en').slice(0, 2);
  return (fallbacks && fallbacks[lang]) || fallbacks?.en || key;
};

// Check if iOS
const isIOS = () => /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;

// Currency formatting
const formatCurrency = (value, currency, locale) => {
  try {
    return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(value);
  } catch (e) {
    return `${value} ${currency}`;
  }
};

// ECB rates hook for currency conversion
const useEcbRates = () => {
  const [rates, setRates] = useState(null);
  useEffect(() => {
    const cacheKey = 'ttt_ecb_rates';
    const cached = localStorage.getItem(cacheKey);
    if (cached) {
      const obj = JSON.parse(cached);
      if (Date.now() - obj.timestamp < 24 * 60 * 60 * 1000) {
        setRates(obj.rates);
        return;
      }
    }
    fetch('https://api.exchangerate.host/latest?base=EUR')
      .then(r => r.json())
      .then(d => {
        if (d && d.rates) {
          setRates(d.rates);
          localStorage.setItem(cacheKey, JSON.stringify({ timestamp: Date.now(), rates: d.rates }));
        }
      })
      .catch(() => {});
  }, []);
  return rates;
};

const ActivityDetailPage = () => {
  const { id } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  
  // Use activity from navigation state as initial value to show images immediately
  const [activity, setActivity] = useState(location.state?.activity || null);
  const [loading, setLoading] = useState(!location.state?.activity);
  const [error, setError] = useState(null);
  const [lightboxIndex, setLightboxIndex] = useState(-1);
  const [shareMenuOpen, setShareMenuOpen] = useState(false);
  const rates = useEcbRates();

  const userSession = localStorage.getItem('user_session') || '';
  const userStatusStr = localStorage.getItem('user_status');
  const userStatus = userStatusStr ? JSON.parse(userStatusStr) : { is_premium: false };

  // Fetch activity data
  useEffect(() => {
    const fetchActivity = async () => {
      // If we already have activity data from navigation state, show it but still fetch fresh data
      if (!location.state?.activity) {
        setLoading(true);
      }
      setError(null);
      try {
        const lang = i18n.language.slice(0, 2);
        const response = await axios.get(`${API}/activities/${id}?language=${lang}`);
        setActivity(response.data);
      } catch (err) {
        console.error('Error fetching activity:', err);
        setError(err?.response?.data?.detail || 'Failed to load activity');
      } finally {
        setLoading(false);
      }
    };

    fetchActivity();
  }, [id, i18n.language, location.state?.activity]);

  const images = useMemo(() => {
    if (!activity) return [];
    // Support both 'images' array and single 'image_url'
    if (activity.images && Array.isArray(activity.images) && activity.images.length > 0) {
      return activity.images;
    }
    if (activity.image_url) {
      return [activity.image_url];
    }
    // Fallback: try to get images from activity card data structure
    if (activity.image) {
      return [activity.image];
    }
    return [];
  }, [activity]);
  
  // Normalize activity name (could be 'name' or 'title' depending on source)
  const activityName = activity?.name || activity?.title || '';

  // Navigation handlers
  const openGoogleMaps = () => {
    if (!activity || !activity.lat || !activity.lng) return;
    const q = encodeURIComponent(activityName || 'Activity');
    window.open(`https://www.google.com/maps/search/?api=1&query=${activity.lat},${activity.lng}(${q})`, '_blank');
  };

  const openWaze = () => {
    if (!activity || !activity.lat || !activity.lng) return;
    window.open(`https://waze.com/ul?ll=${activity.lat}%2C${activity.lng}&navigate=yes`, '_blank');
  };

  const openAppleMaps = () => {
    if (!activity || !activity.lat || !activity.lng) return;
    const url = isIOS()
      ? `maps://?daddr=${activity.lat},${activity.lng}`
      : `https://maps.apple.com/?daddr=${activity.lat},${activity.lng}`;
    window.open(url, '_blank');
  };

  // Share handlers
  const shareToWhatsApp = () => {
    const url = encodeURIComponent(window.location.href);
    const text = encodeURIComponent(activityName || 'Check out this activity');
    window.open(`https://wa.me/?text=${text}%20${url}`, '_blank');
  };

  const shareToFacebook = () => {
    const url = encodeURIComponent(window.location.href);
    window.open(`https://www.facebook.com/sharer/sharer.php?u=${url}`, '_blank');
  };

  const shareToTwitter = () => {
    const url = encodeURIComponent(window.location.href);
    const text = encodeURIComponent(activityName || 'Check out this activity');
    window.open(`https://twitter.com/intent/tweet?url=${url}&text=${text}`, '_blank');
  };

  const shareViaEmail = () => {
    const subject = encodeURIComponent(activityName || 'Check out this activity');
    const body = encodeURIComponent(`${activityName}\n\n${window.location.href}`);
    window.location.href = `mailto:?subject=${subject}&body=${body}`;
  };

  const copyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    alert(tKey(t, i18n, 'link_copied', { fr: 'Lien copié !', en: 'Link copied!', es: '¡Enlace copiado!', de: 'Link kopiert!' }));
    setShareMenuOpen(false);
  };

  // Native share (mobile)
  const handleNativeShare = () => {
    const url = window.location.href;
    if (navigator.share) {
      navigator.share({
        title: activityName,
        text: activityName,
        url: url
      }).catch(() => {});
    } else {
      setShareMenuOpen(!shareMenuOpen);
    }
  };

  // Affiliate links
  const openAffiliateLink = (provider) => {
    if (!activity || !activity.affiliate_links || !activity.affiliate_links[provider]) return;
    window.open(activity.affiliate_links[provider], '_blank');
  };

  // Price rendering with currency conversion
  const renderPrice = () => {
    if (!activity || !activity.price) return null;
    const { value, currency, is_free, notes } = activity.price;
    const locale = i18n.language === 'en' ? 'en-US' : i18n.language === 'de' ? 'de-DE' : i18n.language === 'es' ? 'es-ES' : 'fr-FR';

    if (is_free) {
      return (
        <div className="price-box free">
          <DollarSign className="icon" />
          <span className="price-text">{tKey(t, i18n, 'free', { fr: 'Gratuit', en: 'Free', es: 'Gratis', de: 'Kostenlos' })}</span>
        </div>
      );
    }

    const displayValue = value || 0;
    const displayCurrency = currency || 'EUR';

    return (
      <div className="price-box">
        <DollarSign className="icon" />
        <div className="price-details">
          <div className="price-main">
            <span className="from">{tKey(t, i18n, 'from', { fr: 'À partir de', en: 'From', es: 'Desde', de: 'Ab' })}</span>
            <span className="amount">{formatCurrency(displayValue, displayCurrency, locale)}</span>
          </div>
          {notes && <div className="price-notes">{notes}</div>}
        </div>
      </div>
    );
  };

  // Lightbox controls
  const nextImage = () => {
    if (lightboxIndex < images.length - 1) {
      setLightboxIndex(lightboxIndex + 1);
    }
  };

  const prevImage = () => {
    if (lightboxIndex > 0) {
      setLightboxIndex(lightboxIndex - 1);
    }
  };

  const closeLightbox = () => {
    setLightboxIndex(-1);
  };

  // Loading state
  if (loading) {
    return (
      <div className="activity-detail-page loading-state">
        <div className="loading-spinner">
          <div className="spinner"></div>
          <p>{tKey(t, i18n, 'loading', { fr: 'Chargement...', en: 'Loading...', es: 'Cargando...', de: 'Lädt...' })}</p>
        </div>
        <NavigationBar userSession={userSession} userStatus={userStatus} />
      </div>
    );
  }

  // Error state
  if (error || !activity) {
    return (
      <div className="activity-detail-page error-state">
        <div className="error-box">
          <h2>{tKey(t, i18n, 'error', { fr: 'Erreur', en: 'Error', es: 'Error', de: 'Fehler' })}</h2>
          <p>{error || 'Activity not found'}</p>
          <button className="btn-back" onClick={() => {
            // Marquer qu'on revient de la page de détail via MULTIPLE méthodes
            sessionStorage.setItem('returning_from_detail', 'true');
            localStorage.setItem('returning_from_detail', 'true');
            console.log('🔙 [DetailPage] Back button clicked - flags set');
            navigate(-1);
          }}>
            <ArrowLeft className="icon" />
            {tKey(t, i18n, 'back', { fr: 'Retour', en: 'Back', es: 'Volver', de: 'Zurück' })}
          </button>
        </div>
        <NavigationBar userSession={userSession} userStatus={userStatus} />
      </div>
    );
  }

  return (
    <div className="activity-detail-page">
      {/* Top action bar (back + share) */}
      <div className="top-bar">
        <button className="icon-btn" onClick={() => {
          // Marquer qu'on revient de la page de détail via MULTIPLE méthodes
          sessionStorage.setItem('returning_from_detail', 'true');
          localStorage.setItem('returning_from_detail', 'true');
          console.log('🔙 [DetailPage] Back button clicked - flags set');
          navigate(-1);
        }} aria-label="Back">
          <ArrowLeft className="icon" />
        </button>
        <div className="spacer" />
        <button className="icon-btn" onClick={handleNativeShare} aria-label="Share">
          <Share2 className="icon" />
        </button>
      </div>

      {/* Image gallery */}
      <div className="hero-gallery">
        {images.length > 0 ? (
          <>
            <div className="main-image" onClick={() => setLightboxIndex(0)}>
              <img src={images[0]} alt={activityName} loading="lazy" />
              {images.length > 1 && (
                <div className="gallery-badge">
                  <ImageIcon className="icon" />
                  {images.length} {tKey(t, i18n, 'photos', { fr: 'photos', en: 'photos', es: 'fotos', de: 'Fotos' })}
                </div>
              )}
            </div>
            {images.length > 1 && (
              <div className="thumbnails">
                {images.slice(1, 4).map((img, idx) => (
                  <div key={idx} className="thumbnail" onClick={() => setLightboxIndex(idx + 1)}>
                    <img src={img} alt={`${activityName} ${idx + 2}`} loading="lazy" />
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="placeholder-image">
            <ImageIcon className="icon-large" />
            <p>{tKey(t, i18n, 'no_image', { fr: 'Aucune image disponible', en: 'No image available', es: 'No hay imagen', de: 'Kein Bild verfügbar' })}</p>
          </div>
        )}
      </div>

      {/* Main content */}
      <div className="content-wrapper">
        {/* Title & category */}
        <section className="title-section">
          <h1 className="activity-title">{activityName}</h1>
          <div className="category-tags">
            {activity.category && <span className="tag category">{activity.category}</span>}
            {activity.subcategory && <span className="tag subcategory">{activity.subcategory}</span>}
          </div>
        </section>

        {/* Location */}
        <section className="location-section">
          <MapPin className="icon" />
          <div className="location-text">
            <strong>{activity.city}</strong>
            {activity.country && `, ${activity.country}`}
          </div>
        </section>

        {/* GPS Navigation buttons */}
        {activity.lat && activity.lng && (
          <section className="gps-section">
            <h3 className="section-title">
              <Navigation className="icon" />
              {tKey(t, i18n, 'navigation', { fr: 'Navigation', en: 'Navigation', es: 'Navegación', de: 'Navigation' })}
            </h3>
            <div className="gps-buttons">
              <button className="gps-btn google" onClick={openGoogleMaps}>
                <MapPin className="icon" />
                Google Maps
              </button>
              <button className="gps-btn waze" onClick={openWaze}>
                <Navigation className="icon" />
                Waze
              </button>
              {isIOS() && (
                <button className="gps-btn apple" onClick={openAppleMaps}>
                  <MapPin className="icon" />
                  Apple Plans
                </button>
              )}
            </div>
          </section>
        )}

        {/* Price */}
        {renderPrice()}

        {/* Duration & opening hours */}
        <section className="timing-section">
          <div className="timing-item">
            <Clock className="icon" />
            <div className="timing-content">
              <strong>{tKey(t, i18n, 'duration', { fr: 'Durée', en: 'Duration', es: 'Duración', de: 'Dauer' })}:</strong>
              <span>{activity.duration || '—'}</span>
            </div>
          </div>
          {activity.opening_hours && (
            <div className="timing-item">
              <Calendar className="icon" />
              <div className="timing-content">
                <strong>{tKey(t, i18n, 'opening_hours', { fr: "Horaires d'ouverture", en: 'Opening hours', es: 'Horarios', de: 'Öffnungszeiten' })}:</strong>
                <span>{activity.opening_hours}</span>
              </div>
            </div>
          )}
        </section>

        {/* Description */}
        {activity.description && (
          <section className="description-section">
            <h3 className="section-title">
              {tKey(t, i18n, 'description', { fr: 'Description', en: 'Description', es: 'Descripción', de: 'Beschreibung' })}
            </h3>
            <div className="description-text" dangerouslySetInnerHTML={{ __html: activity.description.replace(/\n/g, '<br/>') }} />
          </section>
        )}

        {/* Ratings */}
        {(activity.ratings?.tripadvisor || activity.ratings?.google) && (
          <section className="ratings-section">
            <h3 className="section-title">
              <Star className="icon" />
              {tKey(t, i18n, 'ratings', { fr: 'Notes et avis', en: 'Ratings & Reviews', es: 'Valoraciones', de: 'Bewertungen' })}
            </h3>
            <div className="ratings-cards">
              {activity.ratings.tripadvisor && (
                <a
                  href={activity.ratings.tripadvisor.url || '#'}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="rating-card tripadvisor"
                >
                  <div className="rating-header">
                    <span className="rating-logo">TripAdvisor</span>
                  </div>
                  <div className="rating-score">
                    <Star className="icon" />
                    <span className="score">{activity.ratings.tripadvisor.score}</span>
                    <span className="max">/ 5</span>
                  </div>
                  <div className="rating-reviews">
                    {activity.ratings.tripadvisor.reviews?.toLocaleString()} {tKey(t, i18n, 'reviews', { fr: 'avis', en: 'reviews', es: 'reseñas', de: 'Bewertungen' })}
                  </div>
                </a>
              )}
              {activity.ratings.google && (
                <a
                  href={activity.ratings.google.url || '#'}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="rating-card google"
                >
                  <div className="rating-header">
                    <span className="rating-logo">Google</span>
                  </div>
                  <div className="rating-score">
                    <Star className="icon" />
                    <span className="score">{activity.ratings.google.score}</span>
                    <span className="max">/ 5</span>
                  </div>
                  <div className="rating-reviews">
                    {activity.ratings.google.reviews?.toLocaleString()} {tKey(t, i18n, 'reviews', { fr: 'avis', en: 'reviews', es: 'reseñas', de: 'Bewertungen' })}
                  </div>
                </a>
              )}
            </div>
          </section>
        )}

        {/* CTA Buttons */}
        <section className="cta-section">
          <h3 className="section-title">
            <Ticket className="icon" />
            {tKey(t, i18n, 'book_activity', { fr: 'Réserver cette activité', en: 'Book this activity', es: 'Reservar actividad', de: 'Aktivität buchen' })}
          </h3>
          <div className="cta-buttons">
            {activity.affiliate_links?.getyourguide && (
              <button className="cta-btn getyourguide" onClick={() => openAffiliateLink('getyourguide')}>
                <Ticket className="icon" />
                GetYourGuide
                <ExternalLink className="icon-small" />
              </button>
            )}
            {activity.affiliate_links?.viator && (
              <button className="cta-btn viator" onClick={() => openAffiliateLink('viator')}>
                <Ticket className="icon" />
                Viator
                <ExternalLink className="icon-small" />
              </button>
            )}
            {activity.affiliate_links?.klook && (
              <button className="cta-btn klook" onClick={() => openAffiliateLink('klook')}>
                <Ticket className="icon" />
                Klook
                <ExternalLink className="icon-small" />
              </button>
            )}
          </div>
        </section>

        {/* Share section */}
        <section className="share-section">
          <h3 className="section-title">
            <Share2 className="icon" />
            {tKey(t, i18n, 'share_activity', { fr: 'Partager cette activité', en: 'Share this activity', es: 'Compartir actividad', de: 'Aktivität teilen' })}
          </h3>
          <div className="share-buttons">
            <button className="share-btn whatsapp" onClick={shareToWhatsApp}>
              <span className="icon">💬</span>
              WhatsApp
            </button>
            <button className="share-btn facebook" onClick={shareToFacebook}>
              <span className="icon">f</span>
              Facebook
            </button>
            <button className="share-btn twitter" onClick={shareToTwitter}>
              <span className="icon">𝕏</span>
              X (Twitter)
            </button>
            <button className="share-btn email" onClick={shareViaEmail}>
              <span className="icon">✉</span>
              Email
            </button>
            <button className="share-btn copy" onClick={copyLink}>
              <span className="icon">🔗</span>
              {tKey(t, i18n, 'copy_link', { fr: 'Copier le lien', en: 'Copy link', es: 'Copiar enlace', de: 'Link kopieren' })}
            </button>
          </div>
        </section>

        {/* AdSense Block */}
        <section className="adsense-section">
          <AdSenseBlock
            blockId="inarticle_tips"
            blockName="Activity Detail In-Article"
            slot="2422105667"
            format="fluid"
            layout="in-article"
          />
        </section>
      </div>

      {/* Lightbox */}
      {lightboxIndex >= 0 && images[lightboxIndex] && (
        <div className="lightbox" onClick={closeLightbox}>
          <button className="lightbox-close" onClick={closeLightbox}>
            <X className="icon" />
          </button>
          <button className="lightbox-prev" onClick={(e) => { e.stopPropagation(); prevImage(); }} disabled={lightboxIndex === 0}>
            <ChevronLeft className="icon" />
          </button>
          <img src={images[lightboxIndex]} alt={`${activityName} ${lightboxIndex + 1}`} onClick={(e) => e.stopPropagation()} />
          <button className="lightbox-next" onClick={(e) => { e.stopPropagation(); nextImage(); }} disabled={lightboxIndex === images.length - 1}>
            <ChevronRight className="icon" />
          </button>
          <div className="lightbox-counter">
            {lightboxIndex + 1} / {images.length}
          </div>
        </div>
      )}

      {/* Navigation Bar */}
      <NavigationBar userSession={userSession} userStatus={userStatus} />
    </div>
  );
};

export default ActivityDetailPage;
