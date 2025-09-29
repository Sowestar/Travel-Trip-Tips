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
        <img
          src={activity.image_url}
          alt={activity.title}
          className="w-full h-48 object-cover"
          onError={(e) => {
            e.target.src = `https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=400&h=300&fit=crop`;
          }}
        />
        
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

        {/* Booking links */}
        {activity.affiliate_links && Object.keys(activity.affiliate_links).length > 0 && (
          <div className="mt-3 pt-3 border-t">
            <p className="text-xs text-gray-500 mb-2">{t('book_now')}:</p>
            <div className="flex gap-2 flex-wrap">
              {Object.entries(activity.affiliate_links).map(([platform, link]) => (
                <Button
                  key={platform}
                  variant="outline"
                  size="sm"
                  className="text-xs"
                  onClick={() => window.open(link, '_blank')}
                >
                  <ExternalLink className="h-3 w-3 mr-1" />
                  {platform}
                </Button>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default ActivityCard;