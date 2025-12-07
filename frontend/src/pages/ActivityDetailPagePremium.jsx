import React, { useEffect, useState, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import {
  MapPin, Clock, ExternalLink, Navigation, Share2, ArrowLeft, 
  Star, ChevronLeft, ChevronRight, X, Copy, Check,
  Sparkles, Camera, Users, Award, Calendar, DollarSign,
  Info, AlertCircle, TrendingUp, ThumbsUp
} from 'lucide-react';
import NavigationBar from '../components/NavigationBar';
import FeedbackModal from '../components/ui/FeedbackModal';
import SettingsModal from '../components/SettingsModal';
import OptimizedPremiumModal from '../components/ui/OptimizedPremiumModal';
import OptimizedTTTShopModal from '../components/ui/OptimizedTTTShopModal';
// AdSenseBlock removed - Premium pages don't display ads (AdSense compliant)
import './ActivityDetailPagePremium.css';

const API = process.env.REACT_APP_BACKEND_URL + '/api';

// Helper for translation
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

// Category emojis
const getCategoryEmoji = (category) => {
  const emojis = {
    'culture': '🏛️',
    'food': '🍽️',
    'gastronomie': '🍷',
    'nature': '🌳',
    'adventure': '🏔️',
    'shopping': '🛍️',
    'architecture': '🏗️',
    'nightlife': '🌃',
    'family': '👨‍👩‍👧‍👦',
    'boat': '⛵',
    'beach': '🏖️',
    'museum': '🖼️'
  };
  return emojis[category?.toLowerCase()] || '✨';
};

const ActivityDetailPagePremium = () => {
  const { id } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lightboxIndex, setLightboxIndex] = useState(-1);
  const [copied, setCopied] = useState(false);
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);

  const userSession = localStorage.getItem('user_session') || '';
  const userStatusStr = localStorage.getItem('user_status');
  const userStatus = userStatusStr ? JSON.parse(userStatusStr) : { is_premium: false };

  // Fetch activity and similar activities
  useEffect(() => {
    // 🆕 MARQUER qu'on est sur la page de détail (pour détecter le retour arrière natif)
    sessionStorage.setItem('was_on_detail_page', 'true');
    
    const fetchActivity = async () => {
      setLoading(true);
      try {
        const lang = i18n.language.slice(0, 2);
        const response = await axios.get(`${API}/activities/${id}?language=${lang}`);
        setActivity(response.data);
        
        // Fetch similar activities (mock for now - would use category/location filtering)
        // You can implement a backend endpoint for this
        // For now, we'll leave it empty and it won't show
      } catch (err) {
        console.error('Error fetching activity:', err);
        setError(err?.response?.data?.detail || 'Failed to load activity');
      } finally {
        setLoading(false);
      }
    };

    fetchActivity();
  }, [id, i18n.language]);

  // Images
  const images = useMemo(() => {
    if (!activity) return [];
    if (activity.images && Array.isArray(activity.images) && activity.images.length > 0) {
      return activity.images;
    }
    if (activity.image_url) {
      return [activity.image_url];
    }
    return [];
  }, [activity]);

  // Highlights (auto-generate from activity data)
  const highlights = useMemo(() => {
    if (!activity) return [];
    
    const items = [];
    
    // Category-based highlights
    if (activity.category === 'food' || activity.category === 'gastronomie') {
      items.push({ icon: '🍽️', text: tKey(t, i18n, 'highlight_authentic', { 
        fr: 'Cuisine authentique et produits frais', 
        en: 'Authentic cuisine and fresh products',
        es: 'Cocina auténtica y productos frescos',
        de: 'Authentische Küche und frische Produkte'
      })});
    }
    
    if (activity.category === 'culture') {
      items.push({ icon: '🏛️', text: tKey(t, i18n, 'highlight_heritage', { 
        fr: 'Patrimoine culturel unique', 
        en: 'Unique cultural heritage',
        es: 'Patrimonio cultural único',
        de: 'Einzigartiges Kulturerbe'
      })});
    }
    
    if (activity.category === 'nature') {
      items.push({ icon: '🌳', text: tKey(t, i18n, 'highlight_nature', { 
        fr: 'Paysages naturels époustouflants', 
        en: 'Breathtaking natural landscapes',
        es: 'Paisajes naturales impresionantes',
        de: 'Atemberaubende Naturlandschaften'
      })});
    }
    
    // Distance-based
    if (activity.distance_from_center <= 2) {
      items.push({ icon: '🚶', text: tKey(t, i18n, 'highlight_walking', { 
        fr: 'Facilement accessible à pied', 
        en: 'Easily accessible on foot',
        es: 'Fácilmente accesible a pie',
        de: 'Leicht zu Fuß erreichbar'
      })});
    }
    
    // Photo-worthy
    items.push({ icon: '📸', text: tKey(t, i18n, 'highlight_photos', { 
      fr: 'Idéal pour les photos', 
      en: 'Perfect for photos',
      es: 'Perfecto para fotos',
      de: 'Perfekt für Fotos'
    })});
    
    // Local experience
    items.push({ icon: '✨', text: tKey(t, i18n, 'highlight_local', { 
      fr: 'Expérience locale authentique', 
      en: 'Authentic local experience',
      es: 'Experiencia local auténtica',
      de: 'Authentisches lokales Erlebnis'
    })});
    
    return items.slice(0, 5); // Max 5
  }, [activity, t, i18n]);

  // Good to Know section (auto-generated tips)
  const goodToKnow = useMemo(() => {
    if (!activity) return [];
    
    const tips = [];
    
    // Best time to visit
    tips.push({
      icon: '⏰',
      title: tKey(t, i18n, 'best_time', { fr: 'Meilleur moment', en: 'Best time', es: 'Mejor momento', de: 'Beste Zeit' }),
      text: tKey(t, i18n, 'best_time_tip', { 
        fr: 'Venez tôt le matin ou en fin d\'après-midi pour éviter la foule',
        en: 'Come early morning or late afternoon to avoid crowds',
        es: 'Ven temprano por la mañana o al final de la tarde para evitar multitudes',
        de: 'Kommen Sie früh morgens oder am späten Nachmittag, um Menschenmengen zu vermeiden'
      })
    });
    
    // Accessibility
    if (activity.distance_from_center <= 3) {
      tips.push({
        icon: '♿',
        title: tKey(t, i18n, 'accessibility', { fr: 'Accessibilité', en: 'Accessibility', es: 'Accesibilidad', de: 'Zugänglichkeit' }),
        text: tKey(t, i18n, 'accessibility_tip', { 
          fr: 'Accessible en transports en commun et adapté aux personnes à mobilité réduite',
          en: 'Accessible by public transport and adapted for people with reduced mobility',
          es: 'Accesible en transporte público y adaptado para personas con movilidad reducida',
          de: 'Mit öffentlichen Verkehrsmitteln erreichbar und für Menschen mit eingeschränkter Mobilität geeignet'
        })
      });
    }
    
    // Local tips
    tips.push({
      icon: '💡',
      title: tKey(t, i18n, 'local_tip', { fr: 'Conseil local', en: 'Local tip', es: 'Consejo local', de: 'Lokaler Tipp' }),
      text: tKey(t, i18n, 'local_tip_text', { 
        fr: 'Préférez les entrées moins touristiques pour une expérience plus authentique',
        en: 'Prefer less touristy entrances for a more authentic experience',
        es: 'Prefiere las entradas menos turísticas para una experiencia más auténtica',
        de: 'Bevorzugen Sie weniger touristische Eingänge für ein authentischeres Erlebnis'
      })
    });
    
    return tips;
  }, [activity, t, i18n]);

  // Similar activities (mock data - would be fetched from API in production)
  const [similarActivities, setSimilarActivities] = useState([]);

  // Navigation handlers
  const openGoogleMaps = () => {
    if (!activity?.coordinates || activity.coordinates.length < 2) return;
    const [lat, lng] = activity.coordinates;
    const q = encodeURIComponent(activity.name || 'Activity');
    window.open(`https://www.google.com/maps/search/?api=1&query=${lat},${lng}(${q})`, '_blank');
  };

  const openWaze = () => {
    if (!activity?.coordinates || activity.coordinates.length < 2) return;
    const [lat, lng] = activity.coordinates;
    window.open(`https://waze.com/ul?ll=${lat}%2C${lng}&navigate=yes`, '_blank');
  };

  const openAppleMaps = () => {
    if (!activity?.coordinates || activity.coordinates.length < 2) return;
    const [lat, lng] = activity.coordinates;
    const url = isIOS()
      ? `maps://?daddr=${lat},${lng}`
      : `https://maps.apple.com/?daddr=${lat},${lng}`;
    window.open(url, '_blank');
  };

  // Static map click handler
  const openStaticMapInGoogleMaps = () => {
    openGoogleMaps();
  };

  // Share handlers
  const shareToWhatsApp = () => {
    const url = encodeURIComponent(window.location.href);
    const text = encodeURIComponent(activity?.name || 'Check out this activity');
    window.open(`https://wa.me/?text=${text}%20${url}`, '_blank');
  };

  const shareToFacebook = () => {
    const url = encodeURIComponent(window.location.href);
    window.open(`https://www.facebook.com/sharer/sharer.php?u=${url}`, '_blank');
  };

  const shareToTwitter = () => {
    const url = encodeURIComponent(window.location.href);
    const text = encodeURIComponent(activity?.name || 'Check out this activity');
    window.open(`https://twitter.com/intent/tweet?url=${url}&text=${text}`, '_blank');
  };

  const shareViaEmail = () => {
    const subject = encodeURIComponent(activity?.name || 'Check out this activity');
    const body = encodeURIComponent(`${activity?.name}\n\n${window.location.href}`);
    window.location.href = `mailto:?subject=${subject}&body=${body}`;
  };

  const copyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Affiliate links with tracking
  const getAffiliateLink = (provider) => {
    const base = activity?.affiliate_links?.[provider];
    if (!base) return null;
    const separator = base.includes('?') ? '&' : '?';
    return `${base}${separator}affid=TTT&activity_id=${id}`;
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

  // Loading state
  if (loading) {
    return (
      <div className="activity-premium loading-state">
        <div className="loading-spinner-premium">
          <div className="spinner-premium"></div>
          <p>{tKey(t, i18n, 'loading', { fr: 'Chargement...', en: 'Loading...', es: 'Cargando...', de: 'Lädt...' })}</p>
        </div>
      </div>
    );
  }

  // Error state
  if (error || !activity) {
    return (
      <div className="activity-premium error-state">
        <div className="error-box-premium">
          <h2>{tKey(t, i18n, 'error', { fr: 'Erreur', en: 'Error', es: 'Error', de: 'Fehler' })}</h2>
          <p>{error || 'Activity not found'}</p>
          <button className="btn-back-premium" onClick={() => {
            // Utiliser React Router state au lieu de storage (évite problèmes avec StrictMode)
            console.log('🔙 [DetailPagePremium] Back button clicked - using Router state');
            navigate('/results', { state: { fromDetail: true, skipLoading: true } });
          }}>
            <ArrowLeft className="icon" />
            {tKey(t, i18n, 'back', { fr: 'Retour', en: 'Back', es: 'Volver', de: 'Zurück' })}
          </button>
        </div>
      </div>
    );
  }

  const locale = i18n.language === 'en' ? 'en-US' : i18n.language === 'de' ? 'de-DE' : i18n.language === 'es' ? 'es-ES' : 'fr-FR';

  return (
    <div className="activity-premium">
      {/* Top floating back button */}
      <button className="floating-back-btn" onClick={() => {
        // Utiliser React Router state au lieu de storage (évite problèmes avec StrictMode)
        console.log('🔙 [DetailPagePremium] Back button clicked - using Router state');
        navigate('/results', { state: { fromDetail: true, skipLoading: true } });
      }}>
        <ArrowLeft className="icon" />
      </button>

      {/* HERO SECTION */}
      <div className="hero-section-premium">
        {images.length > 0 ? (
          <>
            <div className="hero-image-wrapper" onClick={() => setLightboxIndex(0)}>
              <img src={images[0]} alt={activity.name} className="hero-image" />
              <div className="hero-gradient"></div>
              <div className="hero-content">
                <div className="hero-category">
                  <span className="category-emoji">{getCategoryEmoji(activity.category)}</span>
                  <span className="category-text">{activity.category}</span>
                </div>
                <h1 className="hero-title">{activity.name}</h1>
              </div>
              {images.length > 1 && (
                <div className="gallery-indicator">
                  <Camera className="icon" />
                  <span>{images.length}</span>
                </div>
              )}
            </div>
          </>
        ) : (
          <div className="hero-placeholder">
            <h1 className="hero-title-alt">{activity.name}</h1>
          </div>
        )}
      </div>

      {/* MINI GALLERY */}
      {images.length > 1 && (
        <div className="mini-gallery-section">
          <div className="mini-gallery-scroll">
            {images.slice(0, 6).map((img, idx) => (
              <div key={idx} className="mini-gallery-item" onClick={() => setLightboxIndex(idx)}>
                <img src={img} alt={`${activity.name} ${idx + 1}`} />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* MAIN CONTENT */}
      <div className="content-premium">
        
        {/* NAVIGATION BLOCK - Y ALLER FACILEMENT */}
        {activity.coordinates && activity.coordinates.length >= 2 && (
          <section className="navigation-section-premium">
            <h2 className="section-title-premium">
              <Navigation className="icon" />
              {tKey(t, i18n, 'easy_access', { fr: 'Y aller facilement', en: 'Easy access', es: 'Cómo llegar', de: 'Einfacher Zugang' })}
            </h2>
            
            <div className="static-map-preview" onClick={openStaticMapInGoogleMaps}>
              <img 
                src={`${API}/maps/static?lat=${activity.coordinates[0]}&lng=${activity.coordinates[1]}&zoom=14&size=600x300`}
                alt={tKey(t, i18n, 'map', { fr: 'Carte', en: 'Map', es: 'Mapa', de: 'Karte' })}
                className="static-map-image"
              />
              <div className="map-overlay">
                <span className="map-overlay-text">
                  {tKey(t, i18n, 'click_to_open', { fr: 'Cliquer pour ouvrir dans Maps', en: 'Click to open in Maps', es: 'Haz clic para abrir en Maps', de: 'Klicken Sie, um in Maps zu öffnen' })}
                </span>
              </div>
            </div>
            
            <div className="navigation-buttons-grid">
              <button className="nav-btn-large google" onClick={openGoogleMaps}>
                <MapPin className="icon" />
                <span>Google Maps</span>
              </button>
              <button className="nav-btn-large waze" onClick={openWaze}>
                <Navigation className="icon" />
                <span>Waze</span>
              </button>
              {isIOS() && (
                <button className="nav-btn-large apple" onClick={openAppleMaps}>
                  <MapPin className="icon" />
                  <span>Apple Plans</span>
                </button>
              )}
            </div>
          </section>
        )}

        {/* COORDONNÉES & INFORMATIONS PRATIQUES */}
        <section className="contact-info-section-premium">
          <h2 className="section-title-premium">
            <Info className="icon" />
            {tKey(t, i18n, 'contact_info', { 
              fr: 'Coordonnées & Informations pratiques', 
              en: 'Contact & Practical Information', 
              es: 'Contacto e Información útil', 
              de: 'Kontakt & Nützliche Infos' 
            })}
          </h2>
          
          <div className="contact-info-grid">
            {/* City & Country */}
            <div className="contact-info-item">
              <MapPin className="contact-icon" />
              <div className="contact-content">
                <span className="contact-label">{tKey(t, i18n, 'location', { fr: 'Localisation', en: 'Location', es: 'Ubicación', de: 'Standort' })}</span>
                <span className="contact-value">{activity.city}{activity.country && `, ${activity.country}`}</span>
              </div>
            </div>

            {/* Distance from center */}
            {activity.distance_from_center && (
              <div className="contact-info-item">
                <MapPin className="contact-icon" />
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'distance', { fr: 'Distance du centre', en: 'Distance from center', es: 'Distancia del centro', de: 'Entfernung vom Zentrum' })}</span>
                  <span className="contact-value">~{activity.distance_from_center} km</span>
                </div>
              </div>
            )}

            {/* Full Address (if available) */}
            {activity.full_address && (
              <div className="contact-info-item">
                <MapPin className="contact-icon" />
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'address', { fr: 'Adresse complète', en: 'Full address', es: 'Dirección completa', de: 'Vollständige Adresse' })}</span>
                  <span className="contact-value">{activity.full_address}</span>
                </div>
              </div>
            )}

            {/* District/Neighborhood (if available) */}
            {(activity.district || activity.neighborhood) && (
              <div className="contact-info-item">
                <MapPin className="contact-icon" />
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'district', { fr: 'Quartier', en: 'District', es: 'Barrio', de: 'Viertel' })}</span>
                  <span className="contact-value">{activity.district || activity.neighborhood}</span>
                </div>
              </div>
            )}

            {/* Phone (click-to-call if available) */}
            {activity.phone && (
              <div className="contact-info-item clickable" onClick={() => window.location.href = `tel:${activity.phone}`}>
                <span className="contact-icon">📞</span>
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'phone', { fr: 'Téléphone', en: 'Phone', es: 'Teléfono', de: 'Telefon' })}</span>
                  <span className="contact-value contact-link">{activity.phone}</span>
                </div>
              </div>
            )}

            {/* Website (clickable if available) */}
            {activity.website && (
              <div className="contact-info-item clickable" onClick={() => window.open(activity.website, '_blank')}>
                <ExternalLink className="contact-icon" />
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'website', { fr: 'Site web', en: 'Website', es: 'Sitio web', de: 'Webseite' })}</span>
                  <span className="contact-value contact-link">{activity.website}</span>
                </div>
              </div>
            )}

            {/* Email (if available) */}
            {activity.email && (
              <div className="contact-info-item clickable" onClick={() => window.location.href = `mailto:${activity.email}`}>
                <span className="contact-icon">✉️</span>
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'email', { fr: 'Email', en: 'Email', es: 'Correo', de: 'E-Mail' })}</span>
                  <span className="contact-value contact-link">{activity.email}</span>
                </div>
              </div>
            )}

            {/* Opening Hours (if available) */}
            {activity.opening_hours && (
              <div className="contact-info-item">
                <Clock className="contact-icon" />
                <div className="contact-content">
                  <span className="contact-label">{tKey(t, i18n, 'opening_hours', { fr: "Horaires d'ouverture", en: 'Opening hours', es: 'Horarios', de: 'Öffnungszeiten' })}</span>
                  <span className="contact-value">{activity.opening_hours}</span>
                </div>
              </div>
            )}
          </div>
        </section>

        {/* DURATION & SCHEDULE */}
        <section className="timing-section-premium">
          <div className="chips-container">
            {activity.duration_minutes && (
              <div className="chip-premium">
                <Clock className="icon" />
                <span>{Math.floor(activity.duration_minutes / 60)}h{activity.duration_minutes % 60 > 0 ? Math.floor(activity.duration_minutes % 60) : ''}</span>
              </div>
            )}
            {activity.opening_hours && (
              <div className="chip-premium">
                <Calendar className="icon" />
                <span>{activity.opening_hours}</span>
              </div>
            )}
          </div>
        </section>

        {/* HIGHLIGHTS */}
        {highlights.length > 0 && (
          <section className="highlights-section-premium">
            <h2 className="section-title-premium">
              <Sparkles className="icon" />
              {tKey(t, i18n, 'highlights', { fr: 'Points forts', en: 'Highlights', es: 'Destacados', de: 'Höhepunkte' })}
            </h2>
            <div className="highlights-list">
              {highlights.map((item, idx) => (
                <div key={idx} className="highlight-item">
                  <span className="highlight-icon">{item.icon}</span>
                  <span className="highlight-text">{item.text}</span>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* ENHANCED DESCRIPTION */}
        {activity.description && (
          <section className="description-section-premium enhanced">
            <h2 className="section-title-premium">
              {tKey(t, i18n, 'about', { fr: 'À propos', en: 'About', es: 'Acerca de', de: 'Über' })}
            </h2>
            <div className="description-text-premium enhanced-text">
              {activity.description.split('\n\n').map((para, idx) => (
                para.trim() && <p key={idx} className="description-paragraph">{para}</p>
              ))}
            </div>
          </section>
        )}

        {/* REVIEWS */}
        {(activity.tripadvisor_rating > 0 || activity.google_rating > 0) && (
          <section className="reviews-section-premium">
            <h2 className="section-title-premium">
              <Star className="icon" />
              {tKey(t, i18n, 'reviews', { fr: 'Avis', en: 'Reviews', es: 'Reseñas', de: 'Bewertungen' })}
            </h2>
            <div className="reviews-cards">
              {activity.tripadvisor_rating > 0 && (
                <div className="review-card tripadvisor">
                  <div className="review-header">
                    <span className="review-logo">TripAdvisor</span>
                  </div>
                  <div className="review-score">
                    <Star className="icon-star" />
                    <span className="score">{activity.tripadvisor_rating}</span>
                    <span className="max">/ 5</span>
                  </div>
                  <div className="review-count">
                    {activity.tripadvisor_reviews?.toLocaleString()} {tKey(t, i18n, 'reviews', { fr: 'avis', en: 'reviews', es: 'reseñas', de: 'Bewertungen' })}
                  </div>
                </div>
              )}
              {activity.google_rating > 0 && (
                <div className="review-card google">
                  <div className="review-header">
                    <span className="review-logo">Google</span>
                  </div>
                  <div className="review-score">
                    <Star className="icon-star" />
                    <span className="score">{activity.google_rating}</span>
                    <span className="max">/ 5</span>
                  </div>
                  <div className="review-count">
                    {activity.google_reviews?.toLocaleString()} {tKey(t, i18n, 'reviews', { fr: 'avis', en: 'reviews', es: 'reseñas', de: 'Bewertungen' })}
                  </div>
                </div>
              )}
            </div>
          </section>
        )}

        {/* GOOD TO KNOW */}
        {goodToKnow.length > 0 && (
          <section className="good-to-know-section-premium">
            <h2 className="section-title-premium">
              <Info className="icon" />
              {tKey(t, i18n, 'good_to_know', { fr: 'Bon à savoir', en: 'Good to know', es: 'Bueno saber', de: 'Gut zu wissen' })}
            </h2>
            <div className="good-to-know-list">
              {goodToKnow.map((tip, idx) => (
                <div key={idx} className="good-to-know-item">
                  <div className="tip-icon">{tip.icon}</div>
                  <div className="tip-content">
                    <h4 className="tip-title">{tip.title}</h4>
                    <p className="tip-text">{tip.text}</p>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* BOOKING CTA */}
        <section className="booking-section-premium">
          <h2 className="section-title-premium">
            <Award className="icon" />
            {tKey(t, i18n, 'book_now', { fr: 'Réserver maintenant', en: 'Book now', es: 'Reservar ahora', de: 'Jetzt buchen' })}
          </h2>
          <div className="booking-buttons">
            {getAffiliateLink('getyourguide') && (
              <a href={getAffiliateLink('getyourguide')} target="_blank" rel="noopener noreferrer" className="booking-btn getyourguide">
                <span className="btn-icon">🎫</span>
                <span className="btn-text">GetYourGuide</span>
                <ExternalLink className="btn-external" />
              </a>
            )}
            {getAffiliateLink('viator') && (
              <a href={getAffiliateLink('viator')} target="_blank" rel="noopener noreferrer" className="booking-btn viator">
                <span className="btn-icon">🧭</span>
                <span className="btn-text">Viator</span>
                <ExternalLink className="btn-external" />
              </a>
            )}
            {getAffiliateLink('klook') && (
              <a href={getAffiliateLink('klook')} target="_blank" rel="noopener noreferrer" className="booking-btn klook">
                <span className="btn-icon">✈️</span>
                <span className="btn-text">Klook</span>
                <ExternalLink className="btn-external" />
              </a>
            )}
          </div>
        </section>

        {/* SIMILAR ACTIVITIES */}
        {similarActivities.length > 0 && (
          <section className="similar-activities-section-premium">
            <h2 className="section-title-premium">
              <TrendingUp className="icon" />
              {tKey(t, i18n, 'similar_activities', { fr: 'Activités similaires', en: 'Similar activities', es: 'Actividades similares', de: 'Ähnliche Aktivitäten' })}
            </h2>
            <div className="similar-activities-grid">
              {similarActivities.slice(0, 3).map((similar) => (
                <div key={similar.id} className="similar-activity-card" onClick={() => navigate(`/activity/${similar.id}`)}>
                  <div className="similar-activity-image">
                    <img src={similar.image_url || similar.images?.[0]} alt={similar.name} />
                  </div>
                  <div className="similar-activity-content">
                    <h4 className="similar-activity-title">{similar.name}</h4>
                    <div className="similar-activity-meta">
                      <span className="similar-category">{similar.category}</span>
                      {similar.price && !similar.price.is_free && (
                        <span className="similar-price">{tKey(t, i18n, 'from', { fr: 'Dès', en: 'From', es: 'Desde', de: 'Ab' })} {similar.price.value}€</span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* SHARE */}
        <section className="share-section-premium">
          <h2 className="section-title-premium">
            <Share2 className="icon" />
            {tKey(t, i18n, 'share', { fr: 'Partager', en: 'Share', es: 'Compartir', de: 'Teilen' })}
          </h2>
          <div className="share-buttons-premium">
            <button className="share-btn-premium whatsapp" onClick={shareToWhatsApp}>
              <span className="share-icon">💬</span>
              <span className="share-label">WhatsApp</span>
            </button>
            <button className="share-btn-premium facebook" onClick={shareToFacebook}>
              <span className="share-icon">f</span>
              <span className="share-label">Facebook</span>
            </button>
            <button className="share-btn-premium twitter" onClick={shareToTwitter}>
              <span className="share-icon">𝕏</span>
              <span className="share-label">X</span>
            </button>
            <button className="share-btn-premium email" onClick={shareViaEmail}>
              <span className="share-icon">✉</span>
              <span className="share-label">Email</span>
            </button>
            <button className="share-btn-premium copy" onClick={copyLink}>
              {copied ? <Check className="share-icon-svg" /> : <Copy className="share-icon-svg" />}
              <span className="share-label">{copied ? tKey(t, i18n, 'copied', { fr: 'Copié !', en: 'Copied!', es: '¡Copiado!', de: 'Kopiert!' }) : tKey(t, i18n, 'copy', { fr: 'Copier', en: 'Copy', es: 'Copiar', de: 'Kopieren' })}</span>
            </button>
          </div>
        </section>

        {/* ADSENSE REMOVED: Premium pages ne doivent pas afficher de publicités
            Conforme aux règles Google AdSense */}
      </div>

      {/* LIGHTBOX */}
      {lightboxIndex >= 0 && images[lightboxIndex] && (
        <div className="lightbox-premium" onClick={() => setLightboxIndex(-1)}>
          <button className="lightbox-close-premium" onClick={() => setLightboxIndex(-1)}>
            <X className="icon" />
          </button>
          <button className="lightbox-prev-premium" onClick={(e) => { e.stopPropagation(); prevImage(); }} disabled={lightboxIndex === 0}>
            <ChevronLeft className="icon" />
          </button>
          <img src={images[lightboxIndex]} alt={`${activity.name} ${lightboxIndex + 1}`} onClick={(e) => e.stopPropagation()} />
          <button className="lightbox-next-premium" onClick={(e) => { e.stopPropagation(); nextImage(); }} disabled={lightboxIndex === images.length - 1}>
            <ChevronRight className="icon" />
          </button>
          <div className="lightbox-counter-premium">
            {lightboxIndex + 1} / {images.length}
          </div>
        </div>
      )}

      {/* BOTTOM NAV */}
      <NavigationBar 
        userSession={userSession} 
        userStatus={userStatus}
        onTTTShopClick={() => setShowTTTShop(true)}
        onPremiumClick={() => setShowPremiumModal(true)}
        onFeedbackClick={() => setShowFeedbackModal(true)}
        onSettingsClick={() => setShowSettingsModal(true)}
      />

      {/* Modals */}
      <OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
      />

      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        userSession={userSession}
      />

      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />

      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />
    </div>
  );
};

export default ActivityDetailPagePremium;
