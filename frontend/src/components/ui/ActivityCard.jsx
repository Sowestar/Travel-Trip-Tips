import React from 'react';
import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from "./card";
import { Badge } from "./badge";
import { Button } from "./button";
import { 
  Heart, Star, MapPin, Clock, ExternalLink, Share2, 
  Crown, Sparkles, TreePine, Users, Award, Camera
} from 'lucide-react';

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

  return (
    <Card className="overflow-hidden hover:shadow-lg transition-shadow">
      {/* Image with overlay badges */}
      <div className="relative">
        <a href={`/activity/${activity.id}`}>
          <img
            src={activity.image_url}
            alt={activity.title}
            className="w-full h-48 object-cover"
            onError={(e) => {
              e.target.src = `https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=400&h=300&fit=crop`;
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
          {activity.title}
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
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px 16px',
                background: 'rgba(255, 255, 255, 0.95)',
                border: '1px solid #e5e7eb',
                borderRadius: '10px',
                boxShadow: '0 2px 6px rgba(0, 0, 0, 0.08)',
                transition: 'all 0.3s ease',
                textDecoration: 'none',
                cursor: 'pointer'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
                e.currentTarget.style.borderColor = '#ff6f61';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 2px 6px rgba(0, 0, 0, 0.08)';
                e.currentTarget.style.borderColor = '#e5e7eb';
              }}
            >
              <img 
                src="https://upload.wikimedia.org/wikipedia/commons/9/9e/GetYourGuide_logo.svg" 
                alt="GetYourGuide"
                style={{ height: '20px', maxWidth: '90px', objectFit: 'contain' }}
                onError={(e) => e.target.style.display = 'none'}
              />
              <span style={{ flex: 1, fontSize: '13px', fontWeight: '500', color: '#111827' }}>
                GetYourGuide
              </span>
              <ExternalLink style={{ width: '14px', height: '14px', color: '#6b7280', flexShrink: 0 }} />
            </a>

            {/* Viator */}
            <a
              href={process.env.REACT_APP_VIATOR_URL || "https://www.viator.com/?pid=P00268279&mcid=42383&medium=link&medium_version=selector&campaign=TTT"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button-card"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px 16px',
                background: 'rgba(255, 255, 255, 0.95)',
                border: '1px solid #e5e7eb',
                borderRadius: '10px',
                boxShadow: '0 2px 6px rgba(0, 0, 0, 0.08)',
                transition: 'all 0.3s ease',
                textDecoration: 'none',
                cursor: 'pointer'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
                e.currentTarget.style.borderColor = '#00a8e1';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 2px 6px rgba(0, 0, 0, 0.08)';
                e.currentTarget.style.borderColor = '#e5e7eb';
              }}
            >
              <img 
                src="https://upload.wikimedia.org/wikipedia/commons/2/26/Viator_Logo.svg" 
                alt="Viator"
                style={{ height: '20px', maxWidth: '90px', objectFit: 'contain' }}
                onError={(e) => e.target.style.display = 'none'}
              />
              <span style={{ flex: 1, fontSize: '13px', fontWeight: '500', color: '#111827' }}>
                Viator
              </span>
              <ExternalLink style={{ width: '14px', height: '14px', color: '#6b7280', flexShrink: 0 }} />
            </a>

            {/* Klook */}
            <a
              href={process.env.REACT_APP_KLOOK_URL || "https://affiliate.klook.com/redirect?aid=98536&aff_adid=1123169&k_site=https%3A%2F%2Fwww.klook.com%2F"}
              target="_blank"
              rel="noopener noreferrer"
              className="affiliate-button-card"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px 16px',
                background: 'rgba(255, 255, 255, 0.95)',
                border: '1px solid #e5e7eb',
                borderRadius: '10px',
                boxShadow: '0 2px 6px rgba(0, 0, 0, 0.08)',
                transition: 'all 0.3s ease',
                textDecoration: 'none',
                cursor: 'pointer'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
                e.currentTarget.style.borderColor = '#ff6a00';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 2px 6px rgba(0, 0, 0, 0.08)';
                e.currentTarget.style.borderColor = '#e5e7eb';
              }}
            >
              <img 
                src="https://upload.wikimedia.org/wikipedia/commons/f/f4/Klook_logo.svg" 
                alt="Klook"
                style={{ height: '20px', maxWidth: '90px', objectFit: 'contain' }}
                onError={(e) => e.target.style.display = 'none'}
              />
              <span style={{ flex: 1, fontSize: '13px', fontWeight: '500', color: '#111827' }}>
                Klook
              </span>
              <ExternalLink style={{ width: '14px', height: '14px', color: '#6b7280', flexShrink: 0 }} />
            </a>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default ActivityCard;