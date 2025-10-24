import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from "./card";
import { Badge } from "./badge";
import { Button } from "./button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./tabs";
import { 
  Crown, Sparkles, TreePine, Map, List, Filter, 
  Star, Users, Award, TrendingUp, MapPin
} from 'lucide-react';
import ActivityCard from './ActivityCard';
import AdSenseBlock from './AdSenseBlock';

const PremiumActivitiesDisplay = ({ 
  activities = [], 
  onAddToFavorites, 
  onRemoveFromFavorites, 
  onShare, 
  onRate,
  favorites = [],
  isPremium = false,
  onShowMap
}) => {
  const { t } = useTranslation();
  const [viewMode, setViewMode] = useState('list'); // Changé de 'sections' à 'list' pour afficher toutes les activités par défaut
  const [activeTab, setActiveTab] = useState('all'); // Changé de 'authentic' à 'all'

  // Separate activities by authenticity score
  const authenticActivities = activities.filter(activity => 
    activity.authenticity_score >= 60
  );
  
  const classicActivities = activities.filter(activity => 
    activity.authenticity_score < 60 && activity.authenticity_score > 0
  );
  
  const allOtherActivities = activities.filter(activity => 
    !activity.authenticity_score || activity.authenticity_score === 0
  );

  // Check if activity is favorite
  const isFavorite = (activity) => favorites.some(fav => fav.activity_id === activity.id);

  // Statistics for premium users
  const getStatistics = () => {
    if (!isPremium) return null;

    const totalActivities = activities.length;
    const authenticCount = authenticActivities.length;
    const classicCount = classicActivities.length;
    const averageScore = activities.reduce((sum, act) => sum + (act.authenticity_score || 0), 0) / totalActivities;

    return {
      total: totalActivities,
      authentic: authenticCount,
      classic: classicCount,
      averageScore: averageScore.toFixed(1),
      authenticPercentage: Math.round((authenticCount / totalActivities) * 100)
    };
  };

  const stats = getStatistics();

  // Helper function to insert AdSense blocks between activities
  const insertAdSenseInActivities = (activitiesList) => {
    const result = [];
    const AD_INTERVAL = 5; // Insert ad every 5 activities
    
    activitiesList.forEach((activity, index) => {
      result.push(
        <ActivityCard
          key={activity.id}
          activity={activity}
          onAddToFavorites={onAddToFavorites}
          onRemoveFromFavorites={onRemoveFromFavorites}
          onShare={onShare}
          onRate={onRate}
          isFavorite={isFavorite(activity)}
          showPremiumFeatures={isPremium}
        />
      );
      
      // Insert AdSense block after every 5 activities
      if ((index + 1) % AD_INTERVAL === 0 && index < activitiesList.length - 1) {
        result.push(
          <div key={`ad-${index}`} className="col-span-1 md:col-span-2 lg:col-span-3">
            <AdSenseBlock
              blockId="infeed_activity_list"
              blockName={`Activity Feed Ad ${Math.floor((index + 1) / AD_INTERVAL)}`}
              slot="1384356162"
              format="fluid"
              layoutKey="-6t+ed+2i-1n-4w"
              fullWidthResponsive={false}
              style={{ margin: '16px 0' }}
            />
          </div>
        );
      }
    });
    
    return result;
  };

  if (!activities || activities.length === 0) {
    return (
      <Card className="text-center p-8">
        <p className="text-gray-500">{t('no_activities_found')}</p>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Premium Statistics Header */}
      {isPremium && stats && (
        <Card className="border-2 border-purple-200 bg-gradient-to-r from-purple-50 to-blue-50">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2">
              <Crown className="h-5 w-5 text-purple-600" />
              {t('premium_activities_analysis')}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">{stats.total}</div>
                <div className="text-sm text-gray-600">{t('activities_found')}</div>
              </div>
              
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">{stats.authentic}</div>
                <div className="text-sm text-gray-600">{t('off_beaten_path')}</div>
              </div>
              
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">{stats.classic}</div>
                <div className="text-sm text-gray-600">{t('classic_activities')}</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* View Mode Selector - Amélioré pour mobile */}
      <div className="flex items-center justify-center mb-4">
        <div className="flex flex-wrap justify-center gap-2 max-w-full">
          <Button
            variant={viewMode === 'sections' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setViewMode('sections')}
          >
            <Filter className="h-4 w-4 mr-1" />
            {t('view_by_sections')}
          </Button>
          
          <Button
            variant={viewMode === 'list' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setViewMode('list')}
          >
            <List className="h-4 w-4 mr-1" />
            {t('complete_list')}
          </Button>
          
          <Button
            variant={viewMode === 'map' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setViewMode('map')}
            disabled={true}
          >
            <Map className="h-4 w-4 mr-1" />
            {t('interactive_map_soon')}
          </Button>
        </div>

        {isPremium && (
          <Badge className="bg-purple-100 text-purple-800 border-purple-200">
            <Crown className="h-3 w-3 mr-1" />
            {t('premium_view_enabled')}
          </Badge>
        )}
      </div>

      {/* Map View */}
      {viewMode === 'map' && (
        <Card>
          <CardContent className="p-4">
            <div className="text-center py-8">
              <MapPin className="h-12 w-12 mx-auto text-gray-400 mb-4" />
              <h3 className="text-lg font-medium text-gray-700 mb-2">Carte Interactive</h3>
              <p className="text-gray-500 mb-4">
                Fonctionnalité en cours de développement
              </p>
              <Button 
                variant="outline"
                onClick={() => setViewMode('list')}
              >
                Retour à la liste
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* List View - All activities together (Default) */}
      {(viewMode === 'list' || !viewMode) && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {activities.map((activity) => (
            <ActivityCard
              key={activity.id}
              activity={activity}
              onAddToFavorites={onAddToFavorites}
              onRemoveFromFavorites={onRemoveFromFavorites}
              onShare={onShare}
              onRate={onRate}
              isFavorite={isFavorite(activity)}
              showPremiumFeatures={isPremium}
            />
          ))}
        </div>
      )}

      {/* Sections View - Premium categorized display */}
      {viewMode === 'sections' && isPremium && (
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="all" className="flex items-center gap-2">
              <List className="h-4 w-4" />
              Toutes ({activities.length})
            </TabsTrigger>
            <TabsTrigger value="authentic" className="flex items-center gap-2">
              <Sparkles className="h-4 w-4" />
              ✨ Hors sentiers battus ({authenticActivities.length})
            </TabsTrigger>
            <TabsTrigger value="classic" className="flex items-center gap-2">
              <Star className="h-4 w-4" />
              Classiques ({classicActivities.length})
            </TabsTrigger>
          </TabsList>

          {/* All Activities (Default tab) */}
          <TabsContent value="all">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {activities.map((activity) => (
                <ActivityCard
                  key={activity.id}
                  activity={activity}
                  onAddToFavorites={onAddToFavorites}
                  onRemoveFromFavorites={onRemoveFromFavorites}
                  onShare={onShare}
                  onRate={onRate}
                  isFavorite={isFavorite(activity)}
                  showPremiumFeatures={true}
                />
              ))}
            </div>
          </TabsContent>

          {/* Authentic Activities */}
          <TabsContent value="authentic">
            <Card className="border-green-200 bg-green-50">
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-green-800">
                  <TreePine className="h-5 w-5" />
                  Expériences authentiques et locales
                </CardTitle>
                <p className="text-sm text-green-700">
                  Ces activités ont obtenu un score d'authenticité de 60/100 ou plus. 
                  Elles vous offrent une expérience plus locale et moins touristique.
                </p>
              </CardHeader>
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-4">
              {authenticActivities.length > 0 ? (
                authenticActivities.map((activity) => (
                  <ActivityCard
                    key={activity.id}
                    activity={activity}
                    onAddToFavorites={onAddToFavorites}
                    onRemoveFromFavorites={onRemoveFromFavorites}
                    onShare={onShare}
                    onRate={onRate}
                    isFavorite={isFavorite(activity)}
                    showPremiumFeatures={true}
                  />
                ))
              ) : (
                <div className="col-span-full text-center p-8">
                  <TreePine className="h-12 w-12 mx-auto text-gray-400 mb-4" />
                  <p className="text-gray-500">
                    Aucune expérience hors des sentiers battus trouvée pour cette recherche.
                  </p>
                  <p className="text-sm text-gray-400 mt-2">
                    Essayez d'ajuster vos filtres ou explorez une destination différente.
                  </p>
                </div>
              )}
            </div>
          </TabsContent>

          {/* Classic Activities */}
          <TabsContent value="classic">
            <Card className="border-blue-200 bg-blue-50">
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-blue-800">
                  <Star className="h-5 w-5" />
                  Activités classiques
                </CardTitle>
                <p className="text-sm text-blue-700">
                  Les incontournables et attractions populaires de votre destination.
                </p>
              </CardHeader>
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-4">
              {[...classicActivities, ...allOtherActivities].length > 0 ? (
                [...classicActivities, ...allOtherActivities].map((activity) => (
                  <ActivityCard
                    key={activity.id}
                    activity={activity}
                    onAddToFavorites={onAddToFavorites}
                    onRemoveFromFavorites={onRemoveFromFavorites}
                    onShare={onShare}
                    onRate={onRate}
                    isFavorite={isFavorite(activity)}
                    showPremiumFeatures={true}
                  />
                ))
              ) : (
                <div className="col-span-full text-center p-8">
                  <Star className="h-12 w-12 mx-auto text-gray-400 mb-4" />
                  <p className="text-gray-500">Aucune activité classique trouvée.</p>
                </div>
              )}
            </div>
          </TabsContent>

          {/* All Activities */}
          <TabsContent value="all">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {activities.map((activity) => (
                <ActivityCard
                  key={activity.id}
                  activity={activity}
                  onAddToFavorites={onAddToFavorites}
                  onRemoveFromFavorites={onRemoveFromFavorites}
                  onShare={onShare}
                  onRate={onRate}
                  isFavorite={isFavorite(activity)}
                  showPremiumFeatures={true}
                />
              ))}
            </div>
          </TabsContent>
        </Tabs>
      )}

      {/* Non-Premium Sections View */}
      {viewMode === 'sections' && !isPremium && (
        <div className="space-y-6">
          <Card className="border-yellow-200 bg-yellow-50">
            <CardContent className="flex items-center justify-between p-4">
              <div className="flex items-center gap-3">
                <Crown className="h-8 w-8 text-yellow-600" />
                <div>
                  <h3 className="font-medium text-yellow-800">
                    {t('unlock_premium_view')}
                  </h3>
                  <p className="text-sm text-yellow-700">
                    {t('discover_off_beaten_path_activities')}
                  </p>
                </div>
              </div>
              <Button className="bg-yellow-600 hover:bg-yellow-700">
                {t('upgrade_to_premium')}
              </Button>
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {activities.map((activity) => (
              <ActivityCard
                key={activity.id}
                activity={activity}
                onAddToFavorites={onAddToFavorites}
                onRemoveFromFavorites={onRemoveFromFavorites}
                onShare={onShare}
                onRate={onRate}
                isFavorite={isFavorite(activity)}
                showPremiumFeatures={false}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default PremiumActivitiesDisplay;