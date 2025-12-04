import React from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from "./card";
import { Badge } from "./badge";
import { Button } from "./button";
import { 
  Heart, Star, MapPin, Clock, ExternalLink, Share2, 
  Crown, Sparkles, TreePine, Users, Award, Camera, Ticket
} from 'lucide-react';
import './ActivityCard.css';

const ActivityCard = ({ 
  activity, 
  onAddToFavorites, 
  onRemoveFromFavorites, 
  onShare, 
  onRate,
  isFavorite = false,
  showPremiumFeatures = false 
}) => {
  const { t } = useTranslation();
  const navigate = useNavigate();

  // Get authenticity badge properties
  const getAuthenticityBadge = () => {
    if (!showPremiumFeatures || !activity.authenticity_score) return null;

    if (activity.authenticity_score >= 80) {
      return {
        text: "✨ Trésor caché",
        className: "bg-purple-100 text-purple-800 border-purple-200",
        icon: <Sparkles className="h-3 w-3" />
      };
    } else if (activity.authenticity_score >= 60) {
      return {
        text: "🌿 Hors sentiers battus",
        className: "bg-green-100 text-green-800 border-green-200",
        icon: <TreePine className="h-3 w-3" />
      };
    }
    return null;
  };

  const authenticityBadge = getAuthenticityBadge();

  const openDetail = (e) => {
    e.preventDefault();
    // Marquer dans l'historique qu'on va vers la page de détail
    // Cela permettra de détecter le bouton retour
    window.history.replaceState({ ...window.history.state, fromResults: true }, '');
    navigate(`/activity/${activity.id}`, { state: { activity } });
  };

  // Get unique image for this activity
  const getActivityImage = () => {
    // Priority 1: Use first image from images array (multiple validated images)
    if (activity.images && Array.isArray(activity.images) && activity.images.length > 0) {
      return activity.images[0];
    }
    
    // Priority 2: Use single image_url
    if (activity.image_url && !activity.image_url.includes('photo-1488646953014')) {
      return activity.image_url;
    }
    
    // Priority 3: Generate unique fallback based on activity details
    const fallbackId = Math.abs(activity.id.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0)) % 1000;
    return `https://images.unsplash.com/photo-${fallbackId}?w=800&h=600&fit=crop&q=80`;
  };

  return (
    <Card className="activity-card-enhanced">
      {/* Image with overlay badges */}
      <div className="activity-card-image">
        <a href={`/activity/${activity.id}`} onClick={openDetail}>
          <img
            src={getActivityImage()}
            alt={activity.title}
            onError={(e) => {
              // Fallback to a unique default image per activity
              const fallbackId = Math.abs(activity.id.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0)) % 100;
              e.target.src = `https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&h=600&fit=crop&sig=${fallbackId}`;
            }}
          />
        </a>
        
        {/* Premium badges overlay */}
        <div className="absolute top-2 left-2 flex flex-col gap-1">
          {authenticityBadge && (
            <Badge className={`${authenticityBadge.className} text-xs flex items-center gap-1`}>
              {authenticityBadge.icon}
              {authenticityBadge.text}
            </Badge>
          )}
          
          {showPremiumFeatures && activity.unique_experience && (
            <Badge className="bg-orange-100 text-orange-800 border-orange-200 text-xs flex items-center gap-1">
              <Award className="h-3 w-3" />
              Expérience unique
            </Badge>
          )}
          
          {showPremiumFeatures && activity.local_guide_available && (
            <Badge className="bg-blue-100 text-blue-800 border-blue-200 text-xs flex items-center gap-1">
              <Users className="h-3 w-3" />
              Guide local
            </Badge>
          )}
        </div>

        {/* Distance and duration overlay */}
        <div className="activity-metadata">
          <div className="metadata-badge">
            <MapPin className="metadata-badge-icon" />
            <span>{activity.distance_from_center}km</span>
          </div>
          <div className="metadata-badge">
            <Clock className="metadata-badge-icon" />
            <span>{Math.floor(activity.duration_minutes / 60)}h{activity.duration_minutes % 60 > 0 ? Math.floor(activity.duration_minutes % 60) : ''}</span>
          </div>
        </div>

        {/* Favorite button - More visible */}
        <Button
          size="sm"
          variant={isFavorite ? "default" : "outline"}
          className={`absolute bottom-2 right-2 h-10 w-10 p-0 ${
            isFavorite 
              ? 'bg-red-500 hover:bg-red-600 text-white shadow-lg' 
              : 'bg-white/90 hover:bg-red-50 border-2 border-red-200 hover:border-red-300 text-red-500 shadow-md'
          }`}
          onClick={() => isFavorite ? onRemoveFromFavorites(activity) : onAddToFavorites(activity)}
        >
          <Heart className={`h-5 w-5 ${isFavorite ? 'fill-current' : ''}`} />
        </Button>
      </div>

      <CardHeader className="pb-3 px-4 pt-4">
        <CardTitle className="text-lg font-bold line-clamp-2 mb-2" style={{ minHeight: '56px' }}>
          <a href={`/activity/${activity.id}`} onClick={openDetail} className="hover:underline text-gray-900 dark:text-gray-100">
            {activity.title}
          </a>
        </CardTitle>
        
        {/* Rating and category */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {activity.average_rating > 0 && (
              <div className="flex items-center gap-1">
                <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                <span className="text-sm font-medium">{activity.average_rating.toFixed(1)}</span>
                <span className="text-xs text-gray-500 dark:text-gray-400">({activity.rating_count})</span>
              </div>
            )}
          </div>
          
          <Badge variant="outline" className="text-xs">
            {activity.category}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="activity-card-content pt-0">
        <p className="activity-card-description">
          {activity.description}
        </p>

        {/* Premium category info */}
        {showPremiumFeatures && (activity.premium_category || activity.premium_subcategory) && (
          <div className="mb-4 p-2 bg-blue-50 rounded border border-blue-200">
            <div className="flex items-center gap-2 mb-1">
              <Crown className="h-4 w-4 text-blue-600" />
              <span className="text-sm font-medium text-blue-800">{t('premium_category')}</span>
            </div>
            
            {activity.premium_category && (
              <Badge variant="outline" className="text-xs mr-2 mb-1">
                {activity.premium_category}
              </Badge>
            )}
            
            {activity.premium_subcategory && (
              <Badge variant="outline" className="text-xs bg-blue-100">
                {activity.premium_subcategory}
              </Badge>
            )}
          </div>
        )}

        {/* Action buttons */}
        <div className="flex gap-2">
          <Button 
            variant="outline" 
            size="sm" 
            className="flex-1"
            onClick={() => window.open(activity.google_maps_url, '_blank')}
          >
            <MapPin className="h-4 w-4 mr-1" />
            {t('view_on_map')}
          </Button>
          
          <Button 
            variant="outline" 
            size="sm"
            onClick={() => onShare(activity)}
          >
            <Share2 className="h-4 w-4" />
          </Button>
          
          <Button 
            variant="outline" 
            size="sm"
            onClick={() => onRate(activity)}
          >
            <Star className="h-4 w-4" />
          </Button>
        </div>

        {/* Enhanced Affiliate Booking Links */}
        <div className="affiliate-buttons-section">
          <p className="affiliate-buttons-label">
            <Ticket className="h-4 w-4 text-blue-600" />
            {t('book_via') || 'Réserver'}:
          </p>
          <div className="affiliate-buttons-grid">
            {/* GetYourGuide */}
            <a
              href={activity.affiliate_links?.getyourguide || "https://www.getyourguide.com/?partner_id=DRMNRGK&utm_medium=online_publisher&cmp=TTT"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button affiliate-button-getyourguide"
              title="Réserver sur GetYourGuide"
            >
              <span className="affiliate-button-icon">🎟️</span>
              <span className="affiliate-button-text">GetYourGuide</span>
            </a>

            {/* Viator */}
            <a
              href={activity.affiliate_links?.viator || "https://www.viator.com/?pid=P00268279&mcid=42383&medium=link&medium_version=selector&campaign=TTT"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button affiliate-button-viator"
              title="Réserver sur Viator"
            >
              <span className="affiliate-button-icon">🧭</span>
              <span className="affiliate-button-text">Viator</span>
            </a>

            {/* Klook */}
            <a
              href={activity.affiliate_links?.klook || "https://affiliate.klook.com/redirect?aid=98536&aff_adid=1123169&k_site=https%3A%2F%2Fwww.klook.com%2F"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button affiliate-button-klook"
              title="Réserver sur Klook"
            >
              <span className="affiliate-button-icon">✈️</span>
              <span className="affiliate-button-text">Klook</span>
            </a>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default ActivityCard;
