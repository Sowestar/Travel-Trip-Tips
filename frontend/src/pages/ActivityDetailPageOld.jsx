import React, { useEffect, useMemo, useState } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import axios from 'axios';
import {
  MapPin, Clock, ExternalLink, Navigation, Share2, ArrowLeft, Ticket, Star, Image as ImageIcon, ChevronLeft, ChevronRight
} from 'lucide-react';
import NavigationBar from '../components/NavigationBar';
import AdSenseBlock from '../components/ui/AdSenseBlock';
import useTheme from '../hooks/useTheme';

const tKey = (t, i18n, key, fallbacks) => {
  try { const val = t(key); if (val && val !== key) return val; } catch(e){}
  const lang = (i18n.language || 'en').slice(0,2);
  return (fallbacks && fallbacks[lang]) || fallbacks?.en || key;
};

const isIOS = () => /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;

const formatCurrency = (value, currency, locale) => {
  try { return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(value); } catch(e){ return `${value} ${currency}`; }
};

const useEcbRates = () => {
  const [rates, setRates] = useState(null);
  useEffect(() => {
    const cacheKey = 'ttt_rates_cache';
    const cached = localStorage.getItem(cacheKey);
    if (cached) {
      const obj = JSON.parse(cached);
      if (Date.now() - obj.timestamp < 24*60*60*1000) { setRates(obj.rates); return; }
    }
    fetch('https://api.exchangerate.host/latest?base=EUR')
      .then(r => r.json())
      .then(d => {
        if (d && d.rates) {
          setRates(d.rates);
          localStorage.setItem(cacheKey, JSON.stringify({ timestamp: Date.now(), rates: d.rates }));
        }
      })
      .catch(()=>{});
  }, []);
  return rates;
};

const mapFromCardActivity = (act) => {
  if (!act) return null;
  const city = act.city || '';
  const country = act.country || '';
  const lat = act.coordinates?.[0] ?? act.lat;
  const lng = act.coordinates?.[1] ?? act.lng;
  return {
    id: act.id,
    name: act.title || act.name || '',
    images: act.images || (act.image_url ? [act.image_url] : []),
    category: act.category || act.activity_category || '',
    subcategory: act.premium_subcategory || act.subcategory || '',
    city,
    country,
    lat: lat ?? null,
    lng: lng ?? null,
    price: {
      value: act.price_value || 0,
      currency: 'EUR',
      is_free: !!act.is_free,
      notes: act.price_notes || ''
    },
    duration: act.duration || (act.duration_minutes ? `${Math.floor(act.duration_minutes/60)}h${act.duration_minutes%60||''}` : ''),
    opening_hours: act.opening_hours || '',
    ratings: {
      tripadvisor: act.tripadvisor_rating ? { score: act.tripadvisor_rating, reviews: act.tripadvisor_reviews || 0, url: '' } : undefined,
      google: act.google_rating ? { score: act.google_rating, reviews: act.google_reviews || 0, url: '' } : undefined,
    },
    affiliate_links: act.affiliate_links || {},
    description: act.description || ''
  };
};

const ActivityDetailPage = () => {
  const { id } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const { theme } = useTheme();
  const [activity, setActivity] = useState(mapFromCardActivity(location.state?.activity));
  const [lightboxIndex, setLightboxIndex] = useState(-1);
  const [loading, setLoading] = useState(!location.state?.activity);
  const [error, setError] = useState(null);
  const rates = useEcbRates();

  // Fetch activity from backend; if it fails, keep preloaded
  useEffect(() => {
    const API = process.env.REACT_APP_BACKEND_URL;
    const lang = i18n.language;
    const url = `${API}/api/activities/${id}?language=${lang}`;
    setLoading(true);
    axios.get(url)
      .then(res => {
        setActivity(res.data);
        setError(null);
      })
      .catch(err => {
        // If we already have a preloaded activity from state, use it silently
        if (!location.state?.activity) {
          setError(err?.response?.data?.detail || 'Failed to load activity');
        } else {
          setError(null);
        }
      })
      .finally(() => setLoading(false));
  }, [id, i18n.language]);

  const images = useMemo(() => activity?.images || [], [activity]);

  const openMaps = () => {
    const { lat, lng, name } = activity || {};
    if (lat == null || lng == null) return;
    const q = encodeURIComponent(name || 'Activity');
    window.open(`https://www.google.com/maps/search/?api=1&query=${lat},${lng}(${q})`, '_blank');
  };
  const openWaze = () => {
    const { lat, lng } = activity || {};
    if (lat == null || lng == null) return;
    window.open(`https://waze.com/ul?ll=${lat}%2C${lng}&navigate=yes`, '_blank');
  };
  const openAppleMaps = () => {
    const { lat, lng } = activity || {};
    if (lat == null || lng == null) return;
    const url = isIOS() ? `maps://?daddr=${lat},${lng}` : `https://maps.apple.com/?daddr=${lat},${lng}`;
    window.open(url, '_blank');
  };

  const handleShare = () => {
    const url = window.location.href;
    if (navigator.share) {
      navigator.share({ title: activity?.name, text: activity?.name, url }).catch(()=>{});
    } else {
      navigator.clipboard.writeText(url);
      alert(tKey(t, i18n, 'copy_link', { fr:'Lien copié', en:'Link copied', es:'Enlace copiado', de:'Link kopiert' }));
    }
  };

  const renderPrice = () => {
    if (!activity?.price) return null;
    const { value, currency, is_free, notes } = activity.price;
    const locale = i18n.language === 'en' ? 'en-US' : i18n.language === 'de' ? 'de-DE' : i18n.language === 'es' ? 'es-ES' : 'fr-FR';

    if (is_free) return <div className="price">{tKey(t,i18n,'free',{fr:'Gratuit',en:'Free',es:'Gratis',de:'Kostenlos'})}</div>;

    let displayValue = value;
    let displayCurrency = currency || 'EUR';
    // Keep it simple: ECB conversion only when needed (value in other currency in future)
    return (
      <div className="price">
        {tKey(t,i18n,'from_price',{fr:'À partir de',en:'From',es:'Desde',de:'Ab'})} {formatCurrency(displayValue, displayCurrency, locale)}
        {notes && <div className="price-notes">{notes}</div>}
      </div>
    );
  };

  if (loading) {
    return (
      <div className={`activity-page ${theme}`}>
        <div className="loading"><span className="spinner" /> {tKey(t,i18n,'loading',{fr:'Chargement...',en:'Loading...',es:'Cargando...',de:'Lädt...'})}</div>
      </div>
    );
  }
  if ((error && !activity) || !activity) {
    return (
      <div className={`activity-page ${theme}`}>
        <div className="error">
          <p>{error || 'Activity not found'}</p>
          <button className="btn" onClick={()=>navigate(-1)}><ArrowLeft className="h-4 w-4" /> {tKey(t,i18n,'back',{fr:'Retour',en:'Back',es:'Volver',de:'Zurück'})}</button>
        </div>
        <NavigationBar />
      </div>
    );
  }

  return (
    <div className={`activity-page ${theme}`}>
      {/* Header light controls */}
      <div className="top-actions">
        <button className="icon-btn" onClick={()=>navigate(-1)} aria-label="Back"><ArrowLeft className="h-5 w-5"/></button>
        <div className="spacer"/>
        <button className="icon-btn" onClick={handleShare} aria-label="Share"><Share2 className="h-5 w-5"/></button>
      </div>

      {/* Gallery */}
      <div className="gallery">
        {images && images.length > 0 ? (
          <>
            <div className="hero" onClick={()=>setLightboxIndex(0)}>
              <img src={images[0]} alt={activity.name} className="hero-img"/>
              <div className="hero-overlay"><ImageIcon className="h-5 w-5"/> {tKey(t,i18n,'view_photos',{fr:'Voir les photos',en:'View photos',es:'Ver fotos',de:'Fotos ansehen'})}</div>
            </div>
            {images.length > 1 && (
              <div className="thumbs">
                {images.slice(1,4).map((src, i)=>(
                  <button key={i} className="thumb" onClick={() => setLightboxIndex(i+1)}>
                    <img src={src} alt={`${activity.name} ${i+2}`} />
                  </button>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="hero placeholder"><ImageIcon className="h-8 w-8"/></div>
        )}
      </div>

      {/* Content */}
      <div className="content">
        <h1 className="title">{activity.name}</h1>
        <div className="subtitle">
          <span className="category">{activity.category}</span>
          {activity.subcategory && <span className="sep">•</span>}
          <span className="subcategory">{activity.subcategory}</span>
        </div>

        {/* Location */}
        <div className="location">
          <MapPin className="icon"/>
          <div className="loc-text">{activity.city}{activity.country ? `, ${activity.country}` : ''}</div>
        </div>

        {/* Price */}
        {renderPrice()}

        {/* Duration / Opening hours */}
        <div className="timing">
          <Clock className="icon"/>
          <div>
            <div className="duration"><strong>{tKey(t,i18n,'duration',{fr:'Durée',en:'Duration',es:'Duración',de:'Dauer'})}:</strong> {activity.duration || '—'}</div>
            <div className="opening"><strong>{tKey(t,i18n,'opening_hours',{fr:"Horaires d'ouverture",en:'Opening hours',es:'Horarios',de:'Öffnungszeiten'})}:</strong> {activity.opening_hours || '—'}</div>
          </div>
        </div>

        {/* Description */}
        {activity.description && (
          <div className="description" dangerouslySetInnerHTML={{ __html: activity.description.replace(/\n/g,'<br/>') }} />
        )}

        {/* Ratings */}
        {(activity.ratings?.tripadvisor || activity.ratings?.google) && (
          <div className="ratings">
            {activity.ratings.tripadvisor && (
              <a className="rating-card" href={activity.ratings.tripadvisor.url} target="_blank" rel="noreferrer">
                <Star className="icon"/> TripAdvisor {activity.ratings.tripadvisor.score} / 5 — {activity.ratings.tripadvisor.reviews.toLocaleString()} {tKey(t,i18n,'reviews',{fr:'avis',en:'reviews',es:'reseñas',de:'Bewertungen'})}
              </a>
            )}
            {activity.ratings.google && (
              <a className="rating-card" href={activity.ratings.google.url} target="_blank" rel="noreferrer">
                <Star className="icon"/> Google {activity.ratings.google.score} / 5 — {activity.ratings.google.reviews.toLocaleString()} {tKey(t,i18n,'reviews',{fr:'avis',en:'reviews',es:'reseñas',de:'Bewertungen'})}
              </a>
            )}
          </div>
        )}

        {/* CTAs */}
        <div className="ctas">
          {activity.affiliate_links?.getyourguide && (
            <a className="btn primary" href={activity.affiliate_links.getyourguide} target="_blank" rel="noreferrer"><Ticket className="h-4 w-4"/> {tKey(t,i18n,'book_now',{fr:'Réserver maintenant',en:'Book now',es:'Reservar ahora',de:'Jetzt buchen'})}</a>
          )}
          {activity.affiliate_links?.viator && (
            <a className="btn outline" href={activity.affiliate_links.viator} target="_blank" rel="noreferrer"><Ticket className="h-4 w-4"/> Viator</a>
          )}
          {activity.affiliate_links?.klook && (
            <a className="btn outline" href={activity.affiliate_links.klook} target="_blank" rel="noreferrer"><Ticket className="h-4 w-4"/> Klook</a>
          )}
          <button className="btn outline" onClick={openMaps}><Navigation className="h-4 w-4"/> {tKey(t,i18n,'view_on_map',{fr:'Afficher sur la carte',en:'View on map',es:'Ver en el mapa',de:'Auf Karte anzeigen'})}</button>
          <button className="btn outline" onClick={openWaze}>Waze</button>
          <button className="btn outline" onClick={openAppleMaps}>{tKey(t,i18n,'apple_maps',{fr:'Apple Plans',en:'Apple Maps',es:'Apple Maps',de:'Apple Karten'})}</button>
        </div>

        {/* AdSense bottom block */}
        <div className="ad-bottom">
          <AdSenseBlock
            blockId="inarticle_tips"
            blockName="Conseils TTT"
            slot="2422105667"
            format="fluid"
            layout="in-article"
            fullWidthResponsive={false}
          />
        </div>
      </div>

      {/* Lightbox */}
      {lightboxIndex >= 0 && (
        <div className="lightbox" onClick={()=>setLightboxIndex(-1)}>
          <button className="nav prev" onClick={(e)=>{e.stopPropagation(); setLightboxIndex((lightboxIndex-1+images.length)%images.length);}}><ChevronLeft/></button>
          <img src={images[lightboxIndex]} alt="" className="lightbox-img"/>
          <button className="nav next" onClick={(e)=>{e.stopPropagation(); setLightboxIndex((lightboxIndex+1)%images.length);}}><ChevronRight/></button>
        </div>
      )}

      {/* Bottom Navigation */}
      <NavigationBar />

      <style>{`
        .activity-page { min-height:100vh; background: var(--bg, #000); color:#fff; }
        .top-actions { position:fixed; top:10px; left:10px; right:10px; display:flex; align-items:center; z-index:30; }
        .icon-btn { background:rgba(0,0,0,0.5); color:#fff; border:none; border-radius:999px; padding:10px; }
        .spacer { flex:1; }
        .gallery .hero { position:relative; width:100%; height: 52vh; overflow:hidden; }
        .gallery .hero-img { width:100%; height:100%; object-fit:cover; display:block; opacity:0; animation:fadeIn 0.6s forwards; }
        @keyframes fadeIn { to { opacity:1; } }
        .hero-overlay { position:absolute; bottom:12px; right:12px; background:rgba(0,0,0,0.55); color:#fff; padding:6px 10px; border-radius:8px; display:flex; align-items:center; gap:6px; }
        .thumbs { display:flex; gap:8px; padding:10px; overflow:auto; }
        .thumb { width:90px; height:64px; border-radius:8px; overflow:hidden; border:1px solid #333; }
        .thumb img { width:100%; height:100%; object-fit:cover; display:block; }
        .content { padding: 16px; max-width: 960px; margin: -12px auto 96px; background: transparent; }
        .title { font-size: 1.6rem; font-weight: 800; margin: 12px 0 4px; }
        .subtitle { color:#9ca3af; display:flex; align-items:center; gap:8px; margin-bottom:10px; }
        .location, .timing { display:flex; align-items:flex-start; gap:10px; margin: 12px 0; }
        .icon { width:18px; height:18px; color:#9ca3af; margin-top:2px; }
        .price { font-size: 1.1rem; font-weight: 600; margin: 10px 0; }
        .price-notes { font-size: 0.95rem; color:#d1d5db; }
        .description { line-height:1.8; margin: 14px 0; color:#e5e7eb; }
        .ratings { display:flex; flex-wrap:wrap; gap:10px; margin:10px 0; }
        .rating-card { display:flex; gap:8px; align-items:center; padding:10px 12px; border:1px solid #333; border-radius:10px; text-decoration:none; color:#e5e7eb; }
        .ctas { position:sticky; bottom:84px; display:flex; flex-wrap:wrap; gap:8px; background:transparent; padding:8px 0; }
        .btn { display:inline-flex; align-items:center; gap:6px; border-radius:12px; padding:12px 16px; border:1px solid #444; background:#111; color:#fff; cursor:pointer; font-weight:600; }
        .btn.primary { background: linear-gradient(135deg, #8a2be2 0%, #40e0d0 100%); color:#fff; border: none; }
        .btn.outline { background: #111; }
        .ad-bottom { margin: 24px 0; }
        .lightbox { position:fixed; inset:0; background:rgba(0,0,0,0.9); z-index:40; display:flex; align-items:center; justify-content:center; }
        .lightbox-img { max-width: 90vw; max-height: 80vh; }
        .lightbox .nav { position:absolute; top:50%; transform:translateY(-50%); background:rgba(255,255,255,0.2); color:#fff; border:none; padding:10px; border-radius:999px; }
        .lightbox .prev { left:20px; }
        .lightbox .next { right:20px; }
        @media (min-width: 1024px){ .title { font-size:2.1rem;} .gallery .hero{ height:60vh;} }
      `}</style>
    </div>
  );
};

export default ActivityDetailPage;
