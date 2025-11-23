import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from "./card";
import { Button } from "./button";
import { Badge } from "./badge";
import { Checkbox } from "./checkbox";
import { Switch } from "./switch";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "./dialog";
import { Crown, Star, MapPin, Filter, X, CheckCircle, Sparkles } from 'lucide-react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PremiumAdvancedSearch = ({ 
  isVisible, 
  onClose, 
  onFiltersChange,
  userProfile,
  isAuthenticated 
}) => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [categories, setCategories] = useState({});
  const [selectedCategories, setSelectedCategories] = useState([]);
  const [selectedSubcategories, setSelectedSubcategories] = useState([]);
  const [showOnlyOffBeatenPath, setShowOnlyOffBeatenPath] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [algorithmInfo, setAlgorithmInfo] = useState(null);

  // Fonction pour traduire les catégories Premium dynamiquement
  const translatePremiumCategory = (categoryKey) => {
    const translationKey = `premium.${categoryKey}`;
    const translated = t(translationKey);
    console.log(`🔄 Translating category: ${categoryKey} → ${translationKey} → ${translated}`);
    // Si pas de traduction trouvée, retourner la clé formatée
    return translated !== translationKey ? translated : categoryKey.replace(/_/g, ' & ').replace(/\b\w/g, l => l.toUpperCase());
  };
  
  // Fonction pour traduire les sous-catégories Premium dynamiquement  
  const translatePremiumSubcategory = (subcategoryKey) => {
    const translationKey = `premium.${subcategoryKey}`;
    const translated = t(translationKey);
    console.log(`🔄 Translating subcategory: ${subcategoryKey} → ${translationKey} → ${translated}`);
    // Si pas de traduction trouvée, retourner la clé formatée
    return translated !== translationKey ? translated : subcategoryKey.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };
  
  // Load premium categories on component mount
  useEffect(() => {
    const loadPremiumCategories = async () => {
      try {
        const response = await axios.get(`${API}/premium/categories`);
        setCategories(response.data.categories || {});
      } catch (error) {
        console.error('Error loading premium categories:', error);
      }
    };

    const loadAlgorithmInfo = async () => {
      try {
        const response = await axios.get(`${API}/premium/off-beaten-path-info`);
        setAlgorithmInfo(response.data.algorithm_info || {});
      } catch (error) {
        console.error('Error loading algorithm info:', error);
      }
    };

    if (isVisible) {
      loadPremiumCategories();
      loadAlgorithmInfo();
    }
  }, [isVisible]);

  // Handle category selection
  const handleCategoryToggle = (categoryKey) => {
    const newCategories = selectedCategories.includes(categoryKey)
      ? selectedCategories.filter(cat => cat !== categoryKey)
      : [...selectedCategories, categoryKey];
    
    setSelectedCategories(newCategories);
    
    // Clear subcategories if category is deselected
    if (!newCategories.includes(categoryKey)) {
      const categorySubcategories = Object.keys(categories[categoryKey]?.subcategories || {});
      const newSubcategories = selectedSubcategories.filter(
        sub => !categorySubcategories.includes(sub)
      );
      setSelectedSubcategories(newSubcategories);
    }
  };

  // Handle subcategory selection
  const handleSubcategoryToggle = (subcategoryKey) => {
    const newSubcategories = selectedSubcategories.includes(subcategoryKey)
      ? selectedSubcategories.filter(sub => sub !== subcategoryKey)
      : [...selectedSubcategories, subcategoryKey];
    
    setSelectedSubcategories(newSubcategories);
  };

  // Apply filters
  const handleApplyFilters = async () => {
    const filters = {
      premium_categories: selectedCategories,
      premium_subcategories: selectedSubcategories,
      show_only_off_beaten_path: showOnlyOffBeatenPath
    };

    console.log('🎯 Applying Premium filters:', filters);
    
    // Mark this as a PREMIUM search (will consume 1 TTT if not Premium user)
    localStorage.setItem('search_type', 'premium');
    
    // Apply filters to profile (this will save to localStorage via handlePremiumFiltersChange)
    onFiltersChange(filters);
    
    // Close the modal
    onClose();
    
    // Wait for state updates to complete before navigating
    // Use a longer timeout to ensure localStorage is updated
    await new Promise(resolve => setTimeout(resolve, 100));
    
    // Navigate to results page with the filters applied
    navigate('/results', { 
      state: { forceRefresh: true }, // Force refresh to use new filters
      replace: false 
    });
  };

  // Clear all filters
  const handleClearFilters = () => {
    setSelectedCategories([]);
    setSelectedSubcategories([]);
    setShowOnlyOffBeatenPath(false);
  };

  if (!isVisible) return null;

  return (
    <Dialog open={isVisible} onOpenChange={onClose}>
      <DialogContent className="premium-advanced-search-modal premium-advanced-search-container max-w-4xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Crown className="h-5 w-5 text-yellow-500" />
            <span>{t('premium_advanced_search')}</span>
            <Badge variant="outline" className="bg-yellow-50 text-yellow-700 border-yellow-200">
              <Sparkles className="h-3 w-3 mr-1" />
              {t('exclusive_premium')}
            </Badge>
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-6">
          {/* Off the beaten path toggle */}
          <Card className="border-2 border-dashed border-blue-200 bg-blue-50">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-lg">
                <Star className="h-5 w-5 text-orange-500" />
                ✨ {t('off_beaten_path_title')}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <p className="text-sm text-gray-600 mb-2">
                    {t('show_only_authentic_local_experiences')}
                  </p>
                  <p className="text-xs text-gray-500">
                    {t('algorithm_identifies_unique_activities')}
                  </p>
                </div>
                <Switch
                  checked={showOnlyOffBeatenPath}
                  onCheckedChange={setShowOnlyOffBeatenPath}
                  className="ml-4"
                />
              </div>
            </CardContent>
          </Card>

          {/* Categories selection */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Filter className="h-5 w-5" />
                {t('premium_categories_selected', { count: selectedCategories.length })}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Object.entries(categories).map(([categoryKey, category]) => {
                  const isSelected = selectedCategories.includes(categoryKey);
                  return (
                    <div key={categoryKey} className="space-y-2">
                      <div
                        className={`p-3 rounded-lg border-2 cursor-pointer transition-all ${
                          isSelected 
                            ? 'border-blue-500 bg-blue-50' 
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                        onClick={() => handleCategoryToggle(categoryKey)}
                      >
                        <div className="flex items-center gap-2">
                          <Checkbox checked={isSelected} readOnly />
                          <span className="text-2xl">{category.icon}</span>
                          <div className="flex-1">
                            <h3 className="font-medium text-sm">{translatePremiumCategory(categoryKey)}</h3>
                            <p className="text-xs text-gray-500">
                              {Object.keys(category.subcategories || {}).length} {t('subcategories')}
                            </p>
                          </div>
                        </div>
                      </div>

                      {/* Subcategories */}
                      {isSelected && category.subcategories && (
                        <div className="ml-4 space-y-1">
                          {Object.entries(category.subcategories).map(([subKey, subName]) => {
                            const isSubSelected = selectedSubcategories.includes(subKey);
                            return (
                              <div
                                key={subKey}
                                className={`p-2 rounded cursor-pointer text-sm transition-all ${
                                  isSubSelected 
                                    ? 'bg-green-50 border border-green-200' 
                                    : 'hover:bg-gray-50'
                                }`}
                                onClick={() => handleSubcategoryToggle(subKey)}
                              >
                                <div className="flex items-center gap-2">
                                  <Checkbox 
                                    checked={isSubSelected} 
                                    size="sm" 
                                    readOnly 
                                  />
                                  <span className="text-xs">{translatePremiumSubcategory(subKey)}</span>
                                  {isSubSelected && (
                                    <CheckCircle className="h-3 w-3 text-green-500 ml-auto" />
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          {/* Selected filters summary */}
          {(selectedCategories.length > 0 || selectedSubcategories.length > 0 || showOnlyOffBeatenPath) && (
            <Card className="bg-green-50 border-green-200">
              <CardContent className="pt-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-medium text-green-800">{t('active_filters')}:</h3>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={handleClearFilters}
                    className="text-red-600 hover:text-red-700"
                  >
                    <X className="h-4 w-4 mr-1" />
                    {t('clear_all')}
                  </Button>
                </div>
                
                <div className="flex flex-wrap gap-2">
                  {showOnlyOffBeatenPath && (
                    <Badge variant="secondary" className="bg-orange-100 text-orange-800">
                      <Star className="h-3 w-3 mr-1" />
                      {t('off_beaten_path_only')}
                    </Badge>
                  )}
                  
                  {selectedCategories.map(catKey => (
                    <Badge key={catKey} variant="secondary" className="bg-blue-100 text-blue-800">
                      {categories[catKey]?.icon} {categories[catKey]?.name}
                    </Badge>
                  ))}
                  
                  {selectedSubcategories.map(subKey => {
                    // Find the subcategory name
                    let subName = subKey;
                    Object.values(categories).forEach(cat => {
                      if (cat.subcategories && cat.subcategories[subKey]) {
                        subName = cat.subcategories[subKey];
                      }
                    });
                    
                    return (
                      <Badge key={subKey} variant="outline" className="text-xs">
                        {subName}
                      </Badge>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Action buttons */}
          <div className="flex gap-3">
            <Button 
              onClick={handleApplyFilters}
              className="flex-1 bg-blue-600 hover:bg-blue-700"
              disabled={isLoading}
            >
              <Filter className="h-4 w-4 mr-2" />
              {t('apply_filters')}
            </Button>
            <Button 
              variant="outline" 
              onClick={onClose}
              disabled={isLoading}
            >
              {t('cancel')}
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default PremiumAdvancedSearch;