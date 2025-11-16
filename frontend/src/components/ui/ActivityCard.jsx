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
        <div className="absolute top-2 right-2 flex flex-col gap-1">
          <Badge variant="secondary" className="bg-black/70 text-white text-xs">
            <MapPin className="h-3 w-3 mr-1" />
            {activity.distance_from_center}km
          </Badge>
          <Badge variant="secondary" className="bg-black/70 text-white text-xs">
            <Clock className="h-3 w-3 mr-1" />
            {Math.floor(activity.duration_minutes / 60)}h{activity.duration_minutes % 60 > 0 ? Math.floor(activity.duration_minutes % 60) : ''}
          </Badge>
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

      <CardHeader className="pb-3">
        <CardTitle className="text-lg line-clamp-2">
          <a href={`/activity/${activity.id}`} onClick={openDetail} className="hover:underline">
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
                <span className="text-xs text-gray-500">({activity.rating_count})</span>
              </div>
            )}
          </div>
          
          <Badge variant="outline" className="text-xs">
            {activity.category}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="pt-0">
        <p className="text-sm text-gray-600 mb-4 line-clamp-3">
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

        {/* Affiliate Booking Links - Updated */}
        <div className="mt-4 pt-4 border-t border-gray-200">
          <p className="text-sm font-semibold text-gray-800 flex items-center gap-2 mb-3">
            <ExternalLink className="h-4 w-4 text-blue-600" />
            {t('book_via')}:
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {/* GetYourGuide */}
            <a
              href={process.env.REACT_APP_GETYOURGUIDE_URL || "https://www.getyourguide.com/?partner_id=DRMNRGK&utm_medium=online_publisher&cmp=TTT"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button-card"
              style={{
                background: 'linear-gradient(135deg, #fff 0%, #f0f7ff 100%)',
                border: '1px solid #e0e7ff',
                borderRadius: '12px',
                padding: '12px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>GetYourGuide</span>
              <ExternalLink className="h-4 w-4 text-blue-500" />
            </a>

            {/* Viator */}
            <a
              href={process.env.REACT_APP_VIATOR_URL || "https://www.viator.com/?pid=P00268279&mcid=42383&medium=link&medium_version=selector&campaign=TTT"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button-card"
              style={{
                background: 'linear-gradient(135deg, #fff 0%, #f0fff4 100%)',
                border: '1px solid #dcfce7',
                borderRadius: '12px',
                padding: '12px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>Viator</span>
              <ExternalLink className="h-4 w-4 text-green-500" />
            </a>

            {/* Klook */}
            <a
              href={process.env.REACT_APP_KLOOK_URL || "https://affiliate.klook.com/redirect?aid=98536&aff_adid=1123169&k_site=https%3A%2F%2Fwww.klook.com%2F"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button-card"
              style={{
                background: 'linear-gradient(135deg, #fff 0%, #fff7ed 100%)',
                border: '1px solid #ffedd5',
                borderRadius: '12px',
                padding: '12px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>Klook</span>
              <ExternalLink className="h-4 w-4 text-orange-500" />
            </a>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default ActivityCard;
