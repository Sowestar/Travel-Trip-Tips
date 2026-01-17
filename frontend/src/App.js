import React, { useState, useEffect, useCallback, useRef } from "react";
import "./App.css";
import "./styles/theme.css";
import { BrowserRouter, Routes, Route, useNavigate, useLocation } from "react-router-dom";
import { useTranslation } from 'react-i18next';
import axios from "axios";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "./components/ui/dialog";
import { Textarea } from "./components/ui/textarea";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import { 
  MapPin, Heart, Users, Baby, Compass, Star, Share2, ExternalLink, 
  Globe, MessageCircle, ArrowLeft, Car, Bike, FootSteps, Train,
  Crown, Clock, Calendar, TrendingUp, History, Award, CheckCircle, Plane, Filter, Sparkles
} from "lucide-react";
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line, Area, AreaChart, ComposedChart
} from 'recharts';
import { toast } from "sonner";
import { 
  FacebookShareButton, 
  TwitterShareButton, 
  WhatsappShareButton, 
  EmailShareButton,
  FacebookIcon,
  TwitterIcon,
  WhatsappIcon,
  EmailIcon
} from 'react-share';
import { loadStripe } from '@stripe/stripe-js';
import PremiumAdvancedSearch from './components/ui/PremiumAdvancedSearch';
import PremiumActivitiesDisplay from './components/ui/PremiumActivitiesDisplay';
import FeedbackModal from './components/ui/FeedbackModal';
import SettingsModal from './components/SettingsModal';
import EnhancedPremiumFilter from './components/ui/EnhancedPremiumFilter';
import FilterSelectionComponent from './components/ui/FilterSelectionComponent';
import ActivityDetailPage from './pages/ActivityDetailPage';
import ActivityDetailPagePremium from './pages/ActivityDetailPagePremium';

import SimpleFilterModal from './components/ui/SimpleFilterModal';
import OptimizedPremiumModal from './components/ui/OptimizedPremiumModal';
import OptimizedTTTShopModal from './components/ui/OptimizedTTTShopModal';
import ConsentBanner from './components/ui/ConsentBanner';
import AdSenseScript from './components/ui/AdSenseScript';
import AdSenseRouteHandler from './components/ui/AdSenseRouteHandler';
import LoadingScreen from './components/ui/LoadingScreen';
import CountryCarousel from './components/CountryCarousel';
import AdSenseBlock from './components/ui/AdSenseBlock';
import NavigationBar from './components/NavigationBar';
import TTTLogo from './components/TTTLogo';
import EditorialSection from './components/EditorialSection';
import GlobalFooter from './components/GlobalFooter';
import CommunityBlock from './components/CommunityBlock';
import PhotoCarousel from './components/PhotoCarousel';
import PWAInstallButton from './components/PWAInstallButton';
import PWAInstructionsModal from './components/PWAInstructionsModal';
import LegalNoticePage from './pages/LegalNoticePage';
import TermsOfUsePage from './pages/TermsOfUsePage';
import PrivacyPolicyPage from './pages/PrivacyPolicyPage';
import ShareExperiencePage from './pages/ShareExperiencePage';
// Blog pages removed - now redirects to external blog subdomain
import { BlogListRedirect, BlogArticleRedirect } from './components/BlogRedirect';
import AboutPage from './pages/AboutPage';
import ContactPage from './pages/ContactPage';
import EditorialHomeBlock from './components/EditorialHomeBlock';
import SEOHead from './components/SEOHead';
import { ThemeProvider } from './contexts/ThemeContext';
import { FeedbackProvider } from './contexts/FeedbackContext';
import useTheme from './hooks/useTheme';
import PowerButton from './components/PowerButton';
import './i18n.js';
import './pages/ExclusiveTipsPage.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Initialize Stripe
const stripePromise = loadStripe(process.env.REACT_APP_STRIPE_PUBLIC_KEY);

// Stripe Payment Service
const StripeService = {
  async createCheckoutSession(packageType, userSession) {
    try {
      const response = await axios.post(`${API}/stripe/checkout`, {
        user_session: userSession,
        package_type: packageType,
        origin_url: window.location.origin
      });
      
      return response.data;
    } catch (error) {
      console.error('Error creating checkout session:', error);
      throw error;
    }
  },

  async checkPaymentStatus(sessionId) {
    try {
      const response = await axios.get(`${API}/stripe/status/${sessionId}`);
      return response.data;
    } catch (error) {
      console.error('Error checking payment status:', error);
      throw error;
    }
  },

  async redirectToCheckout(checkoutUrl) {
    window.location.href = checkoutUrl;
  }
};

// Composant d'autocomplétion Google Places
const PlacesAutocomplete = ({ value, onChange, onSelect, placeholder, className }) => {
  const { t, i18n } = useTranslation();
  const [suggestions, setSuggestions] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);

  const debouncedSearch = useCallback(
    debounce(async (query) => {
      if (query.length < 2) {
        setSuggestions([]);
        return;
      }
      
      setIsLoading(true);
      try {
        const response = await axios.get(`${API}/places/autocomplete`, {
          params: { 
            query, 
            types: 'cities',
            language: i18n.language // Ajouter la langue de l'utilisateur
          }
        });
        setSuggestions(response.data.predictions || []);
      } catch (error) {
        console.error('Places autocomplete error:', error);
        setSuggestions([]);
      } finally {
        setIsLoading(false);
      }
    }, 300), 
    [i18n.language] // Ajouter la langue dans les dépendances
  );

  useEffect(() => {
    if (value) {
      debouncedSearch(value);
    } else {
      setSuggestions([]);
    }
  }, [value, debouncedSearch]);

  const handleInputChange = (e) => {
    const newValue = e.target.value;
    onChange(newValue);
    setShowSuggestions(true);
  };

  const handleSuggestionClick = (suggestion) => {
    onChange(suggestion.description);
    onSelect(suggestion);
    setShowSuggestions(false);
    setSuggestions([]);
  };

  const handleInputBlur = () => {
    // Delay hiding suggestions to allow clicks
    setTimeout(() => setShowSuggestions(false), 200);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      // Allow user to press Enter to accept their typed destination
      setShowSuggestions(false);
      setSuggestions([]);
      onSelect({ description: value });
    }
  };

  return (
    <div className="relative">
      <Input
        value={value}
        onChange={handleInputChange}
        onKeyDown={handleKeyDown}
        onFocus={() => setShowSuggestions(true)}
        onBlur={handleInputBlur}
        placeholder={placeholder}
        className={className}
      />
      
      {showSuggestions && (suggestions.length > 0 || isLoading) && (
        <div className="absolute z-50 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-60 overflow-y-auto">
          {isLoading && (
            <div className="p-3 text-center text-gray-500">
              {t('search.searching')}
            </div>
          )}
          
          {suggestions.map((suggestion) => (
            <div
              key={suggestion.place_id}
              className="p-3 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-b-0"
              onClick={() => handleSuggestionClick(suggestion)}
            >
              <div className="flex items-center gap-2">
                <MapPin className="h-4 w-4 text-gray-400" />
                <div>
                  <div className="font-medium text-gray-900">
                    {suggestion.structured_formatting?.main_text || suggestion.description}
                  </div>
                  {suggestion.structured_formatting?.secondary_text && (
                    <div className="text-sm text-gray-500">
                      {suggestion.structured_formatting.secondary_text}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
          
          {!isLoading && suggestions.length === 0 && value && (
            <div className="p-3 text-center text-gray-500">
              <div className="text-sm">{t('search.no_results')}</div>
              <div className="text-xs mt-1">{t('search.no_results')}</div>
            </div>
          )}
          
          {suggestions.length > 0 && (
            <div className="p-2 border-t border-gray-100 bg-gray-50">
              <div className="text-xs text-gray-500 text-center">
                {t('world_atlas')}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

// Fonction debounce
function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

// Helper functions
const getUserSession = () => {
  let session = localStorage.getItem('user_session');
  if (!session) {
    session = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('user_session', session);
  }
  return session;
};

const clearUserData = () => {
  localStorage.removeItem('user_session');
  localStorage.removeItem('triptease_destination');
  localStorage.removeItem('user_profile');
  localStorage.removeItem('premium_status');
  localStorage.removeItem('user_credits');
  // Force page reload to reset everything
  window.location.reload();
};


// Google AdSense Banner Component (Real Implementation)

// TTT Credits and Premium Status Component
const CreditsStatusBanner = ({ userSession }) => {
  const { t } = useTranslation();
  const [creditsInfo, setCreditsInfo] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (userSession) {
      loadCreditsInfo();
    }
  }, [userSession]);

  const loadCreditsInfo = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setCreditsInfo(response.data);
    } catch (error) {
      console.error('Error loading TTT info:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePurchaseTTT = async (amount) => {
    try {
      await axios.post(`${API}/credits/purchase`, {
        user_session: userSession,
        ttt_amount: amount,
        payment_method: "stripe"
      });
      toast.success(t('ttt_recharged'));
      loadCreditsInfo(); // Refresh TTT info
    } catch (error) {
      toast.error(t('subscription_error'));
    }
  };

  const handleUpgradeToPremium = async (type) => {
    try {
      // Determine package type based on subscription type
      let packageType;
      if (type === 'monthly') {
        packageType = 'premium_monthly';
      } else if (type === 'yearly') {
        packageType = 'premium_yearly';
      }
      
      // Create Stripe checkout session
      const checkoutResponse = await axios.post(`${API}/stripe/checkout`, {
        user_session: userSession,
        package_type: packageType,
        origin_url: window.location.origin
      });
      
      // Redirect to Stripe checkout
      window.location.href = checkoutResponse.data.checkout_url;
      
    } catch (error) {
      console.error('Error creating checkout session:', error);
      toast.error(t('subscription_error'));
    }
  };

  if (loading || !creditsInfo) {
    return null;
  }

  const { is_premium, ttt_balance, can_search, days_until_reset } = creditsInfo;

  return (
    <div className={`credits-banner p-3 rounded-lg border ${
      is_premium ? 'bg-gradient-to-r from-yellow-50 to-orange-50 border-yellow-200' : 
      can_search ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
    }`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          {is_premium ? (
            <div className="flex items-center gap-2">
              <Crown className="h-5 w-5 text-yellow-600" />
              <span className="font-semibold text-yellow-800">{t('premium_user')}</span>
              <Badge className="bg-yellow-100 text-yellow-800">{t('premium_unlimited')}</Badge>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <div className="text-sm">
                <span className="font-medium">{t('ttt_remaining_this_month', { count: ttt_balance })}</span>
                <div className="text-xs text-gray-600 mt-1">
                  {t('search_costs_one_ttt')} • {t('days_until_reset', { count: days_until_reset })}
                </div>
                {!can_search && (
                  <span className="text-red-600 ml-2">{t('insufficient_ttt')}</span>
                )}
              </div>
            </div>
          )}
        </div>

        <div className="flex items-center gap-2">
          {!is_premium && (
            <>
              <Button 
                size="sm" 
                variant="outline" 
                onClick={() => handlePurchaseTTT(20)}
                className="text-xs"
              >
                {t('pack_20_ttt')}
              </Button>
              <Button 
                size="sm" 
                onClick={() => handleUpgradeToPremium('monthly')}
                className="bg-gradient-to-r from-yellow-500 to-orange-500 text-white text-xs"
              >
                <Crown className="h-3 w-3 mr-1" />
                {t('upgrade_to_premium')}
              </Button>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

// Optimized Premium Modal Component
const PremiumPricingModal = ({ isOpen, onClose, onUpgrade, userSession }) => {
  const { t } = useTranslation();

  const handlePurchaseTTT = async (amount) => {
    try {
      const packageTypeMap = {
        10: 'ttt_10',
        25: 'ttt_25', 
        50: 'ttt_50'
      };
      
      const packageType = packageTypeMap[amount];
      if (!packageType) {
        throw new Error('Invalid TTT amount');
      }
      
      // Create Stripe checkout session
      const checkoutData = await StripeService.createCheckoutSession(packageType, userSession);
      
      // Redirect to Stripe Checkout
      StripeService.redirectToCheckout(checkoutData.checkout_url);
      
      onClose();
    } catch (error) {
      console.error('Error purchasing TTT:', error);
      toast.error('Erreur lors de l\'achat des TTT');
    }
  };

  const plans = [
    {
      name: t('free_plan'),
      price: '0€',
      period: '',
      features: [
        '10 ' + t('ttt') + ' ' + t('monthly_ttt_allowance'),
        t('search_costs_one_ttt'),
        t('monthly_reset'),
        t('basic_features')
      ],
      buttonText: t('current_plan'),
      buttonDisabled: true,
      current: true
    },
    {
      name: t('premium_plan') + ' ' + t('monthly_savings'),
      price: '2,99€',
      period: t('monthly_savings'),
      features: [
        t('unlimited_access_all_features'),
        t('ad_removal'),
        t('advanced_premium_filters'),
        t('daily_itineraries_offline')
      ],
      buttonText: t('choose_plan'),
      buttonDisabled: false,
      type: 'monthly',
      popular: true,
      cta: t('upgrade_premium_monthly')
    },
    {
      name: t('premium_plan') + ' ' + t('yearly_savings'),
      price: '24,99€',
      period: t('yearly_savings'),
      features: [
        t('unlimited_access_all_features'),
        t('ad_removal'),
        t('advanced_premium_filters'),
        t('daily_itineraries_offline'),
        '🎉 ' + t('savings') + ' (-30%)'
      ],
      buttonText: t('choose_plan'),
      buttonDisabled: false,
      type: 'yearly',
      cta: "Premium annuel – 24,99€/an (-30%)"
    }
  ];

  const tttPacks = [
    { amount: 5, price: '1.99€', popular: false },
    { amount: 20, price: '6.99€', popular: true },
    { amount: 50, price: '14.99€', popular: false }
  ];

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="w-[95vw] max-w-5xl max-h-[90vh] overflow-y-auto mx-auto">
        <DialogHeader>
          <DialogTitle className="text-xl md:text-2xl text-center">{t('pricing')}</DialogTitle>
        </DialogHeader>
        
        {/* Premium Plans - Responsive Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6 mt-4 md:mt-6">
          {plans.map((plan, index) => (
            <div key={index} className={`relative p-4 md:p-6 rounded-lg border-2 ${
              plan.popular ? 'border-yellow-400 bg-gradient-to-b from-yellow-50 to-orange-50' : 
              plan.current ? 'border-gray-200 bg-gray-50' : 'border-gray-200'
            }`}>
              {plan.popular && (
                <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                  <Badge className="bg-yellow-400 text-yellow-900 text-xs px-2 py-1">{t('common.popular')}</Badge>
                </div>
              )}
              
              <div className="text-center mb-3 md:mb-4">
                <h3 className="text-base md:text-lg font-semibold">{plan.name}</h3>
                <div className="text-2xl md:text-3xl font-bold text-gray-900 mt-2">
                  {plan.price}
                  <span className="text-xs md:text-sm text-gray-600 font-normal">{plan.period}</span>
                </div>
              </div>
              
              <ul className="space-y-2 md:space-y-3 mb-4 md:mb-6">
                {plan.features.map((feature, idx) => (
                  <li key={idx} className="flex items-start text-xs md:text-sm">
                    <CheckCircle className="h-3 w-3 md:h-4 md:w-4 text-green-500 mr-2 flex-shrink-0 mt-0.5" />
                    <span className="leading-tight">{feature}</span>
                  </li>
                ))}
              </ul>
              
              <Button 
                className={`w-full ${
                  plan.popular ? 'bg-gradient-to-r from-yellow-500 to-orange-500 text-white' :
                  plan.current ? 'bg-gray-300 text-gray-600' : 'bg-blue-600 text-white'
                }`}
                disabled={plan.buttonDisabled}
                onClick={plan.type ? async () => {
                  try {
                    const packageType = plan.type === 'monthly' ? 'premium_monthly' : 'premium_yearly';
                    const checkoutData = await StripeService.createCheckoutSession(packageType, userSession);
                    StripeService.redirectToCheckout(checkoutData.checkout_url);
                  } catch (error) {
                    console.error('Error subscribing to premium:', error);
                    toast.error('Erreur lors de l\'abonnement Premium');
                  }
                } : undefined}
              >
                {plan.cta || plan.buttonText}
              </Button>
            </div>
          ))}
        </div>
        
        {/* TTT Packs Section */}
        <div className="mt-8 border-t pt-6">
          <h3 className="text-xl font-semibold text-center mb-4">
            {t('ttt_packs')}
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {tttPacks.map((pack, index) => (
              <div key={index} className={`relative p-4 rounded-lg border-2 ${
                pack.popular ? 'border-blue-400 bg-gradient-to-b from-blue-50 to-indigo-50' : 'border-gray-200'
              }`}>
                {pack.popular && (
                  <div className="absolute -top-2 left-1/2 transform -translate-x-1/2">
                    <Badge className="bg-blue-400 text-blue-900 text-xs">{t('common.recommended')}</Badge>
                  </div>
                )}
                
                <div className="text-center mb-3">
                  <h4 className="text-lg font-semibold">{pack.amount} TTT</h4>
                  <div className="text-2xl font-bold text-blue-600">{pack.price}</div>
                  <div className="text-xs text-gray-600 mt-1">
                    = {pack.amount} {t('searches')}
                  </div>
                </div>
                
                <Button 
                  className="w-full bg-blue-600 text-white hover:bg-blue-700"
                  onClick={() => handlePurchaseTTT(pack.amount)}
                >
                  {t('buy_ttt_credits', { amount: pack.amount })}
                </Button>
              </div>
            ))}
          </div>
          
          <div className="text-center mt-4 text-sm text-gray-600">
            💡 {t('recharge_or_upgrade')}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

// Universal Header with Premium/TTT CTAs
const UniversalHeader = ({ userSession }) => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0, loading: true });
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [showPremiumModal, setShowPremiumModal] = useState(false);

  useEffect(() => {
    if (userSession) {
      loadUserStatus();
    }
  }, [userSession]);

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        is_premium: response.data.is_premium,
        ttt_balance: response.data.ttt_balance,
        loading: false
      });
    } catch (error) {
      console.error('Error loading user status:', error);
      setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
    }
  };

  const handlePremiumSubscribe = async (type) => {
    try {
      const packageType = type === 'monthly' ? 'premium_monthly' : 'premium_yearly';
      const checkoutData = await StripeService.createCheckoutSession(packageType, userSession);
      StripeService.redirectToCheckout(checkoutData.checkout_url);
      setShowPremiumModal(false);
    } catch (error) {
      console.error('Error subscribing to premium:', error);
      toast.error('Erreur lors de l\'abonnement Premium');
    }
  };

  if (!userSession || userStatus.loading) {
    return null;
  }

  return (
    <>
      {/* Fixed Header */}
      <div className="universal-header">
        <div className="universal-header-content">
          {/* Left side - Logo/Brand + PWA Install */}
          <div className="universal-header-left">
            <button 
              onClick={() => navigate('/')}
              className="universal-header-logo"
            >
              🌍 TTT
            </button>
            {/* PWA Install Button Simple */}
            <button
              onClick={() => setShowPWAInstructions(true)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                padding: '0.5rem 1rem',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: 'pointer',
                boxShadow: '0 2px 8px rgba(102, 126, 234, 0.3)'
              }}
            >
              📱 Installer
            </button>
          </div>

          {/* Right side - CTAs */}
          <div className="universal-header-right">
            {/* TTT Counter/Button */}
            {!userStatus.is_premium && (
              <button
                onClick={() => setShowTTTShop(true)}
                className="universal-header-cta universal-header-cta-credits"
              >
                <div className="universal-header-cta-icon">💰</div>
                <div className="universal-header-cta-content">
                  <div className="universal-header-cta-title">{userStatus.ttt_balance} TTT</div>
                  <div className="universal-header-cta-subtitle">{t('buy_credits')}</div>
                </div>
              </button>
            )}

            {/* Premium Button */}
            {!userStatus.is_premium && (
              <button
                onClick={() => setShowPremiumModal(true)}
                className="universal-header-cta universal-header-cta-premium"
              >
                <div className="universal-header-cta-icon">👑</div>
                <div className="universal-header-cta-content">
                  <div className="universal-header-cta-title">Premium</div>
                  <div className="universal-header-cta-subtitle">{t('unlimited_access')}</div>
                </div>
              </button>
            )}

            {/* Premium Badge */}
            {userStatus.is_premium && (
              <div className="universal-header-premium-badge">
                <Crown className="h-4 w-4" />
                <span className="font-semibold">Premium Actif</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Modals with proper overlay and z-index */}
      <ModalOverlay isOpen={showTTTShop || showPremiumModal} onClose={() => {
        setShowTTTShop(false);
        setShowPremiumModal(false);
      }} />

      {/* Optimized TTT Shop Modal */}
      <OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Premium Modal */}
      <EnhancedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
      />
    </>
  );
};

// Modal Overlay Component
const ModalOverlay = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div 
      className="modal-overlay"
      onClick={onClose}
    />
  );
};

// Enhanced TTT Shop Modal with better z-index and responsive design
// Enhanced TTT Shop Modal with better z-index and responsive design
const EnhancedTTTShopModal = ({ isOpen, onClose, userSession }) => {
  const { t } = useTranslation();
  const [userStatus, setUserStatus] = useState({ ttt_balance: 0, days_until_reset: 30 });
  const [loading, setLoading] = useState(false);

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        ttt_balance: response.data.ttt_balance,
        days_until_reset: response.data.days_until_reset
      });
    } catch (error) {
      console.error('Error loading user status:', error);
    }
  };

  useEffect(() => {
    if (isOpen && userSession) {
      loadUserStatus();
    }
  }, [isOpen, userSession]);

  const handlePurchaseTTT = async (amount) => {
    try {
      setLoading(true);
      
      const packageTypeMap = {
        10: 'ttt_10',
        25: 'ttt_25', 
        50: 'ttt_50'
      };
      
      const packageType = packageTypeMap[amount];
      if (!packageType) {
        throw new Error('Invalid TTT amount');
      }
      
      const checkoutData = await StripeService.createCheckoutSession(packageType, userSession);
      StripeService.redirectToCheckout(checkoutData.checkout_url);
      
    } catch (error) {
      console.error('Error purchasing TTT:', error);
      toast.error('Erreur lors de l\'achat des TTT');
    } finally {
      setLoading(false);
    }
  };

  const tttPacks = [
    { amount: 5, price: '1,99€', searches: 5 },
    { amount: 20, price: '5,99€', searches: 20, popular: true },
    { amount: 50, price: '12,99€', searches: 50 }
  ];

  if (!isOpen) return null;

  return (
    <div className="enhanced-modal-container">
      <div className="enhanced-modal-content">
        {/* Header */}
        <div className="enhanced-modal-header">
          <div className="enhanced-modal-title">
            <div className="enhanced-modal-icon">💰</div>
            <h2>{t('ttt.boutique')}</h2>
          </div>
          <button 
            onClick={onClose}
            className="enhanced-modal-close"
          >
            ✕
          </button>
        </div>

        {/* Current Status */}
        <div className="enhanced-modal-status">
          <div className="status-card status-card-credits">
            <div className="status-number">{userStatus.ttt_balance}</div>
            <div className="status-label">{t('ttt.remaining')}</div>
          </div>
          <div className="status-info">
            <div>🔄 {t('renewal_in_days', { days: userStatus.days_until_reset })} ({userStatus.monthly_free_ttt || 10} {t('free_ttt_bonus')})</div>
            <div>💡 {t('one_search_one_ttt')}</div>
          </div>
        </div>

        {/* TTT Packs */}
        <div className="enhanced-modal-body">
          <h3 className="enhanced-modal-subtitle">{t('choose_your_pack')}:</h3>
          <div className="ttt-packs-grid">
            {tttPacks.map((pack, index) => (
              <div key={index} className={`ttt-pack-card ${pack.popular ? 'ttt-pack-popular' : ''}`}>
                {pack.popular && <div className="ttt-pack-badge">⭐ {t('popular')}</div>}
                
                <div className="ttt-pack-header">
                  <div className="ttt-pack-amount">{pack.amount} TTT</div>
                  <div className="ttt-pack-price">{pack.price}</div>
                </div>
                
                <div className="ttt-pack-description">
                  = {pack.searches} {t('searches')}
                </div>
                
                <button 
                  className={`ttt-pack-btn ${pack.popular ? 'ttt-pack-btn-popular' : ''}`}
                  onClick={() => handlePurchaseTTT(pack.amount)}
                  disabled={loading}
                >
                  {loading ? 'Traitement...' : t('buy_ttt_credits', { amount: pack.amount }) + ' – ' + pack.price}
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="enhanced-modal-footer">
          <div className="premium-alternative">
            <p>💡 {t('upgrade_to_premium_unlimited')}</p>
          </div>
        </div>
      </div>
    </div>
  );
};

// Enhanced Premium Modal
const EnhancedPremiumModal = ({ isOpen, onClose, onUpgrade, userSession }) => {
  const { t } = useTranslation();

  const plans = [
    {
      name: 'Plan Gratuit',
      price: '0€',
      period: '',
      features: [
        '10 TTT par mois',
        '1 recherche = 1 TTT',
        'Renouvellement mensuel',
        'Fonctionnalités de base'
      ],
      buttonText: 'Plan actuel',
      buttonDisabled: true,
      current: true
    },
    {
      name: 'Premium Mensuel',
      price: '9,99€',
      period: '/mois',
      features: [
        'Recherches illimitées',
        'Sans publicité',
        'Itinéraires jour par jour',
        'Accès offline',
        'Alertes sécurité temps réel',
        'Centres d\'intérêt détaillés'
      ],
      buttonText: 'Passer en Premium (illimité) – 9,99€/mois',
      buttonDisabled: false,
      type: 'monthly',
      popular: true
    },
    {
      name: 'Premium Annuel',
      price: '79,99€',
      period: '/an',
      features: [
        'Recherches illimitées',
        'Sans publicité',
        'Itinéraires jour par jour',
        'Accès offline',
        'Alertes sécurité temps réel',
        'Centres d\'intérêt détaillés',
        'Économies (-33%)'
      ],
      buttonText: 'Passer en Premium (illimité) – 79,99€/an',
      buttonDisabled: false,
      type: 'yearly'
    }
  ];

  if (!isOpen) return null;

  return (
    <div className="enhanced-modal-container">
      <div className="enhanced-modal-content enhanced-modal-large">
        {/* Header */}
        <div className="enhanced-modal-header">
          <div className="enhanced-modal-title">
            <div className="enhanced-modal-icon">👑</div>
            <h2>Passer en Premium</h2>
          </div>
          <button 
            onClick={onClose}
            className="enhanced-modal-close"
          >
            ✕
          </button>
        </div>

        {/* Plans Grid */}
        <div className="enhanced-modal-body">
          <div className="premium-plans-grid">
            {plans.map((plan, index) => (
              <div key={index} className={`premium-plan-card ${
                plan.popular ? 'premium-plan-popular' : 
                plan.current ? 'premium-plan-current' : ''
              }`}>
                {plan.popular && <div className="premium-plan-badge">🔥 Populaire</div>}
                
                <div className="premium-plan-header">
                  <h3 className="premium-plan-name">{plan.name}</h3>
                  <div className="premium-plan-price">
                    {plan.price}
                    <span className="premium-plan-period">{plan.period}</span>
                  </div>
                </div>
                
                <ul className="premium-plan-features">
                  {plan.features.map((feature, idx) => (
                    <li key={idx}>
                      <CheckCircle className="h-4 w-4 text-green-500" />
                      {feature}
                    </li>
                  ))}
                </ul>
                
                <button 
                  className={`premium-plan-btn ${
                    plan.popular ? 'premium-plan-btn-popular' :
                    plan.current ? 'premium-plan-btn-current' : 'premium-plan-btn-normal'
                  }`}
                  disabled={plan.buttonDisabled}
                  onClick={plan.type ? async () => {
                    try {
                      await onUpgrade(plan.type);
                    } catch (error) {
                      console.error('Error upgrading:', error);
                    }
                  } : undefined}
                >
                  {plan.buttonText}
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

// ActionBar component removed - functionality moved to bottom navigation only

// Modern Bottom Navigation Bar (Nouvelle barre inférieure moderne)
const ModernBottomNavigation = ({ userSession }) => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false); // NEW
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0 });

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        is_premium: response.data.is_premium,
        ttt_balance: response.data.ttt_balance
      });
    } catch (error) {
      console.error('Error loading user status:', error);
    }
  };

  useEffect(() => {
    if (userSession) {
      loadUserStatus();
    }
    
    // Listen for TTT balance updates
    const handleTTTUpdate = () => {
      if (userSession) {
        loadUserStatus();
      }
    };
    
    window.addEventListener('tttBalanceUpdated', handleTTTUpdate);
    
    return () => {
      window.removeEventListener('tttBalanceUpdated', handleTTTUpdate);
    };
  }, [userSession]);

  const handlePremiumSubscribe = async (type) => {
    try {
      if (type === 'ttt') {
        // Open TTT Shop instead of Premium upgrade
        setShowPremiumModal(false);
        setShowTTTShop(true);
        return;
      }
      
      console.log(`🎯 Premium subscribe initiated: ${type}`);
      const packageType = type === 'monthly' ? 'premium_monthly' : 'premium_yearly';
      const checkoutData = await StripeService.createCheckoutSession(packageType, userSession);
      console.log('✅ Checkout session created, redirecting to Stripe...');
      
      // Fermer le modal avant la redirection
      setShowPremiumModal(false);
      
      // Redirection Stripe (synchrone, pas d'await)
      StripeService.redirectToCheckout(checkoutData.checkout_url);
    } catch (error) {
      console.error('❌ Error subscribing to premium:', error);
      toast.error('Erreur lors de l\'abonnement Premium');
    }
  };

  const handleGoBack = () => {
    if (window.history.length > 1) {
      navigate(-1); // Go back in browser history
    } else {
      navigate('/'); // Fallback to home
    }
  };

  const navItems = [
    {
      id: 'back',
      icon: '←',
      label: t('back'),
      action: handleGoBack,
      show: location.pathname !== '/', // Only show back button if not on home
      className: 'nav-item-back'
    },
    {
      id: 'home',
      icon: '🏠',
      label: t('home'),
      path: '/',
      show: true,
      className: 'nav-item-home'
    },
    {
      id: 'credits',
      icon: '💰',
      label: userStatus.is_premium ? 'Premium' : `${userStatus.ttt_balance} ${t('credits')}`,
      action: userStatus.is_premium ? null : () => setShowTTTShop(true),
      show: true,
      className: userStatus.is_premium ? 'nav-item-premium' : 'nav-item-credits'
    },
    {
      id: 'premium',
      icon: '👑',
      label: t('premium'),
      action: userStatus.is_premium ? null : () => setShowPremiumModal(true),
      show: !userStatus.is_premium,
      className: 'nav-item-premium-upgrade'
    },
    {
      id: 'feedback',
      icon: '💬',
      label: t('feedback'),
      action: () => setShowFeedbackModal(true),
      show: true,
      className: 'nav-item-feedback'
    },
    {
      id: 'settings',
      icon: '⚙️',
      label: t('settings'),
      action: () => setShowSettingsModal(true),
      show: true,
      className: 'nav-item-settings'
    }
  ];

  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <>
      {/* Modern Bottom Navigation Bar - Permanent sur toutes les pages */}
      <div className="modern-bottom-nav">
        <div className="modern-bottom-nav-content">
          {navItems.filter(item => item.show).map((item) => (
            <button
              key={item.id}
              onClick={item.path ? () => navigate(item.path) : item.action}
              onTouchStart={item.path ? () => navigate(item.path) : item.action} // Add touch support for mobile
              className={`modern-nav-btn ${item.className || ''} ${
                item.path && isActive(item.path) ? 'modern-nav-btn-active' : ''
              }`}
              disabled={userStatus.is_premium && item.id === 'premium'}
            >
              <div className="modern-nav-icon">{item.icon}</div>
              <div className="modern-nav-label">{item.label}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Optimized TTT Shop Modal */}
<OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Optimized Premium Modal */}
      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Feedback Modal */}
      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />
      
      {/* Settings Modal - NEW */}
      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />
    </>
  );
};

// Fixed Monetization Buttons Component
const FixedMonetizationButtons = ({ userSession, onShowPremiumModal, onShowTTTShop }) => {
  const { t } = useTranslation();
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0, loading: true });

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        is_premium: response.data.is_premium,
        ttt_balance: response.data.ttt_balance,
        loading: false
      });
    } catch (error) {
      console.error('Error loading user status:', error);
      setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
    }
  };

  useEffect(() => {
    if (userSession) {
      loadUserStatus();
    }
  }, [userSession]);

  if (!userSession || userStatus.loading) {
    return null;
  }

  return (
    <div className="fixed bottom-6 right-6 z-40 flex flex-col gap-3 md:flex md:z-50 hidden md:block">
      {/* TTT Credits Button - Always visible for non-premium users */}
      {!userStatus.is_premium && (
        <Button
          onClick={onShowTTTShop}
          className="btn-ttt shadow-lg rounded-full px-4 py-3 text-sm font-medium flex items-center gap-2 transition-all duration-200 hover:scale-105"
          size="sm"
        >
          <span className="ttt-counter-badge">
            {userStatus.ttt_balance}
          </span>
          TTT
        </Button>
      )}

      {/* Premium Button - Only visible for non-premium users */}
      {!userStatus.is_premium && (
        <Button
          onClick={onShowPremiumModal}
          className="btn-premium shadow-lg rounded-full px-4 py-3 text-sm font-medium flex items-center gap-2 transition-all duration-200 hover:scale-105"
          size="sm"
        >
          <Crown className="h-4 w-4" />
          Premium
        </Button>
      )}

      {/* Premium Status Badge - Only visible for premium users */}
      {userStatus.is_premium && (
        <div className="premium-status-badge shadow-lg rounded-full px-4 py-3 text-sm font-medium flex items-center gap-2">
          <Crown className="h-4 w-4" />
          <span className="text-xs">{t('premium_user')}</span>
        </div>
      )}
    </div>
  );
};

// TTT Shop Modal Component
const TTTShopModal = ({ isOpen, onClose, userSession }) => {
  const { t } = useTranslation();
  const [userStatus, setUserStatus] = useState({ ttt_balance: 0, days_until_reset: 30 });
  const [loading, setLoading] = useState(false);

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        ttt_balance: response.data.ttt_balance,
        days_until_reset: response.data.days_until_reset
      });
    } catch (error) {
      console.error('Error loading user status:', error);
    }
  };

  useEffect(() => {
    if (isOpen && userSession) {
      loadUserStatus();
    }
  }, [isOpen, userSession]);

  const handlePurchaseTTT = async (amount) => {
    try {
      setLoading(true);
      
      // Determine package type based on amount
      const packageTypeMap = {
        10: 'ttt_10',
        25: 'ttt_25', 
        50: 'ttt_50'
      };
      
      const packageType = packageTypeMap[amount];
      if (!packageType) {
        throw new Error('Invalid TTT amount');
      }
      
      // Create Stripe checkout session
      const checkoutData = await StripeService.createCheckoutSession(packageType, userSession);
      
      // Redirect to Stripe Checkout
      StripeService.redirectToCheckout(checkoutData.checkout_url);
      
    } catch (error) {
      console.error('Error purchasing TTT:', error);
      toast.error('Erreur lors de l\'achat des TTT');
    } finally {
      setLoading(false);
    }
  };

  const tttPacks = [
    { amount: 5, price: '1,99€', searches: 5 },
    { amount: 20, price: '5,99€', searches: 20, popular: true },
    { amount: 50, price: '12,99€', searches: 50 }
  ];

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="w-[95vw] max-w-2xl max-h-[90vh] overflow-y-auto mx-auto">
        <DialogHeader>
          <DialogTitle className="text-xl md:text-2xl text-center flex items-center justify-center gap-2">
            <div className="bg-blue-100 text-blue-600 rounded-full w-8 h-8 flex items-center justify-center font-bold text-sm">
              TTT
            </div>
            {t('ttt_boutique')}
          </DialogTitle>
        </DialogHeader>
        
        {/* Current Status - Mobile Responsive */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 md:p-4 mb-4 md:mb-6">
          <div className="text-center">
            <div className="text-xl md:text-2xl font-bold text-blue-800 mb-1">
              {userStatus.ttt_balance} {t('ttt_remaining')}
            </div>
            <div className="text-xs md:text-sm text-blue-600">
              🔄 {t('renewal_in_days', { days: userStatus.days_until_reset })} (10 {t('free_ttt_bonus')})
            </div>
            <div className="text-xs text-blue-500 mt-2">
              💡 {t('one_search_one_ttt')}
            </div>
          </div>
        </div>

        {/* TTT Packs - Responsive Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 md:gap-4 mb-4 md:mb-6">
          {tttPacks.map((pack, index) => (
            <div key={index} className={`relative p-3 md:p-4 rounded-lg border-2 ${
              pack.popular ? 'border-green-400 bg-gradient-to-b from-green-50 to-emerald-50' : 'border-gray-200'
            }`}>
              {pack.popular && (
                <div className="absolute -top-2 left-1/2 transform -translate-x-1/2">
                  <Badge className="bg-green-500 text-white text-xs px-2 py-1">⭐ {t('popular')}</Badge>
                </div>
              )}
              
              <div className="text-center mb-3">
                <div className="text-xl md:text-2xl font-bold text-gray-900">{pack.amount} TTT</div>
                <div className="text-lg md:text-xl font-semibold text-blue-600">{pack.price}</div>
                <div className="text-xs md:text-sm text-gray-600 mt-1">
                  = {pack.searches} {t('searches')}
                </div>
              </div>
              
              <Button 
                className={`w-full text-sm md:text-base py-2 md:py-3 ${
                  pack.popular ? 'bg-green-600 hover:bg-green-700' : 'bg-blue-600 hover:bg-blue-700'
                } text-white`}
                onClick={() => handlePurchaseTTT(pack.amount)}
                disabled={loading}
              >
                {loading ? (
                  <div className="flex items-center justify-center gap-2">
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    <span className="hidden sm:inline">Chargement...</span>
                  </div>
                ) : (
                  <span className="truncate">{t('buy_ttt_credits', { amount: pack.amount })} – {pack.price}</span>
                )}
              </Button>
            </div>
          ))}
        </div>

        {/* Premium Alternative - Mobile Responsive */}
        <div className="border-t pt-3 md:pt-4">
          <div className="text-center">
            <p className="text-sm md:text-base text-gray-600 mb-3">
              💡 {t('upgrade_to_premium_unlimited')}
            </p>
            <Button 
              variant="outline"
              className="w-full sm:w-auto text-yellow-600 border-yellow-400 hover:bg-yellow-50 text-sm md:text-base py-2 md:py-3"
              onClick={() => {
                onClose();
                // This will be handled by parent component
              }}
            >
              <Crown className="h-4 w-4 mr-2" />
              Découvrir Premium
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

// Payment Success Page Component
const PaymentSuccessPage = () => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [paymentStatus, setPaymentStatus] = useState('checking');
  const [paymentDetails, setPaymentDetails] = useState(null);

  useEffect(() => {
    checkPaymentStatus();
  }, []);

  const checkPaymentStatus = async () => {
    try {
      // Get session_id from URL parameters
      const urlParams = new URLSearchParams(window.location.search);
      const sessionId = urlParams.get('session_id');
      
      if (!sessionId) {
        setPaymentStatus('error');
        return;
      }

      // Poll payment status with retry mechanism
      let attempts = 0;
      const maxAttempts = 10;
      const pollInterval = 2000; // 2 seconds

      const pollStatus = async () => {
        try {
          const statusData = await StripeService.checkPaymentStatus(sessionId);
          
          if (statusData.payment_status === 'paid') {
            setPaymentStatus('success');
            setPaymentDetails(statusData);
            return;
          } else if (statusData.status === 'expired') {
            setPaymentStatus('expired');
            return;
          }

          // Continue polling if payment is still processing
          attempts++;
          if (attempts < maxAttempts) {
            setTimeout(pollStatus, pollInterval);
          } else {
            setPaymentStatus('timeout');
          }
        } catch (error) {
          console.error('Error checking payment status:', error);
          setPaymentStatus('error');
        }
      };

      await pollStatus();
    } catch (error) {
      console.error('Error in payment status check:', error);
      setPaymentStatus('error');
    }
  };

  const getStatusMessage = () => {
    switch (paymentStatus) {
      case 'checking':
        return {
          icon: '⏳',
          title: 'Vérification du paiement...',
          message: 'Veuillez patienter pendant que nous confirmons votre paiement.',
          color: 'text-blue-600'
        };
      case 'success':
        return {
          icon: '✅',
          title: 'Paiement réussi !',
          message: paymentDetails?.metadata?.payment_type === 'ttt_purchase' 
            ? `Vos TTT ont été ajoutés à votre compte !`
            : 'Votre abonnement Premium est maintenant actif !',
          color: 'text-green-600'
        };
      case 'expired':
        return {
          icon: '⏰',
          title: 'Session expirée',
          message: 'La session de paiement a expiré. Veuillez réessayer.',
          color: 'text-orange-600'
        };
      case 'timeout':
        return {
          icon: '⏱️',
          title: 'Délai d\'attente dépassé',
          message: 'La vérification prend plus de temps que prévu. Vérifiez votre email pour la confirmation.',
          color: 'text-yellow-600'
        };
      default:
        return {
          icon: '❌',
          title: 'Erreur de paiement',
          message: 'Une erreur est survenue lors du traitement de votre paiement.',
          color: 'text-red-600'
        };
    }
  };

  const statusInfo = getStatusMessage();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-2xl text-center">
        <CardContent className="p-8">
          <div className="text-6xl mb-4">{statusInfo.icon}</div>
          <h1 className={`text-3xl font-bold mb-4 ${statusInfo.color}`}>
            {statusInfo.title}
          </h1>
          <p className="text-lg text-gray-600 mb-8">
            {statusInfo.message}
          </p>

          {paymentStatus === 'success' && paymentDetails && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
              <div className="text-green-800">
                <h3 className="font-semibold mb-2">Détails du paiement</h3>
                <p>Montant : {(paymentDetails.amount_total / 100).toFixed(2)} {paymentDetails.currency.toUpperCase()}</p>
                {paymentDetails.metadata?.payment_type === 'ttt_purchase' && (
                  <p>TTT ajoutés : {paymentDetails.metadata?.ttt_amount}</p>
                )}
                {paymentDetails.metadata?.payment_type === 'subscription' && (
                  <p>Type d'abonnement : {paymentDetails.metadata?.package_type}</p>
                )}
              </div>
            </div>
          )}

          <div className="flex gap-4 justify-center">
            <Button 
              onClick={() => navigate('/')}
              className="bg-blue-600 text-white hover:bg-blue-700"
            >
              Accueil
            </Button>
            {paymentStatus === 'success' && (
              <Button 
                onClick={() => navigate('/profile')}
                className="bg-green-600 text-white hover:bg-green-700"
              >
                Mon Profil
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Payment Cancelled Page Component  
const PaymentCancelledPage = () => {
  const { t } = useTranslation();
  const navigate = useNavigate();

  // Redirection automatique vers le profil sans message d'erreur
  // L'utilisateur a simplement cliqué sur "Retour" - pas besoin de l'alarmer
  React.useEffect(() => {
    // Message discret et rassurant via toast au lieu d'une page d'erreur
    const showToast = () => {
      if (typeof toast !== 'undefined') {
        toast.info(t('payment_not_processed') || 'Aucun paiement n\'a été effectué', {
          duration: 3000,
          position: 'top-center'
        });
      }
    };
    
    // Petit délai pour éviter une redirection trop brutale
    const timer = setTimeout(() => {
      showToast();
      navigate('/profile');
    }, 300);
    
    return () => clearTimeout(timer);
  }, [navigate, t]);

  // Afficher un écran de transition minimal pendant la redirection
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-md text-center">
        <CardContent className="p-8">
          <div className="text-4xl mb-4">↩️</div>
          <p className="text-lg text-gray-600">
            Retour à l'application...
          </p>
        </CardContent>
      </Card>
    </div>
  );
};

// No TTT Left Page Component
const NoTTTLeftPage = ({ onUpgrade, onPurchaseTTT, userSession, tttBalance, daysUntilReset }) => {
  const { t } = useTranslation();

  return (
    <div className="min-h-screen bg-gradient-to-br from-red-50 to-orange-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-2xl text-center">
        <CardContent className="p-8">
          <div className="text-6xl mb-4">😅</div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            {t('no_ttt_left')}
          </h1>
          <p className="text-lg text-gray-600 mb-6">
            {t('ttt_remaining_this_month', { count: tttBalance })}
          </p>
          
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <p className="text-blue-800 text-sm">
              ⏰ Vos TTT se rechargeront automatiquement dans <strong>{daysUntilReset} jours</strong>
            </p>
          </div>

          <p className="text-gray-700 mb-8">
            {t('recharge_or_upgrade')}
          </p>

          {/* TTT Purchase Options */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <Button 
              onClick={() => onPurchaseTTT(5)}
              className="p-4 bg-blue-100 text-blue-800 hover:bg-blue-200 border-2 border-blue-300"
              variant="outline"
            >
              <div className="text-center">
                <div className="text-lg font-bold">5 TTT</div>
                <div className="text-sm">1,99€</div>
                <div className="text-xs">5 recherches</div>
              </div>
            </Button>
            
            <Button 
              onClick={() => onPurchaseTTT(20)}
              className="p-4 bg-green-100 text-green-800 hover:bg-green-200 border-2 border-green-400"
              variant="outline"
            >
              <div className="text-center">
                <div className="text-lg font-bold">20 TTT</div>
                <div className="text-sm">5,99€</div>
                <div className="text-xs">20 recherches</div>
                <Badge className="bg-green-500 text-white text-xs mt-1">Populaire</Badge>
              </div>
            </Button>
            
            <Button 
              onClick={() => onPurchaseTTT(50)}
              className="p-4 bg-purple-100 text-purple-800 hover:bg-purple-200 border-2 border-purple-300"
              variant="outline"
            >
              <div className="text-center">
                <div className="text-lg font-bold">50 TTT</div>
                <div className="text-sm">12,99€</div>
                <div className="text-xs">50 recherches</div>
              </div>
            </Button>
          </div>

          {/* Premium Option */}
          <div className="border-t pt-6">
            <div className="bg-gradient-to-r from-yellow-50 to-orange-50 border border-yellow-200 rounded-lg p-6 mb-4">
              <Crown className="h-8 w-8 text-yellow-600 mx-auto mb-2" />
              <h3 className="text-xl font-semibold text-yellow-800 mb-2">
                {t('premium_plan')}
              </h3>
              <p className="text-yellow-700 text-sm mb-4">
                {t('unlimited_access')} + {t('exclusive_features')}
              </p>
              <Button 
                onClick={() => onUpgrade('monthly')}
                className="bg-gradient-to-r from-yellow-500 to-orange-500 text-white hover:from-yellow-600 hover:to-orange-600"
              >
                <Crown className="h-4 w-4 mr-2" />
                Passer à Premium - 9,99€/mois
              </Button>
            </div>
          </div>

          <Button 
            variant="outline" 
            onClick={() => window.history.back()}
            className="mt-4"
          >
            Retour
          </Button>
        </CardContent>
      </Card>
    </div>
  );
};

// Back button component
const BackButton = ({ onClick }) => (
  <button className="back-button" onClick={onClick}>
    <ArrowLeft className="h-4 w-4" />
  </button>
);

// Language selector component
const LanguageSelector = () => {
  const { i18n } = useTranslation();
  
  const languages = [
    { code: 'fr', name: 'Français', flag: '🇫🇷' },
    { code: 'en', name: 'English', flag: '🇺🇸' },
    { code: 'es', name: 'Español', flag: '🇪🇸' },
    { code: 'de', name: 'Deutsch', flag: '🇩🇪' }
  ];

  return (
    <div className="language-selector">
      <select 
        value={i18n.language} 
        onChange={(e) => {
          const newLang = e.target.value;
          i18n.changeLanguage(newLang);
          
          // SOLUTION ROBUSTE: Mettre à jour l'attribut lang du HTML
          document.documentElement.setAttribute('lang', newLang);
          
          // Dispatch événement pour le script PWA vanilla JS (backup)
          window.dispatchEvent(new CustomEvent('languageChanged', { detail: { language: newLang } }));
          console.log('🌐 Language changed to:', newLang);
        }}
        className="language-dropdown"
      >
        {languages.map(lang => (
          <option key={lang.code} value={lang.code}>
            {lang.flag} {lang.name}
          </option>
        ))}
      </select>
    </div>
  );
};

// Transport mode selector with colorful icons
const TransportModeSelector = ({ selectedMode, onModeChange, t }) => {
  const transportModes = [
    { id: 'walking', icon: '🚶', label: t('walking'), className: 'transport-walking' },
    { id: 'cycling', icon: '🚴', label: t('cycling'), className: 'transport-cycling' },
    { id: 'driving', icon: '🚗', label: t('driving'), className: 'transport-driving' },
    { id: 'transit', icon: '🚌', label: t('transit'), className: 'transport-transit' }
  ];

  return (
    <div className="grid grid-cols-4 gap-3">
      {transportModes.map((mode) => (
        <div
          key={mode.id}
          className="text-center cursor-pointer"
          onClick={() => onModeChange(mode.id)}
        >
          <div className={`transport-icon ${mode.className} ${
            selectedMode === mode.id ? 'selected' : ''
          }`}>
            {mode.icon}
          </div>
          <p className="text-sm font-medium text-gray-700">{mode.label}</p>
        </div>
      ))}
    </div>
  );
};

// Star Rating Component
const StarRating = ({ rating, onRatingChange, readonly = false, interactive = false }) => {
  const [hoverRating, setHoverRating] = useState(0);

  return (
    <div className="rating-stars">
      {[1, 2, 3, 4, 5].map((star) => (
        <Star
          key={star}
          className={`h-4 w-4 transition-colors cursor-pointer ${
            interactive ? 'star-interactive' : ''
          } ${
            (hoverRating || rating) >= star
              ? 'text-yellow-400 fill-yellow-400'
              : 'text-gray-300'
          }`}
          onMouseEnter={() => !readonly && setHoverRating(star)}
          onMouseLeave={() => !readonly && setHoverRating(0)}
          onClick={() => !readonly && onRatingChange && onRatingChange(star)}
        />
      ))}
    </div>
  );
};

// Clean external ratings display
const ExternalRatings = ({ activity }) => (
  <div className="external-ratings">
    <div className="rating-badge tripadvisor-badge">
      <span className="text-xs font-semibold">TripAdvisor</span>
      <StarRating rating={activity.tripadvisor_rating} readonly />
      <span className="text-xs">({activity.tripadvisor_reviews})</span>
    </div>
    <div className="rating-badge google-badge">
      <span className="text-xs font-semibold">Google</span>
      <StarRating rating={activity.google_rating} readonly />
      <span className="text-xs">({activity.google_reviews})</span>
    </div>
  </div>
);

// Share Component
const ShareActivity = ({ activity, url }) => {
  const { t } = useTranslation();
  const shareUrl = url || window.location.href;
  const shareText = `${t('share_activity')}: ${activity.title}`;

  const copyToClipboard = async () => {
    try {
      // Méthode 1 : Clipboard API moderne (préférée)
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(shareUrl);
        toast.success(t('link_copied'));
      } else {
        // Méthode 2 : Fallback avec textarea cachée (compatible tous navigateurs)
        const textarea = document.createElement('textarea');
        textarea.value = shareUrl;
        textarea.style.position = 'fixed';
        textarea.style.top = '-9999px';
        textarea.style.left = '-9999px';
        document.body.appendChild(textarea);
        
        textarea.select();
        textarea.setSelectionRange(0, textarea.value.length);
        
        const successful = document.execCommand('copy');
        document.body.removeChild(textarea);
        
        if (successful) {
          toast.success(t('link_copied'));
        } else {
          throw new Error('Copy command failed');
        }
      }
    } catch (error) {
      console.error('Copy to clipboard failed:', error);
      // Méthode 3 : Fallback ultime - afficher l'URL pour copie manuelle
      toast.error(t('copy_failed_manual') || 'Copiez manuellement : ' + shareUrl, {
        duration: 5000
      });
    }
  };

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="btn-secondary">
          <Share2 className="h-4 w-4 mr-2" />
          {t('share')}
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{t('share_activity')}</DialogTitle>
        </DialogHeader>
        <div className="grid grid-cols-2 gap-4">
          <FacebookShareButton url={shareUrl} quote={shareText}>
            <div className="flex items-center gap-2 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer w-full">
              <FacebookIcon size={24} round />
              <span className="text-sm">{t('share_via_facebook')}</span>
            </div>
          </FacebookShareButton>

          <TwitterShareButton url={shareUrl} title={shareText}>
            <div className="flex items-center gap-2 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer w-full">
              <TwitterIcon size={24} round />
              <span className="text-sm">{t('share_via_twitter')}</span>
            </div>
          </TwitterShareButton>

          <WhatsappShareButton url={shareUrl} title={shareText}>
            <div className="flex items-center gap-2 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer w-full">
              <WhatsappIcon size={24} round />
              <span className="text-sm">{t('share_via_whatsapp')}</span>
            </div>
          </WhatsappShareButton>

          <EmailShareButton url={shareUrl} subject={shareText}>
            <div className="flex items-center gap-2 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer w-full">
              <EmailIcon size={24} round />
              <span className="text-sm">{t('share_via_email')}</span>
            </div>
          </EmailShareButton>

          <button
            onClick={copyToClipboard}
            className="col-span-2 flex items-center justify-center gap-2 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer w-full"
          >
            <ExternalLink size={24} />
            <span className="text-sm">{t('copy_link')}</span>
          </button>
        </div>
      </DialogContent>
    </Dialog>
  );
};

// Rating/Feedback Component
const ActivityFeedback = ({ activity, userSession }) => {
  const { t } = useTranslation();
  const [rating, setRating] = useState(0);
  const [comment, setComment] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [activityRating, setActivityRating] = useState({ average_rating: 0, rating_count: 0 });

  useEffect(() => {
    loadActivityRating();
  }, [activity.id]);

  const loadActivityRating = async () => {
    try {
      const response = await axios.get(`${API}/activity-rating/${activity.id}`);
      setActivityRating(response.data);
    } catch (error) {
      console.error('Error loading rating:', error);
    }
  };

  const submitFeedback = async () => {
    if (rating === 0) return;

    setIsSubmitting(true);
    try {
      await axios.post(
        `${API}/feedback/${activity.id}?user_session=${userSession}`,
        { rating, comment }
      );
      toast.success(t('rating_submitted'));
      setRating(0);
      setComment('');
      loadActivityRating();
    } catch (error) {
      toast.error(t('rating_error'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="btn-secondary">
          <Star className="h-4 w-4 mr-2" />
          {t('rate_activity')}
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{t('rate_experience')}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4">
          {activityRating.rating_count > 0 && (
            <div className="text-center p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center justify-center gap-2 mb-1">
                <StarRating rating={activityRating.average_rating} readonly />
                <span className="font-semibold">{activityRating.average_rating}</span>
              </div>
              <p className="text-sm text-gray-600">
                {t('based_on_reviews', { count: activityRating.rating_count })}
              </p>
            </div>
          )}
          
          <div>
            <p className="mb-2 text-sm font-medium">{t('rate_stars')}</p>
            <StarRating rating={rating} onRatingChange={setRating} interactive />
          </div>
          
          <div>
            <p className="mb-2 text-sm font-medium">{t('add_comment')}</p>
            <Textarea
              placeholder={t('comment_placeholder')}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              rows={3}
              className="input-clean"
            />
          </div>
          
          <Button 
            onClick={submitFeedback} 
            disabled={rating === 0 || isSubmitting}
            className="w-full btn-cta"
          >
            {t('submit_rating')}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
};

// Affiliate Links Component - Updated with new partners
const AffiliateLinks = ({ activity }) => {
  const { t } = useTranslation();
  
  // Updated affiliate partners with official links
  const affiliatePartners = [
    {
      name: 'GetYourGuide',
      logo: 'https://upload.wikimedia.org/wikipedia/commons/9/9e/GetYourGuide_logo.svg',
      url: 'https://www.getyourguide.com/?partner_id=DRMNRGK&utm_medium=online_publisher&cmp=TTT',
      color: '#ff6f61'
    },
    {
      name: 'Viator',
      logo: 'https://upload.wikimedia.org/wikipedia/commons/2/26/Viator_Logo.svg',
      url: 'https://www.viator.com/?pid=P00268279&mcid=42383&medium=link&medium_version=selector&campaign=TTT',
      color: '#00a8e1'
    },
    {
      name: 'Klook',
      logo: 'https://upload.wikimedia.org/wikipedia/commons/f/f4/Klook_logo.svg',
      url: 'https://affiliate.klook.com/redirect?aid=98536&aff_adid=1123169&k_site=https%3A%2F%2Fwww.klook.com%2F',
      color: '#ff6a00'
    }
  ];

  return (
    <div className="space-y-3">
      <p className="text-sm font-semibold text-gray-800 flex items-center gap-2">
        <ExternalLink className="h-4 w-4 text-blue-600" />
        {t('book_via')}:
      </p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {affiliatePartners.map((partner) => (
          <a
            key={partner.name}
            href={partner.url}
            target="_blank"
            rel="noopener noreferrer"
            className="affiliate-button"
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
              e.currentTarget.style.borderColor = partner.color;
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = '0 2px 6px rgba(0, 0, 0, 0.08)';
              e.currentTarget.style.borderColor = '#e5e7eb';
            }}
          >
            <img 
              src={partner.logo} 
              alt={partner.name}
              style={{
                height: '24px',
                maxWidth: '100px',
                objectFit: 'contain'
              }}
              onError={(e) => {
                e.target.style.display = 'none';
              }}
            />
            <span style={{
              flex: 1,
              fontSize: '14px',
              fontWeight: '500',
              color: '#111827',
              fontFamily: 'Inter, -apple-system, sans-serif'
            }}>
              {partner.name}
            </span>
            <ExternalLink style={{
              width: '16px',
              height: '16px',
              color: '#6b7280',
              flexShrink: 0
            }} />
          </a>
        ))}
      </div>
    </div>
  );
};

// History component with clean design
const HistoryModal = ({ userSession }) => {
  const { t } = useTranslation();
  const [history, setHistory] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadHistory();
    loadFavorites();
  }, [userSession]);

  const loadHistory = async () => {
    try {
      const response = await axios.get(`${API}/search-history/${userSession}`);
      setHistory(response.data.history || []);
    } catch (error) {
      console.error('Error loading history:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadFavorites = async () => {
    try {
      const response = await axios.get(`${API}/favorites/${userSession}`);
      setFavorites(response.data.favorites || []);
    } catch (error) {
      console.error('Error loading favorites:', error);
    }
  };

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline" className="btn-secondary">
          <History className="h-4 w-4 mr-2" />
          {t('history')}
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <History className="h-5 w-5" />
            {t('my_travel_history')}
          </DialogTitle>
        </DialogHeader>
        
        <div className="space-y-6 max-h-96 overflow-y-auto">
          {/* Favorites Section */}
          <div>
            <h3 className="font-semibold flex items-center gap-2 mb-3">
              <Heart className="h-4 w-4 text-red-500" />
              {t('my_favorites_count', { count: favorites.length })}
            </h3>
            <div className="space-y-2">
              {favorites.slice(0, 5).map((favorite, index) => (
                <div key={index} className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                  <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                  <span className="text-sm font-medium">{favorite.activity_title}</span>
                  <Badge className={`category-${favorite.activity_category} text-xs`}>
                    {favorite.activity_category}
                  </Badge>
                </div>
              ))}
            </div>
          </div>

          {/* Search History */}
          <div>
            <h3 className="font-semibold flex items-center gap-2 mb-3">
              <Clock className="h-4 w-4 text-blue-500" />
              {t('recent_searches')}
            </h3>
            <div className="space-y-2">
              {history.map((search, index) => (
                <div key={index} className="p-3 border border-gray-200 rounded-lg">
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="font-medium text-gray-900">{search.destination}</p>
                      <p className="text-sm text-gray-600">
                        {t('activities_count_found', { count: search.activities_count })}
                      </p>
                    </div>
                    <span className="text-xs text-gray-500">
                      {new Date(search.search_date).toLocaleDateString('fr-FR')}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

const HomePage = () => {
  const { t, i18n } = useTranslation();
  const [destination, setDestination] = useState("");
  const [loading, setLoading] = useState(false);
  const [inspiringDestinations, setInspiringDestinations] = useState([]);
  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [showDestinationGuidePopup, setShowDestinationGuidePopup] = useState(false);
  const [showPWAInstructions, setShowPWAInstructions] = useState(false);
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0, loading: true });
  const navigate = useNavigate();
  const location = useLocation();
  const userSession = getUserSession();

  // Sync language from URL path (e.g., /en, /es, /de)
  useEffect(() => {
    const SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de'];
    const pathSegments = location.pathname.split('/').filter(Boolean);
    const urlLang = pathSegments[0];
    
    if (SUPPORTED_LANGUAGES.includes(urlLang) && i18n.language !== urlLang) {
      i18n.changeLanguage(urlLang);
    }
  }, [location.pathname, i18n]);

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        is_premium: response.data.is_premium,
        ttt_balance: response.data.ttt_balance,
        loading: false
      });
    } catch (error) {
      console.error('Error loading user status:', error);
      setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
    }
  };

  const checkAuthStatus = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`);
      if (response.data.authenticated) {
        setUser(response.data.user);
      }
    } catch (error) {
      console.error('Auth check error:', error);
    } finally {
      setAuthLoading(false);
    }
  };

  const loadInspiringDestinations = async () => {
    try {
      const response = await axios.get(`${API}/inspiring-destinations?count=8`);
      setInspiringDestinations(response.data.inspiring_destinations || []);
    } catch (error) {
      console.error('Error loading inspiring destinations:', error);
    }
  };

  useEffect(() => {
    checkAuthStatus();
    loadInspiringDestinations();
    if (userSession) {
      loadUserStatus();
    }
  }, [userSession]);

  // Détecter les paramètres URL pour ouvrir les modals
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('showPremium') === 'true') {
      setShowPremiumModal(true);
      // Nettoyer l'URL
      window.history.replaceState({}, '', '/');
    } else if (params.get('showTTTShop') === 'true') {
      setShowTTTShop(true);
      window.history.replaceState({}, '', '/');
    } else if (params.get('showFeedback') === 'true') {
      setShowFeedbackModal(true);
      window.history.replaceState({}, '', '/');
    } else if (params.get('showSettings') === 'true') {
      setShowSettingsModal(true);
      window.history.replaceState({}, '', '/');
    }
  }, []);

  // Auto-start generation when coming from Simple Filter
  useEffect(() => {
    console.log('🔍 HomePage useEffect: Checking for auto_start_generation flag...');
    console.log('🔍 HomePage useEffect: Current location.pathname =', location.pathname);
    const autoStart = localStorage.getItem('auto_start_generation');
    console.log('🔍 HomePage useEffect: auto_start_generation =', autoStart);
    
    // Only trigger if we're actually on the homepage route
    if (location.pathname === '/' && autoStart === 'true') {
      console.log('🚀 HomePage: Auto-start generation detected, navigating to /results');
      localStorage.removeItem('auto_start_generation');
      // Navigate to results page which will trigger loadActivities
      console.log('🚀 HomePage: About to navigate to /results...');
      navigate('/results');
      console.log('✅ HomePage: navigate("/results") called');
    } else {
      console.log('ℹ️ HomePage: No auto-start flag detected or not on homepage, staying put');
    }
  }, [navigate, location.pathname]);

  const handleLogin = async () => {
    try {
      const response = await axios.get(`${API}/auth/redirect-url`);
      window.location.href = response.data.auth_url;
    } catch (error) {
      console.error('Login error:', error);
      toast.error(t('connection_error'));
    }
  };

  const handleLogout = async () => {
    try {
      await axios.post(`${API}/auth/logout`);
      setUser(null);
      toast.success(t('logout_successful'));
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const handleDestinationClick = async (destinationName) => {
    // Sauvegarder la destination choisie
    setDestination(destinationName);
    localStorage.setItem('triptease_destination', destinationName);
    navigate('/profile');
  };

  const handleUseLocation = () => {
    setLoading(true);
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        async (position) => {
          try {
            const { latitude, longitude } = position.coords;
            
            // Use reverse geocoding to get city name from coordinates
            // Using Nominatim (OpenStreetMap) API - free and no API key required
            const nominatimUrl = process.env.REACT_APP_NOMINATIM_URL || 'https://nominatim.openstreetmap.org';
            const response = await fetch(
              `${nominatimUrl}/reverse?format=json&lat=${latitude}&lon=${longitude}&accept-language=${i18n.language}`
            );
            
            const data = await response.json();
            
            if (data && data.address) {
              // Extract city and country from response
              const city = data.address.city || data.address.town || data.address.village || data.address.municipality;
              const country = data.address.country;
              
              if (city && country) {
                const detectedLocation = `${city}, ${country}`;
                setDestination(detectedLocation);
                
                // Save user's home country to localStorage for cost of living comparisons
                localStorage.setItem('user_home_country', country);
                console.log(`💾 User home country saved: ${country}`);
                
                toast.success(`📍 ${t('location_detected')}: ${detectedLocation}`);
              } else {
                // Fallback to display_name
                setDestination(data.display_name);
                toast.success(`📍 ${t('location_detected')}: ${data.display_name}`);
              }
            } else {
              throw new Error('Unable to detect city');
            }
          } catch (error) {
            console.error('Geolocation error:', error);
            toast.error(t('error_geolocation'));
          }
          setLoading(false);
        },
        (error) => {
          console.error('Geolocation permission error:', error);
          toast.error(t('error_geolocation'));
          setLoading(false);
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 0
        }
      );
    } else {
      toast.error(t('error_geolocation'));
      setLoading(false);
    }
  };

  const handleContinue = () => {
    if (!destination.trim()) {
      // Show destination guide popup instead of toast
      setShowDestinationGuidePopup(true);
      return;
    }
    localStorage.setItem('triptease_destination', destination);
    navigate('/profile');
  };

  const handlePremiumSubscribe = async (type) => {
    try {
      // Determine package type based on subscription type
      let packageType;
      if (type === 'monthly') {
        packageType = 'premium_monthly';
      } else if (type === 'yearly') {
        packageType = 'premium_yearly';
      } else if (type === 'ttt') {
        // If user clicks "Buy TTT Credits", open TTT shop instead
        setShowPremiumModal(false);
        setShowTTTShop(true);
        return;
      }
      
      // Create Stripe checkout session
      const checkoutResponse = await axios.post(`${API}/stripe/checkout`, {
        user_session: userSession,
        package_type: packageType,
        origin_url: window.location.origin
      });
      
      // Redirect to Stripe checkout
      window.location.href = checkoutResponse.data.checkout_url;
      
    } catch (error) {
      console.error('Error creating checkout session:', error);
      toast.error(t('subscription_error'));
    }
  };

  return (
    <div className="min-h-screen font-primary" style={{ backgroundColor: 'var(--background-primary)' }}>
      {/* SEO Head with multi-language hreflang support */}
      <SEOHead 
        title={t('app.name', 'Travel Trip N Tips')}
        description={t('home.title', 'Découvrez des expériences uniques adaptées à vos envies de voyage')}
        keywords="voyage, travel, trip, tips, destinations, activités, experiences"
        image="https://traveltripntips.com/og-image.jpg"
      />
      
      {/* Universal Header - SUPPRIMÉ SELON LES DEMANDES D'AMÉLIORATION */}
      {/* <UniversalHeader userSession={userSession} /> */}
      
      <div className="flex justify-between items-center p-4">
        <LanguageSelector />
        {!authLoading && (
          <div className="flex items-center gap-4">
            {user ? (
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-2">
                  {user.picture && (
                    <img src={user.picture} alt={user.name} className="w-8 h-8 rounded-full" />
                  )}
                  <span className="text-sm font-medium text-gray-700">{t('hello_user', { name: user.name })}</span>
                </div>
                <Button onClick={handleLogout} variant="outline" size="sm" className="btn-secondary">
                  {t('logout_button')}
                </Button>
              </div>
            ) : (
              <Button onClick={handleLogin} className="btn-cta">
                {t('login')}
              </Button>
            )}
          </div>
        )}
      </div>
      
      <div className="container mx-auto px-4 py-12">
        <div className="text-center mb-12 animate-slide-in">
          <TTTLogo />
          <p className="tagline max-w-2xl mx-auto">
            {t('home.title')}
          </p>
        </div>

        {/* 1️⃣ AdSense Block: Display Top Home - Bannière d'accueil */}
        <div className="max-w-4xl mx-auto mb-8">
          <AdSenseBlock
            blockId="display_top_home"
            blockName="Homepage Top Banner"
            slot="1506170319"
            format="auto"
            fullWidthResponsive={true}
            className="rounded-lg overflow-hidden shadow-sm"
          />
        </div>

        <div className="max-w-2xl mx-auto">
          <Card className="card-clean animate-fade-in">
            <CardHeader className="text-center pb-4">
              <CardTitle className="text-2xl font-semibold text-gray-900 flex items-center justify-center gap-3">
                <Compass className="h-6 w-6 text-blue-500" />
                {t('home.subtitle')}
              </CardTitle>
              <CardDescription className="text-gray-600">
                {t('home.search_placeholder')}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-4">
                <PlacesAutocomplete
                  value={destination}
                  onChange={setDestination}
                  onSelect={(suggestion) => {
                    console.log('Selected place:', suggestion);
                    setDestination(suggestion.description);
                  }}
                  placeholder={t('home.destination_example')}
                  className="input-clean text-lg py-6"
                />
                
                <Button
                  onClick={handleUseLocation}
                  disabled={loading}
                  className="w-full py-6 text-lg font-semibold bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white shadow-md hover:shadow-lg transition-all duration-200"
                  style={{
                    border: 'none'
                  }}
                >
                  <MapPin className="h-5 w-5 mr-2" />
                  {loading ? "📍 Détection..." : t('home.use_location')}
                </Button>
              </div>
              
              {/* Power Button - Style bouton d'alimentation */}
              <div className="flex justify-center mt-8 mb-4">
                <PowerButton onClick={handleContinue}>
                  {t('start_my_journey')}
                </PowerButton>
              </div>
            </CardContent>
          </Card>

          {/* Action Bar removed - using only bottom navigation */}

          {/* Dynamic inspiring destinations */}
          <div className="mt-16">
            <h2 className="text-2xl font-bold text-center mb-8 text-gray-900">
              {t('inspiring_destinations')}
            </h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {inspiringDestinations.map((dest, i) => (
                <div 
                  key={i} 
                  className="card-clean h-32 overflow-hidden cursor-pointer group"
                  onClick={() => handleDestinationClick(dest.destination_name)}
                >
                  <div className="relative h-full">
                    <img
                      src={dest.image_url}
                      alt={dest.destination_name}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                    <div className="absolute inset-0 bg-black bg-opacity-20 group-hover:bg-opacity-10 transition-colors duration-300"></div>
                    <div className="absolute bottom-0 left-0 right-0 p-3 bg-gradient-to-t from-black/70 to-transparent">
                      <p className="text-white text-sm font-semibold">{dest.destination_name}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
        {/* Fixed Monetization Buttons - REMOVED */}
      </div>
      
      {/* Optimized Premium Modal */}
      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Optimized TTT Shop Modal */}
<OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Editorial Section - SEO & AdSense Ready */}
      <EditorialSection />

      {/* EDITORIAL HOME BLOCK - AdSense Compliant */}
      <EditorialHomeBlock />

      {/* Community Block */}
      <CommunityBlock />

      {/* Global Footer - Legal Links */}
      <GlobalFooter />

      {/* New Bottom Navigation Bar */}
      <NavigationBar 
        userSession={userSession}
        userStatus={userStatus}
        onTTTShopClick={() => setShowTTTShop(true)}
        onPremiumClick={() => setShowPremiumModal(true)}
        onFeedbackClick={() => setShowFeedbackModal(true)}
        onSettingsClick={() => setShowSettingsModal(true)}
      />

      {/* Feedback Modal */}
      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />

      {/* Settings Modal */}
      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />

      {/* Destination Guide Popup */}
      {showDestinationGuidePopup && (
        <div 
          className="fixed inset-0 z-[100000] flex items-center justify-center p-4"
          style={{ backgroundColor: 'rgba(0, 0, 0, 0.75)' }}
          onClick={() => setShowDestinationGuidePopup(false)}
        >
          <div 
            className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 animate-fade-in"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header with icon */}
            <div className="text-center mb-4">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full mb-3">
                <MapPin className="h-8 w-8 text-green-600" />
              </div>
              <h3 className="text-2xl font-bold text-gray-900">
                {t('destination_guide.title')}
              </h3>
            </div>

            {/* Description */}
            <p className="text-gray-600 text-center mb-6">
              {t('destination_guide.description')}
            </p>

            {/* Steps */}
            <div className="space-y-3 mb-6">
              <div className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
                <div className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">
                  1
                </div>
                <p className="text-sm text-gray-700 flex-1">
                  {t('destination_guide.step1')}
                </p>
              </div>

              <div className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
                <div className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">
                  2
                </div>
                <p className="text-sm text-gray-700 flex-1">
                  {t('destination_guide.step2')}
                </p>
              </div>

              <div className="flex items-start gap-3 p-3 bg-green-50 rounded-lg">
                <div className="flex-shrink-0 w-6 h-6 bg-green-600 text-white rounded-full flex items-center justify-center text-sm font-bold">
                  3
                </div>
                <p className="text-sm text-gray-700 flex-1">
                  {t('destination_guide.step3')}
                </p>
              </div>
            </div>

            {/* Example */}
            <div className="bg-gray-50 rounded-lg p-3 mb-6">
              <p className="text-xs text-gray-500 mb-1 font-semibold">
                {t('destination_guide.example').split(':')[0]}:
              </p>
              <p className="text-sm text-gray-700">
                {t('destination_guide.example').split(':')[1]}
              </p>
            </div>

            {/* Action button */}
            <button
              onClick={() => setShowDestinationGuidePopup(false)}
              className="w-full bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white font-semibold py-3 px-6 rounded-xl transition-all duration-200 transform hover:scale-105 shadow-lg"
            >
              {t('destination_guide.got_it')}
            </button>
          </div>
        </div>
      )}

      {/* PWA Instructions Modal */}
      <PWAInstructionsModal 
        isOpen={showPWAInstructions}
        onClose={() => setShowPWAInstructions(false)}
      />

    </div>
  );
};

// Composant météo avancé avec graphiques
const AdvancedWeatherInfo = ({ weatherInfo, destination, localTime, t }) => {
  if (!weatherInfo) return null;

  const { current, forecast, climate_info } = weatherInfo;

  const getWeatherRecommendations = (current) => {
    const recommendations = [];
    if (current?.condition === 'rainy') {
      recommendations.push(`☔ ${t('indoor_activities')}`);
    }
    if (current?.condition === 'sunny') {
      recommendations.push(`☀️ ${t('light_clothing')}`);
    }
    if (current?.condition === 'cloudy') {
      recommendations.push(`⛅ ${t('city_monument_visits')}`);
    }
    if (current?.temperature && current.temperature > 25) {
      recommendations.push("🌡️ Pensez à vous hydrater et chercher l'ombre");
    }
    if (current?.temperature && current.temperature < 10) {
      recommendations.push(`🧥 ${t('warm_clothing')}`);
    }
    if (current?.wind_speed && current.wind_speed > 15) {
      recommendations.push(`💨 ${t('windproof_clothing')}`);
    }
    return recommendations;
  };

  const translateWeatherCondition = (condition) => {
    const conditions = {
      'rainy': t('rainy'),
      'sunny': t('sunny'), 
      'cloudy': t('cloudy'),
      'partly_cloudy': t('partly_cloudy')
    };
    return conditions[condition] || condition;
  };

  const translateForecastDay = (day) => {
    const days = {
      'Aujourd\'hui': t('today'),
      'Demain': t('tomorrow'),
      'Après-demain': t('day_after_tomorrow')
    };
    return days[day] || day;
  };

  return (
    <Card className="card-clean">
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          ☀️ {t('weather')} - {destination}
        </CardTitle>
        {localTime && (
          <div className="text-sm text-gray-600 flex items-center gap-2">
            <Clock className="h-4 w-4" />
            {t('local_time')} : {localTime.local_time} • {localTime.local_date}
          </div>
        )}
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {/* Météo actuelle */}
          {current && (
            <div className="text-center p-4 bg-gradient-to-r from-blue-50 to-blue-100 rounded-lg">
              <div className="text-4xl font-bold text-blue-600 mb-2">
                {current.temperature}°C
              </div>
              <p className="text-sm text-blue-800 capitalize mb-2">
                {translateWeatherCondition(current.condition) || 'N/A'}
              </p>
              <div className="grid grid-cols-2 gap-4 text-xs">
                <div>
                  <div className="text-blue-600">💧 {t('humidity')}</div>
                  <div className="font-medium">{current.humidity}%</div>
                </div>
                <div>
                  <div className="text-blue-600">💨 {t('wind')}</div>
                  <div className="font-medium">{current.wind_speed} km/h</div>
                </div>
              </div>
            </div>
          )}

          {/* Prévisions 3 jours */}
          {forecast && forecast.length > 0 && (
            <div>
              <h4 className="font-medium text-gray-800 mb-3">Prévisions</h4>
              <div className="grid grid-cols-3 gap-2">
                {forecast.map((day, i) => (
                  <div key={i} className="text-center p-3 bg-gray-50 rounded-lg">
                    <div className="text-xs font-medium text-gray-600 mb-1">{day.day}</div>
                    <div className="text-sm font-bold text-gray-800">{day.high}°</div>
                    <div className="text-xs text-gray-500">{day.low}°</div>
                    <div className="text-xs mt-1 capitalize">
                      {day.condition?.replace('_', ' ')}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Informations climatiques */}
          {climate_info && (
            <div>
              <h4 className="font-medium text-gray-800 mb-3">{t('annual_climate')}</h4>
              <div className="space-y-2 text-sm">
                {climate_info.best_months && (
                  <div className="flex justify-between">
                    <span className="text-gray-600">Meilleurs mois :</span>
                    <span className="font-medium text-green-600">{climate_info.best_months.join(', ')}</span>
                  </div>
                )}
                {climate_info.rainy_season && (
                  <div className="flex justify-between">
                    <span className="text-gray-600">Saison des pluies :</span>
                    <span className="font-medium text-blue-600">{climate_info.rainy_season.join(', ')}</span>
                  </div>
                )}
                {climate_info.average_temp_range && (
                  <div className="flex justify-between">
                    <span className="text-gray-600">Températures :</span>
                    <span className="font-medium">
                      {t('summer')} {climate_info.average_temp_range.summer} • {t('winter')} {climate_info.average_temp_range.winter}
                    </span>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Recommandations basées sur la météo */}
          <div className="p-3 bg-yellow-50 rounded-lg">
            <h4 className="font-medium text-yellow-800 mb-2">💡 {t('weather_recommendations')}</h4>
            <div className="text-sm text-yellow-700 space-y-1">
              {getWeatherRecommendations(current).map((rec, i) => (
                <div key={i}>{rec}</div>
              ))}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

const ProfilePage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const userSession = getUserSession();
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [showAdvancedSearch, setShowAdvancedSearch] = useState(false);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0, can_search: true, loading: true });
  const [premiumFilters, setPremiumFilters] = useState({
    premium_categories: [],
    premium_subcategories: [],
    show_only_off_beaten_path: false
  });

  // Load user status for Premium features
  useEffect(() => {
    const loadUserStatus = async () => {
      if (!userSession) return;
      
      try {
        const response = await axios.get(`${API}/credits/balance/${userSession}`);
        setUserStatus({
          is_premium: response.data.is_premium,
          ttt_balance: response.data.ttt_balance,
          can_search: response.data.can_search,
          loading: false
        });
      } catch (error) {
        console.error('Error loading user status:', error);
        setUserStatus({ is_premium: false, ttt_balance: 0, can_search: false, loading: false });
      }
    };

    loadUserStatus();
  }, [userSession]);

  const [profile, setProfile] = useState({
    travelers_count: 2,
    has_children: false,
    interests: [],
    transport_mode: "walking",
    language: 'fr', // Sera mis à jour par useEffect avec i18n.language
    // Premium features
    premium_categories: [],
    premium_subcategories: [],
    show_only_off_beaten_path: false
  });
  
  const [showSimpleFilter, setShowSimpleFilter] = useState(false);
  const [showSimpleFilterModal, setShowSimpleFilterModal] = useState(false);
  
  // Note: SimpleFilterModal no longer opens automatically when TTT = 0
  // User can manually choose to open it by clicking the "Simple Filter" button

  const detailedInterestOptions = [
    { 
      id: 'culture', 
      label: t('culture_heritage'), 
      icon: '🏛️', 
      className: 'interest-culture',
      subcategories: [
        'Musées & expositions', 'Monuments historiques', 'Architecture', 'Art & design',
        'Histoire locale', 'Religion & spiritualité', 'Culture geek / pop culture'
      ]
    },
    { 
      id: 'gastronomie', 
      label: t('gastronomy_drinks'), 
      icon: '🍴', 
      className: 'interest-gastronomie',
      subcategories: [
        'Restaurants locaux', 'Street food', 'Vins & vignobles', 'Bières artisanales',
        'Cours de cuisine locale', 'Marchés traditionnels'
      ]
    },
    { 
      id: 'nature', 
      label: t('premium.nature_outdoors'), 
      icon: '🌿', 
      className: 'interest-nature',
      subcategories: [
        'Randonnée / trekking', 'Parcs naturels', 'Plages', 'Montagnes & ski',
        'Observation de la faune', 'Jardins & botanique', 'Écotourisme'
      ]
    },
    { 
      id: 'sport', 
      label: t('premium.sports_adventure'), 
      icon: '🏋️‍♂️', 
      className: 'interest-sport',
      subcategories: [
        'Vélo / VTT', 'Surf / sports nautiques', 'Plongée / snorkeling', 'Escalade',
        'Ski / snowboard', 'Kayak / rafting', 'Parapente / activités aériennes', 'Jogging urbain'
      ]
    },
    { 
      id: 'détente', 
      label: t('premium.relaxation_wellness'), 
      icon: '😌', 
      className: 'interest-détente',
      subcategories: [
        'Spa & thermes', 'Yoga & méditation', 'Retraites bien-être',
        'Croisières fluviales', 'Plages privées / détente bord de mer'
      ]
    },
    { 
      id: 'vie nocturne', 
      label: t('premium.nightlife_entertainment'), 
      icon: '🌙', 
      className: 'interest-vie-nocturne',
      subcategories: [
        'Bars & pubs', 'Clubs & discothèques', 'Concerts & festivals',
        'Théâtre & spectacles', 'Casinos'
      ]
    },
    { 
      id: 'famille', 
      label: t('premium.family_children'), 
      icon: '👨‍👩‍👧', 
      className: 'interest-famille',
      subcategories: [
        'Zoos & aquariums', 'Parcs d\'attractions', 'Ateliers créatifs pour enfants',
        'Espaces de jeux & activités éducatives'
      ]
    },
    { 
      id: 'shopping', 
      label: t('premium.shopping_lifestyle'), 
      icon: '💸', 
      className: 'interest-shopping',
      subcategories: [
        'Boutiques locales', 'Centres commerciaux', 'Artisanat & souvenirs',
        'Luxe & mode'
      ]
    },
    { 
      id: 'expériences locales', 
      label: t('premium.local_immersive'), 
      icon: '🚜', 
      className: 'interest-experiences',
      subcategories: [
        'Villages traditionnels', 'Visites guidées par habitants', 
        'Cours (langue, artisanat, danse)', 'Volontariat & tourisme solidaire'
      ]
    },
    { 
      id: 'digital nomads', 
      label: t('premium.new_traveler_profiles'), 
      icon: '🧑‍💻', 
      className: 'interest-digital',
      subcategories: [
        'Digital nomads (coworking, cafés)', 'Expériences durables / responsables',
        'Voyages photographiques', 'Road trips (voiture, van, moto)'
      ]
    }
  ];

  useEffect(() => {
    // Handle authentication redirect
    const handleAuthRedirect = async () => {
      const hash = window.location.hash;
      if (hash && hash.includes('session_id=')) {
        const urlParams = new URLSearchParams(hash.substring(1));
        const sessionId = urlParams.get('session_id');
        
        if (sessionId) {
          try {
            await axios.post(`${API}/auth/login?session_id=${sessionId}`);
            toast.success(t('login_successful'));
            // Clear the hash from URL
            window.history.replaceState(null, null, window.location.pathname);
          } catch (error) {
            console.error('Authentication error:', error);
            toast.error(t('connection_error'));
          }
        }
      }
    };

    handleAuthRedirect();
    setProfile(prev => ({ ...prev, language: i18n.language }));
    
    // Mettre à jour l'attribut lang du HTML au chargement et à chaque changement
    document.documentElement.setAttribute('lang', i18n.language);
    
    // Load extra information about destination
    const destination = localStorage.getItem('triptease_destination');
  }, [i18n.language]);

  const handleInterestToggle = (interestId) => {
    setProfile(prev => ({
      ...prev,
      interests: prev.interests.includes(interestId)
        ? prev.interests.filter(id => id !== interestId)
        : [...prev.interests, interestId]
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault(); // Prevent default form submission
    console.log('Submit clicked, profile:', profile);
    
    if (profile.interests.length === 0) {
      console.log('No interests selected');
      toast.error(t('error_interests'));
      return;
    }
    
    console.log('Saving profile and navigating...');
    
    // Include premium filters in profile
    const finalProfile = {
      ...profile,
      ...premiumFilters
    };
    
    localStorage.setItem('triptease_profile', JSON.stringify(finalProfile));
    
    // Force cache refresh to trigger Loading Intelligence (same as simple search)
    localStorage.setItem('force_loading_intelligence', 'true');
    
    // Navigate to results page
    navigate('/results');
  };

  // Handle premium filters change
  const handlePremiumFiltersChange = (filters) => {
    console.log('🔧 Handling premium filters change:', filters);
    setPremiumFilters(filters);
    
    const updatedProfile = {
      ...profile,
      ...filters
    };
    
    setProfile(updatedProfile);
    
    // Sauvegarder immédiatement le profil avec les filtres Premium
    console.log('💾 Saving profile with Premium filters:', updatedProfile);
    localStorage.setItem('triptease_profile', JSON.stringify(updatedProfile));
  };

  const handlePremiumSubscribe = async (type) => {
    try {
      // Determine package type based on subscription type
      let packageType;
      if (type === 'monthly') {
        packageType = 'premium_monthly';
      } else if (type === 'yearly') {
        packageType = 'premium_yearly';
      } else if (type === 'ttt') {
        // If user clicks "Buy TTT Credits", open TTT shop instead
        setShowPremiumModal(false);
        setShowTTTShop(true);
        return;
      }
      
      // Create Stripe checkout session
      const checkoutResponse = await axios.post(`${API}/stripe/checkout`, {
        user_session: userSession,
        package_type: packageType,
        origin_url: window.location.origin
      });
      
      // Redirect to Stripe checkout
      window.location.href = checkoutResponse.data.checkout_url;
      
    } catch (error) {
      console.error('Error creating checkout session:', error);
      toast.error(t('subscription_error'));
    }
  };

  const handlePremiumFilterUsage = async () => {
    // If user is Premium, no TTT deduction needed
    if (userStatus.is_premium) {
      return { success: true, message: t('premium_unlimited_access') };
    }

    // If user has TTT, deduct 1 credit
    if (userStatus.ttt_balance > 0) {
      try {
        const response = await axios.post(`${API}/api/credits/deduct`, {
          user_session: userSession,
          amount: 1
        });

        if (response.data.success) {
          const newBalance = userStatus.ttt_balance - 1;
          setUserStatus({
            ...userStatus,
            ttt_balance: newBalance
          });

          return {
            success: true,
            message: t('ttt_used_remaining', { count: newBalance })
          };
        }
      } catch (error) {
        console.error('Error deducting TTT:', error);
      }
    }

    return {
      success: false,
      message: t('no_ttt_available')
    };
  };

  const destination = localStorage.getItem('triptease_destination');

  return (
    <div className="min-h-screen font-primary" style={{ backgroundColor: 'var(--background-primary)' }}>
      {/* SEO - noindex for app pages */}
      <SEOHead 
        title="Profil"
        description="Personnalisez votre expérience de voyage"
        noindex={true}
      />
      {/* AdMob Mobile Top - Removed */}
      
      {/* BackButton supprimé - redondant avec barre navigation du bas */}
      {/* <BackButton onClick={() => navigate('/')} /> */}
      <LanguageSelector />
      
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-8 animate-slide-in">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">{t('tell_about_you')}</h1>
            <p className="text-gray-600">{t('personalize_experience')}</p>
            {destination && (
              <div className="mt-4 inline-flex items-center gap-2 bg-blue-50 text-blue-700 px-4 py-2 rounded-full">
                <MapPin className="h-4 w-4" />
                Destination: {destination}
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Main profile form */}
            <div className="lg:col-span-2">
              <Card className="card-clean animate-fade-in">
                <CardContent className="p-8">
                  <form onSubmit={handleSubmit} className="space-y-8">
                    {/* Travelers Count avec icônes */}
                    <div>
                      <h3 className="text-lg font-semibold mb-4 flex items-center gap-2 text-gray-900">
                        <Users className="h-5 w-5 text-blue-500" />
                        {t('travel_type')}
                      </h3>
                      <div className="traveler-icons-grid">
                        {[
                          { count: 1, icon: '👤', label: t('solo'), className: 'traveler-solo' },
                          { count: 2, icon: '❤️', label: t('couple'), className: 'traveler-couple' },
                          { count: 3, icon: '👨‍👩‍👧', label: t('family'), className: 'traveler-family' },
                          { count: 4, icon: '👥', label: t('group'), className: 'traveler-group' }
                        ].map((traveler) => (
                          <Button
                            key={traveler.count}
                            type="button"
                            variant={profile.travelers_count === traveler.count ? "default" : "outline"}
                            onClick={() => setProfile(prev => ({ ...prev, travelers_count: traveler.count }))}
                            className={`
                              ${traveler.className} 
                              ${profile.travelers_count === traveler.count ? 'selected' : ''}
                            `}
                          >
                            <div className="traveler-icon">
                              {traveler.icon}
                            </div>
                            <span className="text-sm font-medium">{traveler.label}</span>
                            <span className="text-xs text-gray-500 mt-1">{traveler.count}+</span>
                          </Button>
                        ))}
                      </div>
                    </div>

                    {/* Children */}
                    <div>
                      <h3 className="text-lg font-semibold mb-4 flex items-center gap-2 text-gray-900">
                        <Baby className="h-5 w-5 text-blue-500" />
                        {t('travel_with_children')}
                      </h3>
                      <div className="grid grid-cols-2 gap-3">
                        <Button
                          type="button"
                          variant={profile.has_children ? "default" : "outline"}
                          onClick={() => setProfile(prev => ({ ...prev, has_children: true }))}
                          className={`py-4 ${profile.has_children ? 'btn-cta' : 'btn-secondary'}`}
                        >
                          {t('yes')}
                        </Button>
                        <Button
                          type="button"
                          variant={!profile.has_children ? "default" : "outline"}
                          onClick={() => setProfile(prev => ({ ...prev, has_children: false }))}
                          className={`py-4 ${!profile.has_children ? 'btn-cta' : 'btn-secondary'}`}
                        >
                          {t('no')}
                        </Button>
                      </div>
                    </div>

                    {/* Transport Mode */}
                    <div>
                      <h3 className="text-lg font-semibold mb-4 flex items-center gap-2 text-gray-900">
                        <Car className="h-5 w-5 text-blue-500" />
                        {t('preferred_transport')}
                      </h3>
                      <TransportModeSelector 
                        selectedMode={profile.transport_mode}
                        onModeChange={(mode) => setProfile(prev => ({ ...prev, transport_mode: mode }))}
                        t={t}
                      />
                    </div>

                    {/* Interests avec catégories détaillées */}
                    <div>
                      <h3 className="text-lg font-semibold mb-4 flex items-center gap-2 text-gray-900">
                        <Star className="h-5 w-5 text-blue-500" />
                        {t('interests')}
                      </h3>
                      
                      {/* Filter Selection Component - Choose between Simple and Premium */}
                      <FilterSelectionComponent 
                        userSession={userSession}
                        onSimpleFilterSelect={() => {
                          // Open simple filter modal
                          setShowSimpleFilterModal(true);
                        }}
                        onPremiumFilterSelect={() => {
                          // Check if user can use premium
                          if (userStatus.is_premium || userStatus.ttt_balance > 0) {
                            setShowAdvancedSearch(true);
                          } else {
                            // Show choice modal
                            toast.info(t('no_ttt_credits_message'));
                          }
                        }}
                        onOpenTTTShop={() => setShowTTTShop(true)}
                        onOpenPremiumModal={() => setShowPremiumModal(true)}
                      />

                      {/* Interests and filters now managed by modals - no redundant UI below */}
                    </div>
                  </form>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>

      {/* Fixed Monetization Buttons - REMOVED (replaced by Action Bar and Mobile Nav) */}

      {/* Optimized Premium Modal */}
      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Optimized TTT Shop Modal */}
<OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Simple Filter Modal */}
      <SimpleFilterModal
        isVisible={showSimpleFilterModal}
        onClose={() => setShowSimpleFilterModal(false)}
        onSubmit={() => {
          // Launch simple search with selected interests
          if (profile.interests.length === 0) {
            toast.error(t('error_interests'));
            return;
          }
          
          // Get destination from localStorage
          const destination = localStorage.getItem('triptease_destination');
          if (!destination) {
            toast.error(t('please_select_destination'));
            return;
          }
          
          // Save profile with simple search parameters
          console.log('🔍 SIMPLE FILTER: Current profile state:', profile);
          console.log('🔍 SIMPLE FILTER: profile.interests:', profile.interests);
          console.log('🔍 SIMPLE FILTER: profile.travelers_count:', profile.travelers_count);
          
          const finalProfile = {
            ...profile,
            transport_mode: profile.transport_mode || 'walking',
            travelers_count: profile.travelers_count || 2,
            has_children: profile.has_children || false,
            // Clear premium filters for simple search
            premium_categories: [],
            premium_subcategories: [],
            show_only_off_beaten_path: false
          };
          
          console.log('🔍 SIMPLE FILTER: Final profile to save:', finalProfile);
          console.log('🔍 SIMPLE FILTER: JSON stringified:', JSON.stringify(finalProfile));
          
          localStorage.setItem('triptease_profile', JSON.stringify(finalProfile));
          
          // Verify it was saved
          const savedProfile = localStorage.getItem('triptease_profile');
          console.log('✅ SIMPLE FILTER: Profile saved to localStorage:', savedProfile);
          
          // CRITICAL: Set search_type to "simple" for FREE search
          localStorage.setItem('search_type', 'simple');
          console.log('🆓 SIMPLE FILTER: Set search_type to SIMPLE (FREE)');
          
          // Signal pour déclencher auto-génération
          localStorage.setItem('auto_start_generation', 'true');
          localStorage.setItem('force_loading_intelligence', 'true');
          
          // CRITICAL: Set loading state to persist across navigation
          localStorage.setItem('should_show_loading', 'true');
          console.log('🎬 SIMPLE FILTER: Set flags for auto-generation with video');
          console.log('🎬 SIMPLE FILTER: Profile saved:', finalProfile);
          
          // Fermer modal et naviguer vers home
          setShowSimpleFilterModal(false);
          
          // Navigate vers home qui va trigger la génération
          console.log('🚀 SIMPLE FILTER: Navigating to trigger generation...');
          console.log('🚀 SIMPLE FILTER: navigate function available:', typeof navigate);
          console.log('🚀 SIMPLE FILTER: About to call navigate("/")...');
          
          try {
            navigate('/');
            console.log('✅ SIMPLE FILTER: navigate("/") called successfully');
          } catch (error) {
            console.error('❌ SIMPLE FILTER: navigate("/") failed with error:', error);
          }
        }}
        interests={profile.interests}
        onInterestsChange={(newInterests) => setProfile({ ...profile, interests: newInterests })}
        detailedInterestOptions={detailedInterestOptions}
      />

      {/* Premium Advanced Search Modal */}
      <PremiumAdvancedSearch
        isVisible={showAdvancedSearch}
        onClose={() => setShowAdvancedSearch(false)}
        onFiltersChange={handlePremiumFiltersChange}
        userProfile={profile}
        isAuthenticated={true}
      />

      {/* Optimized Premium Modal */}
      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Optimized TTT Shop Modal */}
      <OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />
      
      {/* 3️⃣ AdSense Block: Multiplex Footer */}
      <div className="mt-16 mb-8">
        <AdSenseBlock
          blockId="multiplex_footer"
          blockName="Homepage Multiplex Footer"
          slot="2899143034"
          format="autorelaxed"
          fullWidthResponsive={false}
          className="max-w-6xl mx-auto"
        />
      </div>
      

      {/* Global Footer - Legal Links */}
      <GlobalFooter />

      {/* Navigation Bar */}
      <NavigationBar 
        userSession={userSession}
        userStatus={userStatus}
        onTTTShopClick={() => setShowTTTShop(true)}
        onPremiumClick={() => setShowPremiumModal(true)}
        onFeedbackClick={() => setShowFeedbackModal(true)}
        onSettingsClick={() => setShowSettingsModal(true)}
      />
      {/* Feedback Modal */}
      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />

      {/* Settings Modal */}
      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />

    </div>
  );
};

const ResultsPage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const userSession = getUserSession();
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0, loading: true });
  
  // 💾 SMART LOADING STATE: Check cache BEFORE deciding initial loading state
  // 🔙 DÉTECTION BOUTON RETOUR : Via React Router state (évite problèmes avec StrictMode)
  const cachedActivitiesExist = localStorage.getItem('cached_activities');
  const cacheTimestamp = localStorage.getItem('cache_timestamp');
  const cacheAge = cacheTimestamp ? Date.now() - parseInt(cacheTimestamp) : Infinity;
  const cacheValid = cacheAge < 30 * 60 * 1000; // 30 minutes
  const isReturningFromDetail = location.state?.fromDetail === true;
  const skipLoading = location.state?.skipLoading === true;
  
  // 🔧 FIX: Ne PAS afficher loading si retour arrière avec cache valide
  const isExplicitBackNavigation = (isReturningFromDetail && skipLoading && cachedActivitiesExist && cacheValid);
  
  // Si retour arrière explicite avec cache valide → PAS de loading
  // Sinon → Afficher loading screen
  const initialLoadingState = !isExplicitBackNavigation;
  
  const [loading, setLoading] = useState(initialLoadingState);
  
  console.log('🎬 [ResultsPage Init] Loading state:', {
    fromDetail: isReturningFromDetail,
    skipLoading: skipLoading,
    isExplicitBackNav: isExplicitBackNavigation,
    initialLoading: initialLoadingState,
    decision: initialLoadingState ? 'SHOW LOADING' : 'USE CACHE'
  });
  
  // Log décision finale
  if (isExplicitBackNavigation) {
    console.log('🔙 Navigation retour détectée → Utilise cache, pas de loading');
  } else {
    console.log('✨ Nouvelle recherche → Affiche LoadingScreen, génère nouvelles activités');
  }
  
  const [loadingProgress, setLoadingProgress] = useState(0);
  const [loadingMessage, setLoadingMessage] = useState('');
  const [loadingKey, setLoadingKey] = useState(0); // Counter to force remount of ImmersiveLoadingScreen
  const hasProcessedInitialLoad = useRef(false); // Track if we've already processed force_loading_intelligence
  const activities = useRef([]);
  const [displayedActivities, setDisplayedActivities] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [mapCenter, setMapCenter] = useState([48.8566, 2.3522]);
  const [aiRecommendations, setAiRecommendations] = useState([]);
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [isPremium, setIsPremium] = useState(false);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);

  useEffect(() => {
    // 🔙 CHECK BACK NAVIGATION: Utiliser React Router state ET sessionStorage
    const isReturningFromDetail = location.state?.fromDetail === true;
    const skipLoading = location.state?.skipLoading === true;
    
    // 🆕 AMÉLIORATION : Marquer qu'on vient de la page de détail avec sessionStorage
    // (pour détecter le bouton retour NATIF du navigateur)
    const wasOnDetailPage = sessionStorage.getItem('was_on_detail_page') === 'true';
    sessionStorage.removeItem('was_on_detail_page'); // Nettoyer après lecture
    
    console.log('🔍 [ResultsPage useEffect] Navigation state:', {
      fromDetail: isReturningFromDetail,
      skipLoading: skipLoading,
      wasOnDetailPage: wasOnDetailPage,
      locationState: location.state
    });
    
    // Détecter le retour arrière : soit via Router state, soit via sessionStorage
    const isBackNavigation = (isReturningFromDetail && skipLoading) || wasOnDetailPage;
    
    if (isBackNavigation) {
      console.log('🔙 Retour depuis page détail détecté → Restauration cache immédiate');
      
      // Restaurer les activités depuis le cache
      const cachedActivities = localStorage.getItem('cached_activities');
      const cacheTimestamp = localStorage.getItem('cache_timestamp');
      const cacheAge = cacheTimestamp ? Date.now() - parseInt(cacheTimestamp) : Infinity;
      const cacheValid = cacheAge < 30 * 60 * 1000; // 30 minutes
      
      console.log('📦 Cache validation:', {
        exists: !!cachedActivities,
        age: Math.round(cacheAge / 60000) + ' minutes',
        valid: cacheValid
      });
      
      if (cachedActivities && cacheValid) {
        try {
          const parsed = JSON.parse(cachedActivities);
          activities.current = parsed;
          setDisplayedActivities(parsed);
          setLoading(false);
          console.log('✅ Cache restauré:', parsed.length, 'activités');
          
          // Charger SEULEMENT les données utilisateur (pas les activités)
          loadFavorites();
          loadAiRecommendations();
          checkPremiumStatus();
          if (userSession) {
            loadUserStatus();
          }
          
          console.log('🛑 EARLY RETURN - No API call will be made');
          return; // STOP ICI - Ne PAS appeler loadActivities()
        } catch (e) {
          console.error('❌ Erreur parsing cache:', e);
          // Si le cache est corrompu, continuer normalement
        }
      } else {
        console.log('⚠️ Cache invalide ou expiré, génération normale');
      }
    }
    
    // Check if we need to auto-start generation (coming from Simple Filter)
    const forceLoading = localStorage.getItem('force_loading_intelligence');
    const forceRefresh = location.state?.forceRefresh || false;
    
    console.log('🔄 ResultsPage mounted');
    console.log('🎬 force_loading_intelligence flag:', forceLoading);
    console.log('🔄 forceRefresh from navigation:', forceRefresh);
    
    // Si le flag force_loading_intelligence existe, utiliser la vidéo
    if (forceLoading === 'true') {
      console.log('🚀 ResultsPage: Auto-starting generation WITH video');
      localStorage.removeItem('force_loading_intelligence');
      loadActivities(true, true); // forceRefresh=true, forceLoadingIntelligence=true
    } else {
      // Génération normale AVEC vérification du cache intégrée dans loadActivities
      console.log('🔄 ResultsPage: Normal loading (cache checked inside loadActivities)');
      loadActivities(forceRefresh); // ← Le cache est vérifié DANS cette fonction
    }
    
    loadFavorites();
    loadAiRecommendations();
    checkPremiumStatus();
    if (userSession) {
      loadUserStatus();
    }
  }, []);

  const checkPremiumStatus = async () => {
    try {
      const response = await axios.get(`${API}/premium/status/${userSession}`);
      setIsPremium(response.data.is_premium || false);
    } catch (error) {
      console.error('Error checking premium status:', error);
      setIsPremium(false);
    }
  };

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        is_premium: response.data.is_premium,
        ttt_balance: response.data.ttt_balance,
        loading: false
      });
    } catch (error) {
      console.error('Error loading user status:', error);
      setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
    }
  };

  const loadActivities = async (forceRefresh = false, forceLoadingIntelligence = false) => {
    const destination = localStorage.getItem('triptease_destination');
    const profileStr = localStorage.getItem('triptease_profile');
    
    // forceLoadingIntelligence is now passed as parameter to avoid race condition
    // Keep a reference for the finally block
    const shouldShowVideo = forceLoadingIntelligence;
    
    console.log('🔍 ResultsPage - Loading activities...');
    console.log('📍 Destination from localStorage:', destination);
    console.log('👤 Profile from localStorage:', profileStr);
    console.log('🔄 Force refresh:', forceRefresh);
    console.log('🎬 Force Loading Intelligence:', forceLoadingIntelligence);
    
    if (!destination || !profileStr) {
      console.warn('⚠️ Missing destination or profile, redirecting to home');
      console.warn('❌ Destination:', destination);
      console.warn('❌ Profile:', profileStr);
      navigate('/');
      return;
    }

    // Si Loading Intelligence est demandé, ignorer le cache pour montrer la vidéo
    if (forceLoadingIntelligence) {
      console.log('🎬 Loading Intelligence requested - skipping cache');
      // Flag already removed in useEffect before calling this function
      forceRefresh = true; // Force refresh to skip cache
    }

    // 💾 CHECK CACHE: Si des activités sont en cache et qu'on ne force pas le refresh
    if (!forceRefresh) {
      const cachedActivities = localStorage.getItem('cached_activities');
      const cacheTimestamp = localStorage.getItem('cache_timestamp');
      const cacheDestination = localStorage.getItem('cache_destination');
      const cacheLanguage = localStorage.getItem('cache_language'); // Ajouter la langue au cache
      const cacheProfile = localStorage.getItem('cache_profile'); // NOUVEAU : Ajouter le profil au cache
      
      // Vérifier si le cache est valide (même destination, même langue, même profil et moins de 30 minutes)
      const cacheAge = cacheTimestamp ? Date.now() - parseInt(cacheTimestamp) : Infinity;
      const profileChanged = cacheProfile !== profileStr; // Détecter changement de profil/filtres
      
      const cacheValid = cachedActivities && 
                        cacheDestination === destination && 
                        cacheLanguage === i18n.language && // Vérifier la langue
                        !profileChanged && // NOUVEAU : Vérifier que le profil n'a pas changé
                        cacheAge < 30 * 60 * 1000; // 30 minutes
      
      if (cacheValid) {
        console.log(`✅ CACHE HIT: Loading activities from cache (age: ${Math.round(cacheAge / 60000)} minutes, language: ${i18n.language})`);
        try {
          const activitiesData = JSON.parse(cachedActivities);
          activities.current = activitiesData;
          setDisplayedActivities(activitiesData);
          
          // Update map center with cached activities coordinates
          if (activitiesData.length > 0 && activitiesData[0].coordinates) {
            setMapCenter(activitiesData[0].coordinates);
            console.log('🗺️ Map center updated from cache:', activitiesData[0].coordinates);
          }
          
          setLoading(false);
          console.log('📦 Loaded', activitiesData.length, 'activities from cache');
          return;
        } catch (error) {
          console.error('❌ Error parsing cached activities:', error);
          // Continue to fetch fresh data if cache is corrupted
        }
      } else {
        if (profileChanged) {
          console.log(`🔄 PROFILE CHANGED: Fetching fresh activities (filters changed)`);
        } else {
          console.log(`⚠️ CACHE MISS or EXPIRED: Fetching fresh activities (current language: ${i18n.language}, cached language: ${cacheLanguage})`);
        }
      }
    } else {
      console.log('🔄 FORCE REFRESH: Ignoring cache');
    }

    try {
      const profile = JSON.parse(profileStr);
      profile.user_session = userSession || 'anonymous';
      
      console.log('🎯 Final profile for API call:', profile);
      console.log('🔥 Premium filters in profile:', {
        premium_categories: profile.premium_categories,
        premium_subcategories: profile.premium_subcategories, 
        show_only_off_beaten_path: profile.show_only_off_beaten_path
      });
      
      // 🚀 OPTIMISATION UX : Loading progressif avec messages
      setLoading(true);
      setLoadingKey(prev => prev + 1); // Force remount of ImmersiveLoadingScreen
      setLoadingProgress(10);
      setLoadingMessage(`🧠 ${t('generating_personalized_activities')}`);
      
      console.log('🚀 PERFORMANCE: Starting optimized activity generation');
      console.log('Destination:', destination);
      
      const startTime = Date.now();
      
      // Simuler le progrès pendant la génération LLM
      const progressInterval = setInterval(() => {
        setLoadingProgress(prev => {
          if (prev < 60) return prev + 5;
          return prev;
        });
      }, 300);
      
      // Get search type from localStorage (default to "simple")
      const searchType = localStorage.getItem('search_type') || 'simple';
      
      // 🚀 USE STREAMING API for better UX
      const USE_STREAMING = false; // Désactivé temporairement pour debugger loading screen
      
      if (USE_STREAMING) {
        // STREAMING VERSION - Activities arrive progressively
        const activitiesData = [];
        let streamComplete = false;
        
        try {
          const response = await fetch(`${API}/generate-activities-stream`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              destination,
              search_type: searchType,
              profile: {
                ...profile,
                language: i18n.language,
                force_fresh: true,
                timestamp: Date.now(),
                // Valeurs par défaut pour champs obligatoires
                travelers_count: profile.travelers_count || 2,
                has_children: profile.has_children || false,
                interests: profile.interests || profile.activities || ['culture']
              }
            })
          });
          
          if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
          }
          
          const reader = response.body.getReader();
          const decoder = new TextDecoder();
          let buffer = '';
          
          while (true) {
            const { done, value } = await reader.read();
            
            if (done) {
              streamComplete = true;
              break;
            }
            
            // Decode chunk and add to buffer
            buffer += decoder.decode(value, { stream: true });
            
            // Process complete lines (NDJSON format)
            const lines = buffer.split('\n');
            buffer = lines.pop() || ''; // Keep incomplete line in buffer
            
            for (const line of lines) {
              if (!line.trim()) continue;
              
              try {
                const data = JSON.parse(line);
                
                if (data.type === 'status') {
                  // Update progress
                  setLoadingProgress(data.progress);
                  setLoadingMessage(data.message);
                  console.log(`📊 ${data.message} (${data.progress}%)`);
                  
                } else if (data.type === 'activity') {
                  // New activity received - display immediately!
                  activitiesData.push(data.activity);
                  console.log(`✅ Received activity ${data.index + 1}: ${data.activity.title}`);
                  
                  // Update displayed activities in real-time
                  activities.current = [...activitiesData];
                  setDisplayedActivities([...activitiesData]);
                  
                  // Update map center with first activity
                  if (activitiesData.length === 1 && data.activity.coordinates) {
                    setMapCenter(data.activity.coordinates);
                  }
                  
                  // Update progress
                  setLoadingProgress(data.progress);
                  
                } else if (data.type === 'complete') {
                  // Stream complete
                  console.log(`🎉 ${data.message} - Total: ${data.total_activities} activities`);
                  setLoadingProgress(100);
                  setLoadingMessage(data.message);
                  streamComplete = true;
                  
                } else if (data.type === 'error') {
                  // Handle errors
                  console.error('❌ Stream error:', data);
                  
                  if (data.error === 'insufficient_ttt') {
                    toast.error(`${t('insufficient_ttt')} - ${t('ttt_needed', { count: data.ttt_needed })}`);
                    setTimeout(() => {
                      setShowPremiumModal(true);
                    }, 1000);
                  } else {
                    toast.error(data.message || 'Erreur lors de la génération');
                  }
                  break;
                }
                
              } catch (parseError) {
                console.error('❌ Error parsing stream line:', parseError, line);
              }
            }
          }
          
          clearInterval(progressInterval);
          
          const endTime = Date.now();
          const totalTime = (endTime - startTime) / 1000;
          
          console.log(`⚡ STREAMING PERFORMANCE: ${activitiesData.length} activities streamed in ${totalTime.toFixed(2)}s`);
          
          // 💾 CACHE: Save activities
          try {
            localStorage.setItem('cached_activities', JSON.stringify(activitiesData));
            localStorage.setItem('cache_timestamp', Date.now().toString());
            localStorage.setItem('cache_destination', destination);
            localStorage.setItem('cache_language', i18n.language);
            localStorage.setItem('cache_profile', profileStr);
            console.log(`💾 Activities cached successfully (${activitiesData.length} activities)`);
          } catch (error) {
            console.error('❌ Error caching activities:', error);
          }
          
          // Success message
          if (streamComplete && activitiesData.length > 0) {
            toast.success(`🎉 ${activitiesData.length} activités générées en ${totalTime.toFixed(1)}s !`);
          }
          
        } catch (streamError) {
          console.error('❌ Streaming error:', streamError);
          clearInterval(progressInterval);
          throw streamError;
        }
        
      } else {
        // FALLBACK: Original non-streaming version
        const response = await axios.post(`${API}/generate-activities`, {
          destination,
          search_type: searchType,
          profile: {
            ...profile,
            language: i18n.language,
            force_fresh: true,
            timestamp: Date.now(),
            // Valeurs par défaut pour champs obligatoires
            travelers_count: profile.travelers_count || 2,
            has_children: profile.has_children || false,
            interests: profile.interests || profile.activities || ['culture']
          }
        });
        
        clearInterval(progressInterval);
        setLoadingProgress(80);
        setLoadingMessage('🖼️ Optimisation des images...');
        
        const activitiesData = response.data.activities || [];
        const endTime = Date.now();
        const totalTime = (endTime - startTime) / 1000;
        
        console.log(`⚡ PERFORMANCE: Activities generated in ${totalTime.toFixed(2)}s`);
        console.log('✅ Activities loaded:', activitiesData.length, 'activities');
        
        setLoadingProgress(100);
        setLoadingMessage(`✅ ${t('activities_ready')}`);
        
        // Display activities progressively
        activities.current = activitiesData;
        
        for (let i = 0; i <= activitiesData.length; i++) {
          setTimeout(() => {
            setDisplayedActivities(activitiesData.slice(0, i));
          }, i * 100);
        }
        
        if (activitiesData.length > 0 && activitiesData[0].coordinates) {
          setMapCenter(activitiesData[0].coordinates);
        }
        
        // Cache activities
        try {
          localStorage.setItem('cached_activities', JSON.stringify(activitiesData));
          localStorage.setItem('cache_timestamp', Date.now().toString());
          localStorage.setItem('cache_destination', destination);
          localStorage.setItem('cache_language', i18n.language);
          localStorage.setItem('cache_profile', profileStr);
          console.log(`💾 Activities cached successfully (language: ${i18n.language})`);
        } catch (error) {
          console.error('❌ Error caching activities:', error);
        }
        
        // Success message
        setTimeout(() => {
          toast.success(`🎉 ${activitiesData.length} activités générées en ${totalTime.toFixed(1)}s !`);
        }, activitiesData.length * 100 + 500);
      }
      
    } catch (error) {
      console.error('❌ Error loading optimized activities:', error);
      setLoadingMessage('❌ Erreur lors de la génération');
      
      // Handle insufficient TTT error
      if (error.response && error.response.status === 402) {
        const errorData = error.response.data;
        toast.error(`${t('insufficient_ttt')} - ${t('ttt_needed', { count: errorData.ttt_needed })}`);
        
        // Show TTT upgrade/purchase options
        setTimeout(() => {
          setShowPremiumModal(true);
        }, 1000);
      } else {
        toast.error(t('error_loading'));
      }
    } finally {
      // 🎬 FORCE 8 SECONDES MINIMUM pour laisser la vidéo jouer complètement
      // La vidéo joue 6s + 2s de buffer pour transition carrousel
      console.log('🎬 Délai minimum de 8 secondes pour loading screen (vidéo + carrousel)');
      setTimeout(() => {
        setLoading(false);
        console.log('✅ Loading screen dismissed après 8 secondes');
      }, 8000); // 6s vidéo + 2s carrousel
    }
  };

  // Note: Auto-start generation logic has been merged into the main useEffect above
  // to avoid race conditions between multiple useEffect hooks

  const loadFavorites = async () => {
    try {
      const response = await axios.get(`${API}/favorites/${userSession}`);
      const favoritesData = response.data.favorites || [];
      setFavorites(favoritesData.map(fav => fav.activity_id || fav));
    } catch (error) {
      console.error('Error loading favorites:', error);
    }
  };

  const loadAiRecommendations = async () => {
    try {
      const destination = localStorage.getItem('triptease_destination');
      if (destination) {
        const response = await axios.get(`${API}/ai-recommendations/${userSession}?destination=${encodeURIComponent(destination)}&language=${i18n.language}`);
        setAiRecommendations(response.data.ai_recommendations || []);
      }
    } catch (error) {
      console.error('Error loading AI recommendations:', error);
    }
  };

  const toggleFavorite = async (activity) => {
    const heartButton = document.querySelector(`[data-activity-id="${activity.id}"]`);
    if (heartButton) {
      heartButton.classList.add('animate-heart-beat');
      setTimeout(() => {
        heartButton.classList.remove('animate-heart-beat');
      }, 600);
    }

    try {
      const isFavorite = favorites.includes(activity.id);
      
      if (isFavorite) {
        await axios.delete(`${API}/favorites/${activity.id}?user_session=${userSession}`);
        setFavorites(prev => prev.filter(id => id !== activity.id));
        toast.success(t('removed_from_favorites'));
      } else {
        await axios.post(`${API}/favorites/${activity.id}?user_session=${userSession}&activity_title=${encodeURIComponent(activity.title)}&activity_category=${encodeURIComponent(activity.category)}`);
        setFavorites(prev => [...prev, activity.id]);
        toast.success(t('added_to_favorites'));
      }
    } catch (error) {
      console.error('Error toggling favorite:', error);
      toast.error(t('update_error'));
    }
  };

  const getCategoryBadgeClass = (category) => {
    const classes = {
      culture: 'category-culture',
      gastronomie: 'category-gastronomie',
      gastronomy: 'category-gastronomie',
      sport: 'category-sport',
      nature: 'category-nature',
      détente: 'category-détente',
      relaxation: 'category-détente',
      'vie nocturne': 'category-vie-nocturne',
      nightlife: 'category-vie-nocturne'
    };
    return `category-badge ${classes[category] || 'category-culture'}`;
  };

  const handlePremiumSubscribe = async (type) => {
    try {
      // Determine package type based on subscription type
      let packageType;
      if (type === 'monthly') {
        packageType = 'premium_monthly';
      } else if (type === 'yearly') {
        packageType = 'premium_yearly';
      } else if (type === 'ttt') {
        // If user clicks "Buy TTT Credits", open TTT shop instead
        setShowPremiumModal(false);
        setShowTTTShop(true);
        return;
      }
      
      // Create Stripe checkout session
      const checkoutResponse = await axios.post(`${API}/stripe/checkout`, {
        user_session: userSession,
        package_type: packageType,
        origin_url: window.location.origin
      });
      
      // Redirect to Stripe checkout
      window.location.href = checkoutResponse.data.checkout_url;
      
    } catch (error) {
      console.error('Error creating checkout session:', error);
      toast.error(t('subscription_error'));
    }
  };

  const backToProfile = () => {
    navigate('/profile');
  };

  if (loading) {
    return (
      <LoadingScreen 
        key={`loading-${loadingKey}`}
        destination={localStorage.getItem('triptease_destination') || 'Destination'}
        progress={loadingProgress}
        onTransitionToActivities={() => {
          setLoading(false);
        }}
      />
    );
  }

  return (
    <div className="min-h-screen font-primary" style={{ backgroundColor: 'var(--background-primary)' }}>
      {/* SEO - noindex for app pages */}
      <SEOHead 
        title="Résultats"
        description="Découvrez les activités personnalisées pour votre voyage"
        noindex={true}
      />
      {/* BackButton supprimé - redondant avec barre navigation du bas */}  
      {/* <BackButton onClick={backToProfile} /> */}
      <LanguageSelector />
      
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8 animate-slide-in">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">{t('personalized_activities')}</h1>
          <p className="text-gray-600">
            {localStorage.getItem('triptease_destination')} • {displayedActivities.length} {t('activities_found')}
          </p>
          <div className="flex flex-wrap gap-3 justify-center items-center mt-4 px-2">
            {/* Bouton "new search" supprimé - redondant avec navigation du bas */}
            <Button
              onClick={() => navigate('/conseils-exclusifs')}
              className="bg-gradient-to-r from-yellow-500 to-orange-500 hover:from-yellow-600 hover:to-orange-600 text-white font-bold py-3 px-6 rounded-xl shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200 flex items-center gap-3"
            >
              <Star className="h-5 w-5 fill-current" />
              <span className="text-lg">{t('exclusive_tips_button')}</span>
              <Sparkles className="h-5 w-5" />
            </Button>
            <Button
              onClick={() => {
                // Forcer le rafraîchissement des activités avec vidéo
                loadActivities(true, true); // forceRefresh=true, forceLoadingIntelligence=true
              }}
              className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-bold py-3 px-6 rounded-xl shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200 flex items-center gap-2"
              title={t('refresh_activities')}
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clipRule="evenodd" />
              </svg>
              <span>{t('refresh')}</span>
            </Button>
            <HistoryModal userSession={userSession} />
          </div>
        </div>

        {/* 🌍 Country Carousel - Affiche les lieux emblématiques du pays */}
        {displayedActivities.length > 0 && (() => {
          const destination = localStorage.getItem('triptease_destination') || '';
          const parts = destination.split(',');
          const cityName = parts[0]?.trim();
          const countryName = parts[1]?.trim();
          
          console.log('🌍 CountryCarousel check:', { 
            destination, 
            cityName, 
            countryName, 
            hasActivities: displayedActivities.length 
          });
          
          // Afficher le carrousel pour TOUS les pays (système étendu avec 60+ pays)
          if (countryName) {
            return <CountryCarousel country={countryName} cityName={cityName} />;
          }
          return null;
        })()}

        {/* Premium Activities Display */}
        <PremiumActivitiesDisplay
          activities={displayedActivities}
          onAddToFavorites={async (activity) => {
            try {
              await axios.post(`${API}/favorites/${activity.id}?user_session=${userSession}&activity_title=${encodeURIComponent(activity.title)}&activity_category=${encodeURIComponent(activity.category)}`);
              setFavorites(prev => [...prev, activity.id]);
              toast.success(t('added_to_favorites'));
            } catch (error) {
              console.error('Error adding to favorites:', error);
              toast.error(t('update_error'));
            }
          }}
          onRemoveFromFavorites={async (activity) => {
            try {
              await axios.delete(`${API}/favorites/${activity.id}?user_session=${userSession}`);
              setFavorites(prev => prev.filter(id => id !== activity.id));
              toast.success(t('removed_from_favorites'));
            } catch (error) {
              console.error('Error removing from favorites:', error);
              toast.error(t('update_error'));
            }
          }}
          onShare={async (activity) => {
            // Handle share activity
            const activityUrl = `${window.location.origin}/activity/${activity.id}`;
            const shareText = `${activity.title}\n${activity.description?.substring(0, 150) || ''}...\n\n🌍 Découvrez cette activité sur TravelTripNTips`;
            
            if (navigator.share) {
              navigator.share({
                title: activity.title,
                text: shareText,
                url: activityUrl
              }).catch(async (error) => {
                // Si le partage échoue, copier dans le presse-papier avec fallback
                try {
                  if (navigator.clipboard && navigator.clipboard.writeText) {
                    await navigator.clipboard.writeText(activityUrl);
                    toast.success(t('link_copied') || '✅ Lien copié !');
                  } else {
                    // Fallback avec textarea
                    const textarea = document.createElement('textarea');
                    textarea.value = activityUrl;
                    textarea.style.position = 'fixed';
                    textarea.style.top = '-9999px';
                    document.body.appendChild(textarea);
                    textarea.select();
                    document.execCommand('copy');
                    document.body.removeChild(textarea);
                    toast.success(t('link_copied') || '✅ Lien copié !');
                  }
                } catch (err) {
                  toast.error('Impossible de copier le lien');
                }
              });
            } else {
              // Fallback: copier dans le presse-papier avec fallback
              try {
                if (navigator.clipboard && navigator.clipboard.writeText) {
                  await navigator.clipboard.writeText(activityUrl);
                  toast.success(t('link_copied') || '✅ Lien copié !');
                } else {
                  // Fallback avec textarea
                  const textarea = document.createElement('textarea');
                  textarea.value = activityUrl;
                  textarea.style.position = 'fixed';
                  textarea.style.top = '-9999px';
                  document.body.appendChild(textarea);
                  textarea.select();
                  document.execCommand('copy');
                  document.body.removeChild(textarea);
                  toast.success(t('link_copied') || '✅ Lien copié !');
                }
              } catch (err) {
                toast.error('Impossible de copier le lien');
              }
            }
          }}
          onRate={(activity) => {
            // Handle rate activity - you can implement a rating modal here
            toast.info('Fonctionnalité de notation bientôt disponible !');
          }}
          favorites={favorites}
          isPremium={isPremium}
          onShowMap={() => {
            // Navigate to map view or show map modal
            toast.info('Carte interactive bientôt disponible !');
          }}
        />

        {/* Map with Activity Locations */}
        {displayedActivities.length > 0 && (
          <Card className="mt-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MapPin className="h-5 w-5 text-blue-600" />
                {t('activity_locations')}
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <div className="h-64 bg-gray-100 rounded-b-lg relative overflow-hidden">
                <MapContainer
                  center={mapCenter}
                  zoom={12}
                  style={{ height: '100%', width: '100%' }}
                  className="rounded-b-lg"
                >
                  <TileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                  />
                  {displayedActivities.map((activity, index) => (
                    <Marker
                      key={activity.id}
                      position={[activity.coordinates[0], activity.coordinates[1]]}
                    >
                      <Popup>
                        <div className="p-2">
                          <h3 className="font-semibold text-sm">{activity.title}</h3>
                          <p className="text-xs text-gray-600 mt-1">{activity.description.substring(0, 100)}...</p>
                        </div>
                      </Popup>
                    </Marker>
                  ))}
                </MapContainer>
              </div>
            </CardContent>
          </Card>
        )}

        {/* AI Recommendations */}
        {aiRecommendations && aiRecommendations.length > 0 && (
          <Card className="mt-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                🤖 {t('ai_recommendations')}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {aiRecommendations.slice(0, 3).map((rec, i) => (
                  <div key={i} className="p-3 bg-blue-50 rounded-lg">
                    <h4 className="font-medium text-sm text-blue-900">{rec.title}</h4>
                    <p className="text-xs text-blue-700 mt-1">{rec.description}</p>
                    {rec.ai_reasoning && (
                      <p className="text-xs text-blue-600 mt-2 italic">💡 {rec.ai_reasoning}</p>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}
      </div>
      
      {/* Optimized Premium Modal */}
      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Optimized TTT Shop Modal */}
<OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Global Footer - Legal Links */}
      <GlobalFooter />

      {/* Navigation Bar */}
      <NavigationBar 
        userSession={userSession}
        userStatus={userStatus}
        onTTTShopClick={() => setShowTTTShop(true)}
        onPremiumClick={() => setShowPremiumModal(true)}
        onFeedbackClick={() => setShowFeedbackModal(true)}
        onSettingsClick={() => setShowSettingsModal(true)}
      />

      {/* Feedback Modal */}
      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />

      {/* Settings Modal */}
      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />

    </div>
  );
};

// Composants graphiques refondus pour les données météo
const WeatherChart = ({ weatherData, t, destination, translateWeatherCondition, translateForecastDay }) => {
  if (!weatherData) return null;

  return (
    <div className="space-y-8">
      {/* Titre principal clair */}
      <div className="text-center">
        <h3 className="text-2xl font-bold text-gray-900 mb-2">
          {t('annual_climate')}: {destination}
        </h3>
        <p className="text-gray-600">{t('temperature_precipitation_monthly')}</p>
      </div>

      {/* Prévisions en cartes illustrées (design conservé mais amélioré) */}
      <div>
        <h4 className="text-lg font-semibold mb-4 flex items-center gap-2">
          📅 {t('forecast')}
        </h4>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {weatherData.forecast?.map((day, index) => (
            <div key={index} className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-xl border-2 border-blue-200 hover:shadow-lg transition-shadow">
              <div className="text-center">
                <div className="text-4xl mb-2">{getWeatherIcon(day.condition)}</div>
                <h5 className="font-semibold text-blue-900 mb-2">{translateForecastDay ? translateForecastDay(day.day) : day.day}</h5>
                <div className="flex justify-between items-center mb-2">
                  <span className="text-2xl font-bold text-red-500">{day.high}°</span>
                  <span className="text-lg text-blue-600">{day.low}°</span>
                </div>
                <p className="text-sm text-blue-700 capitalize">{translateWeatherCondition ? translateWeatherCondition(day.condition) : day.condition}</p>
              </div>
            </div>
          )) || []}
        </div>
      </div>

      {/* Graphique combiné température + précipitations */}
      <div>
        <h4 className="text-lg font-semibold mb-4 text-center">
          📊 {t('annual_climate_overview')}
        </h4>
        <CombinedWeatherChart weatherData={weatherData} t={t} />
      </div>

      {/* Synthèse des meilleurs mois et saison des pluies améliorée */}
      {weatherData.climate_info && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-gradient-to-br from-green-50 to-green-100 p-6 rounded-xl border-2 border-green-200">
            <div className="text-center">
              <div className="text-4xl mb-3">☀️</div>
              <h4 className="font-bold text-green-800 mb-3 text-lg">
                {t('best_months')}
              </h4>
              <div className="space-y-2">
                {weatherData.climate_info.best_months?.map((month, index) => (
                  <div key={index} className="bg-white px-3 py-2 rounded-lg border border-green-200">
                    <span className="font-medium text-green-700">{month}</span>
                  </div>
                )) || []}
              </div>
              <p className="text-green-600 text-sm mt-3">
                {t('ideal_conditions_to_visit')}
              </p>
            </div>
          </div>
          
          <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-6 rounded-xl border-2 border-blue-200">
            <div className="text-center">
              <div className="text-4xl mb-3">🌧️</div>
              <h4 className="font-bold text-blue-800 mb-3 text-lg">
                {t('rainy_season')}
              </h4>
              <div className="space-y-2">
                {weatherData.climate_info.rainy_season?.map((month, index) => (
                  <div key={index} className="bg-white px-3 py-2 rounded-lg border border-blue-200">
                    <span className="font-medium text-blue-700">{month}</span>
                  </div>
                )) || []}
              </div>
              <p className="text-blue-600 text-sm mt-3">
                {t('heavy_rainfall_period')}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

// Fonction helper pour les icônes météo
const getWeatherIcon = (condition) => {
  const icons = {
    'sunny': '☀️',
    'ensoleillé': '☀️',
    'partly_cloudy': '⛅', 
    'partiellement nuageux': '⛅',
    'cloudy': '☁️',
    'nuageux': '☁️',
    'rainy': '🌧️',
    'pluvieux': '🌧️',
    'snowy': '❄️',
    'neigeux': '❄️'
  };
  return icons[condition?.toLowerCase()] || '⛅';
};

// Fonction helper pour les icônes culturelles avec pictogrammes contextuels
const getCulturalIcon = (norm, index) => {
  const text = norm.toLowerCase();
  
  // Icônes contextuelles basées sur le contenu
  if (text.includes('horaire') || text.includes('heure') || text.includes('temps')) return '⏰';
  if (text.includes('repas') || text.includes('manger') || text.includes('restaurant')) return '🍽️';
  if (text.includes('transport') || text.includes('metro') || text.includes('bus')) return '🚇';
  if (text.includes('pourboire') || text.includes('tip') || text.includes('argent')) return '💰';
  if (text.includes('salutation') || text.includes('bonjour') || text.includes('politesse')) return '🤝';
  if (text.includes('vêtement') || text.includes('dress') || text.includes('tenue')) return '👕';
  if (text.includes('religion') || text.includes('église') || text.includes('temple')) return '⛪';
  if (text.includes('language') || text.includes('langue') || text.includes('parler')) return '💬';
  if (text.includes('shopping') || text.includes('marché') || text.includes('achat')) return '🛍️';
  if (text.includes('nuit') || text.includes('night') || text.includes('sortie')) return '🌙';
  if (text.includes('photo') || text.includes('camera') || text.includes('selfie')) return '📸';
  if (text.includes('wifi') || text.includes('internet') || text.includes('connexion')) return '📶';
  if (text.includes('taxi') || text.includes('uber') || text.includes('voiture')) return '🚕';
  if (text.includes('foot') || text.includes('sport') || text.includes('match')) return '⚽';
  if (text.includes('musée') || text.includes('art') || text.includes('culture')) return '🎨';
  if (text.includes('plage') || text.includes('beach') || text.includes('mer')) return '🏖️';
  if (text.includes('montagne') || text.includes('hiking') || text.includes('randonnée')) return '🏔️';
  
  // Icônes par défaut basées sur l'index
  const defaultIcons = ['ℹ️', '📋', '💡', '🎯', '📌', '⭐', '🔔', '📝', '🎪', '🎭'];
  return defaultIcons[index % defaultIcons.length];
};

// Composant jauge radiale pour coût de la vie
const RadialGauge = ({ value, comparison, icon, category, color }) => {
  const percentage = Math.abs(parseInt(comparison.replace(/[+\-%]/g, '')) || 0);
  const isExpensive = comparison.startsWith('+');
  const isCheaper = comparison.startsWith('-');
  
  const strokeColor = isExpensive ? '#ef4444' : isCheaper ? '#10b981' : '#6b7280';
  const circumference = 2 * Math.PI * 35;
  const strokeDasharray = `${(percentage / 100) * circumference} ${circumference}`;

  return (
    <div className="text-center p-4 bg-white rounded-xl border-2 border-gray-100 hover:shadow-lg transition-all">
      <div className="relative w-24 h-24 mx-auto mb-3">
        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 80 80">
          {/* Cercle de fond */}
          <circle
            cx="40"
            cy="40"
            r="35"
            stroke="#e5e7eb"
            strokeWidth="6"
            fill="none"
          />
          {/* Cercle de progression */}
          <circle
            cx="40"
            cy="40"
            r="35"
            stroke={strokeColor}
            strokeWidth="6"
            fill="none"
            strokeDasharray={strokeDasharray}
            strokeLinecap="round"
            className="transition-all duration-700"
          />
        </svg>
        {/* Icône au centre */}
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-2xl">{icon}</span>
        </div>
      </div>
      
      <h4 className="font-semibold text-gray-800 text-sm mb-1">{category}</h4>
      <div className="space-y-1">
        <div className="text-lg font-bold" style={{ color: strokeColor }}>
          {comparison}
        </div>
        <div className="text-xs text-gray-600">
          Indice: {value}
        </div>
      </div>
    </div>
  );
};

// Composant thermomètre principal pour synthèse globale
const CostThermometer = ({ globalComparison, destination, originCountry, t }) => {
  const percentage = parseInt(globalComparison.replace(/[+\-%≈]/g, '')) || 0;
  const isExpensive = globalComparison.startsWith('+');
  const isCheaper = globalComparison.startsWith('-');
  const displayOrigin = originCountry || 'France';
  
  const color = isExpensive ? '#ef4444' : isCheaper ? '#10b981' : '#f59e0b';
  const bgColor = isExpensive ? 'bg-red-50' : isCheaper ? 'bg-green-50' : 'bg-yellow-50';
  const borderColor = isExpensive ? 'border-red-200' : isCheaper ? 'border-green-200' : 'border-yellow-200';
  
  // Dynamic status text based on origin country
  const statusText = isExpensive 
    ? t('more_expensive_than_origin', { origin: displayOrigin }) || `${t('more_expensive_than_france')}`.replace('France', displayOrigin)
    : isCheaper 
    ? t('less_expensive_than_origin', { origin: displayOrigin }) || `${t('less_expensive_than_france')}`.replace('France', displayOrigin)
    : t('similar_price_to_origin', { origin: displayOrigin }) || `${t('similar_price_france')}`.replace('France', displayOrigin);
  const statusIcon = isExpensive ? '📈' : isCheaper ? '📉' : '⚖️';

  return (
    <div className={`${bgColor} ${borderColor} border-2 rounded-xl p-6 mb-6`}>
      <div className="text-center">
        <div className="text-4xl mb-2">{statusIcon}</div>
        <h3 className="text-2xl font-bold mb-2" style={{ color }}>
          {destination} {statusText}
        </h3>
        <div className="text-3xl font-bold mb-1" style={{ color }}>
          {globalComparison.replace('+', '')} vs {displayOrigin}
        </div>
        <p className="text-sm text-gray-600">
          {t('global_cost_comparison')}
        </p>
      </div>
    </div>
  );
};

// Composant graphique météo combiné (température + précipitations) - DONNÉES DYNAMIQUES
const CombinedWeatherChart = ({ weatherData, t }) => {
  if (!weatherData?.climate_info) return null;

  // Générer des données réalistes basées sur les vraies informations météo
  const generateMonthlyData = (weatherInfo) => {
    const baseTemp = weatherInfo.current?.temperature || 20;
    const baseHumidity = weatherInfo.current?.humidity || 50;
    
    // Simuler des variations saisonnières réalistes basées sur la destination
    const monthsData = [
      { month: 'Jan', name: 'Janvier', season: 'winter' },
      { month: 'Fév', name: 'Février', season: 'winter' },
      { month: 'Mar', name: 'Mars', season: 'spring' },
      { month: 'Avr', name: 'Avril', season: 'spring' },
      { month: 'Mai', name: 'Mai', season: 'spring' },
      { month: 'Juin', name: 'Juin', season: 'summer' },
      { month: 'Juil', name: 'Juillet', season: 'summer' },
      { month: 'Août', name: 'Août', season: 'summer' },
      { month: 'Sep', name: 'Septembre', season: 'autumn' },
      { month: 'Oct', name: 'Octobre', season: 'autumn' },
      { month: 'Nov', name: 'Novembre', season: 'autumn' },
      { month: 'Déc', name: 'Décembre', season: 'winter' }
    ];

    return monthsData.map(month => {
      // Ajuster température selon saison
      let tempAdjustment = 0;
      let precipitationBase = baseHumidity;
      
      switch(month.season) {
        case 'winter':
          tempAdjustment = -8;
          precipitationBase = baseHumidity + 20;
          break;
        case 'spring':
          tempAdjustment = -2;
          precipitationBase = baseHumidity - 10;
          break;
        case 'summer': 
          tempAdjustment = 6;
          precipitationBase = baseHumidity - 20;
          break;
        case 'autumn':
          tempAdjustment = 0;
          precipitationBase = baseHumidity + 10;
          break;
      }

      const temp = Math.max(0, baseTemp + tempAdjustment + (Math.random() * 4 - 2));
      const precipitation = Math.max(0, precipitationBase + (Math.random() * 20 - 10));
      
      // Déterminer statut basé sur vraies données API
      let status = 'neutral';
      let icon = '⛅';
      let highlight = false;
      
      const bestMonths = weatherData.climate_info.best_months || [];
      const rainyMonths = weatherData.climate_info.rainy_season || [];
      
      if (bestMonths.some(bestMonth => month.name.includes(bestMonth) || bestMonth.includes(month.name))) {
        status = 'best';
        icon = '☀️';
        highlight = true;
      } else if (rainyMonths.some(rainyMonth => month.name.includes(rainyMonth) || rainyMonth.includes(month.name))) {
        status = 'rainy';
        icon = '🌧️';
        highlight = true;
      } else if (precipitation > 40) {
        icon = '🌧️';
      } else if (temp > 25) {
        icon = '☀️';
      } else if (temp < 10) {
        icon = '❄️';
      }

      return {
        ...month,
        temp: Math.round(temp),
        precipitation: Math.round(precipitation),
        icon,
        status,
        highlight
      };
    });
  };

  const monthsData = generateMonthlyData(weatherData);

  return (
    <div className="space-y-6">
      {/* Graphique combiné avec données réelles */}
      <div>
        <ResponsiveContainer width="100%" height={300}>
          <ComposedChart data={monthsData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis 
              dataKey="month" 
              tick={{ fontSize: 12 }}
              axisLine={{ stroke: '#9ca3af' }}
            />
            <YAxis 
              yAxisId="temp"
              orientation="left"
              tick={{ fontSize: 12, fill: '#ef4444' }}
              label={{ value: t('temperature_celsius'), angle: -90, position: 'insideLeft', style: { textAnchor: 'middle', fill: '#ef4444' } }}
            />
            <YAxis 
              yAxisId="rain"
              orientation="right"
              tick={{ fontSize: 12, fill: '#3b82f6' }}
              label={{ value: t('precipitation_mm'), angle: 90, position: 'insideRight', style: { textAnchor: 'middle', fill: '#3b82f6' } }}
            />
            <Tooltip 
              formatter={(value, name) => [
                name === 'temp' ? `${value}°C` : `${value}mm`,
                name === 'temp' ? t('temperature') : t('precipitation_mm')
              ]}
              labelFormatter={(label, payload) => {
                const data = payload?.[0]?.payload;
                return data ? `${data.name} ${data.icon}` : label;
              }}
            />
            
            {/* Barres de précipitations */}
            <Bar 
              yAxisId="rain"
              dataKey="precipitation" 
              fill="#3b82f6"
              fillOpacity={0.6}
              name="rain"
              radius={[2, 2, 0, 0]}
            />
            
            {/* Ligne de température */}
            <Line 
              yAxisId="temp"
              type="monotone" 
              dataKey="temp" 
              stroke="#ef4444" 
              strokeWidth={3}
              dot={{ r: 4, fill: '#ef4444' }}
              name="temp"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      {/* Icônes météo au-dessus basées sur données réelles - SUPPRIMÉ car incohérent */}
      {/* 
      <div className="flex justify-between px-4">
        {monthsData.map((month, index) => (
          <div 
            key={index} 
            className={`text-center p-1 rounded ${
              month.highlight 
                ? month.status === 'best' 
                  ? 'bg-green-100 border border-green-300' 
                  : 'bg-blue-100 border border-blue-300'
                : ''
            }`}
          >
            <div className="text-lg">{month.icon}</div>
          </div>
        ))}
      </div>
      */}

      {/* Légende simplifiée */}
      <div className="flex justify-center gap-6 text-sm">
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 bg-red-500 rounded"></div>
          <span>Température</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 bg-blue-500 rounded"></div>
          <span>Précipitations</span>
        </div>
      </div>
    </div>
  );
};

// Helper function pour convertir les abréviations en noms complets
const getFullMonthName = (shortMonth) => {
  const mapping = {
    'Jan': 'Janvier', 'Fév': 'Février', 'Mar': 'Mars', 'Avr': 'Avril',
    'Mai': 'Mai', 'Juin': 'Juin', 'Juil': 'Juillet', 'Août': 'Août',
    'Sep': 'Septembre', 'Oct': 'Octobre', 'Nov': 'Novembre', 'Déc': 'Décembre'
  };
  return mapping[shortMonth] || shortMonth;
};

// Composant graphique amélioré pour le coût de la vie avec jauges radiales
const CostOfLivingChart = ({ costData, t, destination, originCountry }) => {
  if (!costData) return null;

  const globalComparison = costData.comparison_to_origin?.overall || '0%';
  const displayOrigin = originCountry || 'France';
  
  // Données pour les jauges radiales
  const costCategories = [
    { 
      name: t('global'), 
      value: costData.cost_index, 
      comparison: costData.comparison_to_origin?.overall || '0%',
      icon: '🌍',
      color: '#3b82f6'
    },
    { 
      name: t('restaurants'), 
      value: costData.restaurant_price_index, 
      comparison: costData.comparison_to_origin?.restaurant || '0%',
      icon: '🍽️',
      color: '#f59e0b'
    },
    { 
      name: t('housing'), 
      value: costData.rent_index, 
      comparison: costData.comparison_to_origin?.rent || '0%',
      icon: '🏠',
      color: '#10b981'
    },
    { 
      name: t('groceries'), 
      value: costData.groceries_index, 
      comparison: costData.comparison_to_origin?.groceries || '0%',
      icon: '🛒',
      color: '#ef4444'
    }
  ];

  return (
    <div className="space-y-6">
      {/* Titre impactant */}
      <div className="text-center mb-6">
        <h3 className="text-2xl font-bold text-gray-900 mb-2">
          {t('cost_of_living')} : {destination} vs {displayOrigin}
        </h3>
      </div>

      {/* Thermomètre principal */}
      <CostThermometer 
        globalComparison={globalComparison} 
        destination={destination}
        originCountry={displayOrigin}
        t={t}
      />

      {/* Comparaison par catégorie avec jauges radiales */}
      <div>
        <h4 className="text-lg font-semibold mb-4 text-center text-gray-800">
          {t('comparison_by_category')}
        </h4>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {costCategories.map((category, index) => (
            <RadialGauge
              key={index}
              value={category.value}
              comparison={category.comparison}
              icon={category.icon}
              category={category.name}
              color={category.color}
            />
          ))}
        </div>
      </div>

      {/* Légende graphique claire */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <div className="flex flex-wrap gap-6 justify-center text-sm">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-red-500 rounded-full"></div>
            <span className="font-medium">{t('more_expensive_than_france')}</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 rounded-full"></div>
            <span className="font-medium">{t('less_expensive_than_france')}</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-yellow-500 rounded-full"></div>
            <span className="font-medium">{t('similar_price_france')}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

// Page principale des conseils exclusifs
const ConseilsExclusifsPage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme(); // Ajout du hook useTheme
  const [loading, setLoading] = useState(true);
  const [weatherInfo, setWeatherInfo] = useState(null);
  const [costOfLiving, setCostOfLiving] = useState(null);
  const [culturalTips, setCulturalTips] = useState(null);
  const [showPremiumModal, setShowPremiumModal] = useState(false);
  const [showTTTShop, setShowTTTShop] = useState(false);
  const [destination, setDestination] = useState('');
  const userSession = getUserSession();
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0, loading: true });
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);

  const loadUserStatus = async () => {
    try {
      const response = await axios.get(`${API}/credits/balance/${userSession}`);
      setUserStatus({
        is_premium: response.data.is_premium,
        ttt_balance: response.data.ttt_balance,
        loading: false
      });
    } catch (error) {
      console.error('Error loading user status:', error);
      setUserStatus({ is_premium: false, ttt_balance: 0, loading: false });
    }
  };

  // Fonctions de traduction pour les données météo
  const translateWeatherCondition = (condition) => {
    if (!condition) return '';
    const lowerCondition = condition.toLowerCase();
    const conditions = {
      'sunny': t('sunny'),
      'soleado': t('sunny'),
      'ensoleillé': t('sunny'),
      'sonnig': t('sunny'),
      'rainy': t('rainy'), 
      'lluvioso': t('rainy'),
      'pluvieux': t('rainy'),
      'regnerisch': t('rainy'),
      'cloudy': t('cloudy'),
      'nublado': t('cloudy'),
      'nuageux': t('cloudy'),
      'bewölkt': t('cloudy'),
      'partly cloudy': t('partly_cloudy'),
      'parcialmente nublado': t('partly_cloudy'),
      'partiellement nuageux': t('partly_cloudy'),
      'teilweise bewölkt': t('partly_cloudy')
    };
    return conditions[lowerCondition] || condition;
  };

  const translateForecastDay = (day) => {
    if (!day) return '';
    const lowerDay = day.toLowerCase();
    const days = {
      'today': t('today'),
      'hoy': t('today'),
      'aujourd\'hui': t('today'),
      'heute': t('today'),
      'tomorrow': t('tomorrow'),
      'mañana': t('tomorrow'),
      'demain': t('tomorrow'),
      'morgen': t('tomorrow'),
      'day after tomorrow': t('day_after_tomorrow'),
      'pasado mañana': t('day_after_tomorrow'),
      'après-demain': t('day_after_tomorrow'),
      'übermorgen': t('day_after_tomorrow')
    };
    return days[lowerDay] || day;
  };

  // Fonction de traduction pour les contenus culturels génériques
  const translateCulturalContent = (content) => {
    if (!content || typeof content !== 'string') return content;
    
    const lowerContent = content.toLowerCase();
    const culturalTranslations = {
      // Conseils génériques français → clés de traduction
      'monnaie locale': t('local_currency'),
      'langue locale': t('local_language'),
      'se renseigner sur les coutumes locales': t('learn_local_customs'),
      'observer et respecter les coutumes locales': t('observe_respect_customs'),
      'être ouvert et respectueux des différences': t('be_open_respectful'),
      'se renseigner sur l\'histoire et la culture': t('learn_history_culture'),
      'vérifier les recommandations de sécurité actuelles': t('check_security_recommendations'),
      'garder les contacts d\'urgence à portée': t('keep_emergency_contacts'),
      'rester vigilant dans les zones touristiques': t('stay_vigilant_tourist_areas'),
      // Conseils spécifiques New York (exemple)
      'mode de vie rapide, les gens marchent vite': t('fast_paced_life'),
      'style de communication direct': t('direct_communication'),
      'environnement diversifié et multiculturel': t('diverse_multicultural'),
      'ville qui ne dort jamais, active 24h/24': t('city_never_sleeps'),
      'rester conscient de son environnement, surtout la nuit': t('stay_aware_environment'),
      'utiliser les taxis jaunes officiels ou les apps de covoiturage': t('use_official_transport'),
      'numéro d\'urgence : 911': t('emergency_911'),
      // Données spécifiques - Devises
      'dollar américain (usd)': t('american_dollar_usd'),
      'yen japonais (jpy)': t('japanese_yen_jpy'),
      'euro (eur)': t('euro_eur'),
      'livre sterling (gbp)': t('british_pound_gbp'),
      // Langues
      'anglais': t('english_language'),
      'français': t('french_language'),
      'espagnol': t('spanish_language'),
      'allemand': t('german_language'),
      'japonais': t('japanese_language'),
      // Conseils de pourboires spécifiques
      '18-20% dans les restaurants, 1-2$ par verre dans les bars': t('nyc_tipping_advice'),
      'le pourboire n\'est pas coutumier et peut être considéré comme impoli': t('japan_no_tipping'),
      '10-15% dans les restaurants si frais de service non inclus': t('uk_tipping_advice'),
      // Conseils culturels spécifiques Japon
      's\'incliner en saluant les gens': t('japan_bowing_greeting'),
      'enlever ses chaussures en entrant dans les maisons et certains restaurants': t('japan_remove_shoes'),
      'ne pas manger ou boire en marchant': t('japan_no_eating_walking'),
      'garder la voix basse dans les transports publics': t('japan_quiet_transport'),
      // Conseils sécurité spécifiques Japon
      'le japon est très sûr, taux de criminalité faible': t('japan_very_safe'),
      'avoir de l\'argent liquide car beaucoup d\'endroits n\'acceptent pas les cartes': t('japan_cash_needed'),
      'numéros d\'urgence : 110 (police), 119 (pompiers/ambulance)': t('japan_emergency_numbers'),
      // Données spécifiques - Devises
      'dollar américain (usd)': t('american_dollar_usd'),
      'yen japonais (jpy)': t('japanese_yen_jpy'),
      'euro (eur)': t('euro_eur'),
      'livre sterling (gbp)': t('british_pound_gbp'),
      // Langues
      'anglais': t('english_language'),
      'français': t('french_language'),
      'espagnol': t('spanish_language'),
      'allemand': t('german_language'),
      'japonais': t('japanese_language'),
      // Conseils de pourboires spécifiques
      '18-20% dans les restaurants, 1-2$ par verre dans les bars': t('nyc_tipping_advice'),
      'le pourboire n\'est pas coutumier et peut être considéré comme impoli': t('japan_no_tipping'),
      '10-15% dans les restaurants si frais de service non inclus': t('uk_tipping_advice'),
      // Conseils culturels spécifiques Japon
      's\'incliner en saluant les gens': t('japan_bowing_greeting'),
      'enlever ses chaussures en entrant dans les maisons et certains restaurants': t('japan_remove_shoes'),
      'ne pas manger ou boire en marchant': t('japan_no_eating_walking'),
      'garder la voix basse dans les transports publics': t('japan_quiet_transport'),
      // Conseils sécurité spécifiques Japon
      'le japon est très sûr, taux de criminalité faible': t('japan_very_safe'),
      'avoir de l\'argent liquide car beaucoup d\'endroits n\'acceptent pas les cartes': t('japan_cash_needed'),
      'numéros d\'urgence : 110 (police), 119 (pompiers/ambulance)': t('japan_emergency_numbers'),
      // Conseils culturels spécifiques Royaume-Uni
      'faire la queue poliment et attendre son tour': t('uk_queue_politely'),
      'dire \'please\' et \'thank you\' fréquemment': t('uk_please_thank_you'),
      'la culture pub est centrale dans la vie sociale': t('uk_pub_culture'),
      'la météo est un sujet de conversation courant': t('uk_weather_talk'),
      // Conseils sécurité spécifiques Royaume-Uni
      'généralement sûr, attention aux pickpockets dans les zones touristiques': t('uk_safe_watch_pickpockets'),
      'attention à l\'écart dans le métro (mind the gap)': t('uk_mind_the_gap'),
      'numéro d\'urgence : 999': t('uk_emergency_999')
    };
    
    return culturalTranslations[lowerContent] || content;
  };

  useEffect(() => {
    loadAllData();
    if (userSession) {
      loadUserStatus();
    }
  }, [userSession]);

  // Recharger les données si la langue change
  useEffect(() => {
    if (destination) {
      loadAllData();
    }
  }, [i18n.language]);

  const loadAllData = async () => {
    try {
      const storedDestination = localStorage.getItem('triptease_destination');
      if (!storedDestination) {
        navigate('/');
        return;
      }

      setDestination(storedDestination);
      setLoading(true);

      // Charger toutes les données en parallèle avec la vraie destination
      const destinationForAPI = encodeURIComponent(storedDestination);
      
      // Get user's home country for cost of living comparison
      const userHomeCountry = localStorage.getItem('user_home_country') || 'France';
      
      console.log('Loading data for destination:', storedDestination);
      console.log('User home country for comparison:', userHomeCountry);

      const [weatherResponse, costResponse, culturalResponse] = await Promise.allSettled([
        axios.get(`${API}/weather/${destinationForAPI}?lang=${i18n.language}`),
        axios.get(`${API}/cost-of-living/${destinationForAPI}?origin_country=${encodeURIComponent(userHomeCountry)}`),
        axios.get(`${API}/cultural-tips/${destinationForAPI}?lang=${i18n.language}`)
      ]);

      console.log('API Responses:', {
        weather: weatherResponse,
        cost: costResponse,
        cultural: culturalResponse
      });

      if (weatherResponse.status === 'fulfilled' && weatherResponse.value.data) {
        // L'API météo retourne { city, weather, local_time }
        const weatherData = weatherResponse.value.data;
        console.log('Weather API response structure:', weatherData);
        
        // Utiliser directement la structure weather de l'API
        setWeatherInfo(weatherData.weather || weatherData);
        console.log('Weather data loaded:', weatherData.weather || weatherData);
      }
      if (costResponse.status === 'fulfilled' && costResponse.value.data) {
        // L'API coût retourne { cost_data }
        const costData = costResponse.value.data;
        console.log('Cost API response structure:', costData);
        
        setCostOfLiving(costData.cost_data || costData);
        console.log('Cost data loaded:', costData.cost_data || costData);
      }
      if (culturalResponse.status === 'fulfilled' && culturalResponse.value.data) {
        // L'API culturelle retourne { cultural_info }
        const culturalData = culturalResponse.value.data;
        console.log('Cultural API response structure:', culturalData);
        
        setCulturalTips(culturalData.cultural_info || culturalData);
        console.log('Cultural data loaded:', culturalData.cultural_info || culturalData);
      }

    } catch (error) {
      console.error('Error loading exclusive tips data:', error);
      toast.error('Erreur lors du chargement des données');
    } finally {
      setLoading(false);
    }
  };

  const handlePremiumSubscribe = async (type) => {
    try {
      // Determine package type based on subscription type
      let packageType;
      if (type === 'monthly') {
        packageType = 'premium_monthly';
      } else if (type === 'yearly') {
        packageType = 'premium_yearly';
      } else if (type === 'ttt') {
        // If user clicks "Buy TTT Credits", open TTT shop instead
        setShowPremiumModal(false);
        setShowTTTShop(true);
        return;
      }
      
      // Create Stripe checkout session
      const checkoutResponse = await axios.post(`${API}/stripe/checkout`, {
        user_session: userSession,
        package_type: packageType,
        origin_url: window.location.origin
      });
      
      // Redirect to Stripe checkout
      window.location.href = checkoutResponse.data.checkout_url;
      
    } catch (error) {
      console.error('Error creating checkout session:', error);
      toast.error(t('subscription_error'));
    }
  };

  if (loading) {
    return (
      <div className={`min-h-screen flex items-center justify-center font-primary ${theme}`} style={{ backgroundColor: 'var(--background-primary)' }}>
        <div className="text-center">
          <div className="loading-shimmer rounded-full h-16 w-16 mx-auto mb-4" style={{ backgroundColor: 'var(--cta-blue)' }}></div>
          <p className="text-lg" style={{ color: 'var(--text-primary)' }}>{t('loading_exclusive_tips')}</p>
        </div>
      </div>
    );
  }

  return (
    <div className={`exclusive-tips-page font-primary ${theme}`}>
      {/* BackButton supprimé - redondant avec barre navigation du bas */}
      {/* <BackButton onClick={() => navigate('/results')} /> */}
      <LanguageSelector />
      
      <div className="container mx-auto px-4 py-8 pb-24">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-8 animate-slide-in">
            <h1 className="exclusive-tips-title text-3xl font-bold mb-2 flex items-center justify-center gap-3">
              <Star className="h-8 w-8 text-yellow-500" />
              {t('exclusive_tips')} 🌟
            </h1>
            <p className="exclusive-tips-subtitle text-lg">
              {destination} • {t('detailed_data_visualizations')}
            </p>
          </div>

          <div className="grid grid-cols-1 gap-8">
          {/* Météo et climat avec charte bleue */}
          <Card className="tips-card weather-section">
            <CardHeader className="section-header">
              <CardTitle className="text-xl flex items-center gap-2">
                🌤️ {t('weather')} & {t('annual_climate')}
              </CardTitle>
            </CardHeader>
            <CardContent className="p-6">
              {weatherInfo ? (
                <div className="space-y-6">
                  {/* Informations actuelles avec design amélioré */}
                  <div className="tips-card p-4 rounded-xl shadow-sm">
                    <h3 className="font-semibold mb-3 flex items-center gap-2 exclusive-tips-title">
                      🌡️ {t('current_conditions')}
                    </h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="info-box">
                        <div className="text-2xl mb-1">🌡️</div>
                        <div className="info-box-label">{t('temperature')}</div>
                        <div className="info-box-value">{weatherInfo.current?.temperature}°C</div>
                      </div>
                      <div className="info-box">
                        <div className="text-2xl mb-1">☁️</div>
                        <div className="info-box-label">{t('condition')}</div>
                        <div className="info-box-value text-sm">{translateWeatherCondition(weatherInfo.current?.condition)}</div>
                      </div>
                      <div className="info-box">
                        <div className="text-2xl mb-1">💧</div>
                        <div className="info-box-label">{t('humidity')}</div>
                        <div className="info-box-value">{Math.round(weatherInfo.current?.humidity || 0)}%</div>
                      </div>
                      <div className="info-box">
                        <div className="text-2xl mb-1">💨</div>
                        <div className="info-box-label">{t('wind')}</div>
                        <div className="info-box-value">{Math.round(weatherInfo.current?.wind_speed || 0)} km/h</div>
                      </div>
                    </div>
                  </div>

                  {/* Graphiques météo */}
                  <WeatherChart 
                    weatherData={weatherInfo} 
                    t={t} 
                    destination={destination} 
                    translateWeatherCondition={translateWeatherCondition}
                    translateForecastDay={translateForecastDay}
                  />
                </div>
              ) : (
                <div className="text-center text-gray-500 py-8">
                  <div className="text-4xl mb-4">🌤️</div>
                  <p>{t('weather_data_unavailable')}</p>
                </div>
              )}
            </CardContent>
          </Card>

          {/* 4️⃣ AdSense Block: In-Article Tips - Between sections */}
          <div className="my-8">
            <AdSenseBlock
              blockId="inarticle_tips"
              blockName="Conseils Exclusifs In-Article"
              slot="2422105667"
              format="fluid"
              layout="in-article"
              fullWidthResponsive={false}
              style={{ textAlign: 'center' }}
            />
          </div>

          {/* Coût de la vie avec charte verte */}
          <Card className="card-clean border-2 border-green-200 bg-gradient-to-br from-green-50 to-green-100">
            <CardHeader className="bg-gradient-to-r from-green-500 to-green-600 text-white rounded-t-lg">
              <CardTitle className="text-xl flex items-center gap-2">
                💰 {t('cost_of_living')}
              </CardTitle>
            </CardHeader>
            <CardContent className="p-6">
              {costOfLiving ? (
                <CostOfLivingChart 
                  costData={costOfLiving} 
                  t={t} 
                  destination={destination}
                  originCountry={localStorage.getItem('user_home_country') || 'France'}
                />
              ) : (
                <div className="text-center text-gray-500 py-8">
                  <div className="text-4xl mb-4">💰</div>
                  <p>{t('cost_data_unavailable')}</p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Conseils culturels - largeur complète avec cartes visuelles améliorées */}
        {culturalTips && (
          <Card className="card-clean mt-8">
            <CardHeader>
              <CardTitle className="text-xl flex items-center gap-2" style={{ color: '#f97316' }}>
                🌍 {t('cultural_tips')}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {/* Informations principales en cartes colorées */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                {culturalTips.currency && (
                  <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 p-4 rounded-xl border-2 border-yellow-200 hover:shadow-lg transition-shadow">
                    <div className="text-center">
                      <div className="text-3xl mb-2">💶</div>
                      <h4 className="font-semibold text-yellow-800 mb-1">
                        {t('currency')}
                      </h4>
                      <p className="text-yellow-700 font-medium">{translateCulturalContent(culturalTips.currency)}</p>
                    </div>
                  </div>
                )}
                
                {culturalTips.language && (
                  <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-xl border-2 border-purple-200 hover:shadow-lg transition-shadow">
                    <div className="text-center">
                      <div className="text-3xl mb-2">🗣️</div>
                      <h4 className="font-semibold text-purple-800 mb-1">
                        {t('language')}
                      </h4>
                      <p className="text-purple-700 font-medium">{translateCulturalContent(culturalTips.language)}</p>
                    </div>
                  </div>
                )}
                
                {culturalTips.tipping && (
                  <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-xl border-2 border-green-200 hover:shadow-lg transition-shadow">
                    <div className="text-center">
                      <div className="text-3xl mb-2">💁</div>
                      <h4 className="font-semibold text-green-800 mb-1">
                        {t('tipping')}
                      </h4>
                      <p className="text-green-700 font-medium text-sm">{translateCulturalContent(culturalTips.tipping)}</p>
                    </div>
                  </div>
                )}
                
                {culturalTips.safety_info && (
                  <div className="bg-gradient-to-br from-red-50 to-red-100 p-4 rounded-xl border-2 border-red-200 hover:shadow-lg transition-shadow">
                    <div className="text-center">
                      <div className="text-3xl mb-2">🛡️</div>
                      <h4 className="font-semibold text-red-800 mb-1">
                        {t('safety')}
                      </h4>
                      <p className="text-red-700 font-medium text-sm">{culturalTips.safety_info}</p>
                    </div>
                  </div>
                )}
              </div>
              
              {/* Section "À savoir" avec pictogrammes */}
              {culturalTips.cultural_norms && culturalTips.cultural_norms.length > 0 && (
                <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-6 rounded-xl border-2 border-orange-200">
                  <h4 className="font-semibold text-orange-800 mb-4 flex items-center gap-2 text-lg">
                    📚 {t('good_to_know')}
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {culturalTips.cultural_norms.map((norm, i) => {
                      const icon = getCulturalIcon(norm, i);
                      return (
                        <div key={i} className="flex items-start gap-3 p-3 bg-white rounded-lg border border-orange-200">
                          <span className="text-xl flex-shrink-0 mt-0.5">{icon}</span>
                          <p className="text-orange-800 text-sm leading-relaxed">{translateCulturalContent(norm)}</p>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Conseils de sécurité détaillés si disponibles */}
              {culturalTips.safety_tips && culturalTips.safety_tips.length > 0 && (
                <div className="mt-6 bg-gradient-to-br from-blue-50 to-blue-100 p-6 rounded-xl border-2 border-blue-200">
                  <h4 className="font-semibold text-blue-800 mb-4 flex items-center gap-2 text-lg">
                    🛡️ {t('safety_tips')}
                  </h4>
                  <div className="space-y-3">
                    {culturalTips.safety_tips.map((tip, i) => (
                      <div key={i} className="flex items-start gap-3 p-3 bg-white rounded-lg border border-blue-200">
                        <span className="text-xl flex-shrink-0 mt-0.5">🔒</span>
                        <p className="text-blue-800 text-sm leading-relaxed">{translateCulturalContent(tip)}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Bouton de retour */}
        <div className="text-center mt-8">
          <Button
            onClick={() => navigate('/results')}
            className="btn-cta"
          >
            {t('back_to_activities')}
          </Button>
        </div>

        {/* Fixed Monetization Buttons - REMOVED (replaced by Action Bar and Mobile Nav) */}
        </div>
      </div>

      {/* Optimized Premium Modal */}
      <OptimizedPremiumModal 
        isOpen={showPremiumModal}
        onClose={() => setShowPremiumModal(false)}
        onUpgrade={handlePremiumSubscribe}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Optimized TTT Shop Modal */}
<OptimizedTTTShopModal 
        isOpen={showTTTShop}
        onClose={() => setShowTTTShop(false)}
        userSession={userSession}
        userStatus={userStatus}
      />

      {/* Global Footer - Legal Links */}
      <GlobalFooter />

      {/* Navigation Bar */}
      <NavigationBar 
        userSession={userSession}
        userStatus={userStatus}
        onTTTShopClick={() => setShowTTTShop(true)}
        onPremiumClick={() => setShowPremiumModal(true)}
        onFeedbackClick={() => setShowFeedbackModal(true)}
        onSettingsClick={() => setShowSettingsModal(true)}
      />

      {/* Feedback Modal */}
      <FeedbackModal 
        isOpen={showFeedbackModal}
        onClose={() => setShowFeedbackModal(false)}
      />

      {/* Settings Modal */}
      <SettingsModal 
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        userSession={userSession}
        isPremium={userStatus.is_premium}
      />

    </div>
  );
};

function App() {
  return (
    <ThemeProvider>
      <div className="App">
        {/* Global AdSense Script Loader */}
        <AdSenseScript />
        
        {/* RGPD Consent Banner */}
        <ConsentBanner />
        
        <BrowserRouter>
          {/* Global Feedback Modal Provider */}
          <FeedbackProvider>
            {/* AdSense Route Handler - CRITIQUE pour SPA React */}
            <AdSenseRouteHandler />
            
            <Routes>
              {/* === INDEXABLE PAGES (with multi-language support) === */}
              {/* Homepage - default (fr) */}
              <Route path="/" element={<HomePage />} />
              {/* Homepage - other languages */}
              <Route path="/en" element={<HomePage />} />
              <Route path="/es" element={<HomePage />} />
              <Route path="/de" element={<HomePage />} />
              
              {/* About page - default (fr) */}
              <Route path="/about" element={<AboutPage />} />
              {/* About page - other languages */}
              <Route path="/en/about" element={<AboutPage />} />
              <Route path="/es/about" element={<AboutPage />} />
              <Route path="/de/about" element={<AboutPage />} />
              
              {/* Legal pages */}
              <Route path="/legal" element={<LegalNoticePage />} />
              <Route path="/terms" element={<TermsOfUsePage />} />
              <Route path="/privacy" element={<PrivacyPolicyPage />} />
              
              {/* === NOINDEX PAGES (app routes) === */}
              <Route path="/contact" element={<ContactPage />} />
              <Route path="/profile" element={<ProfilePage />} />
              <Route path="/results" element={<ResultsPage />} />
              <Route path="/conseils-exclusifs" element={<ConseilsExclusifsPage />} />
              <Route path="/payment-success" element={<PaymentSuccessPage />} />
              <Route path="/payment-cancelled" element={<PaymentCancelledPage />} />
              <Route path="/share-experience" element={<ShareExperiencePage />} />
              <Route path="/activity/:id" element={<ActivityDetailPagePremium />} />
              
              {/* Blog routes - redirect to external blog subdomain */}
              <Route path="/blog" element={<BlogListRedirect />} />
              <Route path="/blog/:articleId" element={<BlogArticleRedirect />} />
              
              {/* Language-prefixed app routes (noindex) */}
              <Route path="/:lang/profile" element={<ProfilePage />} />
              <Route path="/:lang/results" element={<ResultsPage />} />
              <Route path="/:lang/contact" element={<ContactPage />} />
              <Route path="/:lang/activity/:id" element={<ActivityDetailPagePremium />} />

            </Routes>
          </FeedbackProvider>
        </BrowserRouter>
      </div>
    </ThemeProvider>
  );
}

export default App;