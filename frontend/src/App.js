import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, useNavigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import { MapPin, Heart, Users, Baby, Compass, Star } from "lucide-react";
import { toast } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Generate unique session ID
const getUserSession = () => {
  let session = localStorage.getItem('triptease_session');
  if (!session) {
    session = 'user_' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('triptease_session', session);
  }
  return session;
};

const HomePage = () => {
  const [destination, setDestination] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleUseLocation = () => {
    setLoading(true);
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        async (position) => {
          try {
            const { latitude, longitude } = position.coords;
            // Reverse geocoding simulation - in real app use proper geocoding service
            const cityNames = ["Paris, France", "Lyon, France", "Marseille, France", "Nice, France"];
            const randomCity = cityNames[Math.floor(Math.random() * cityNames.length)];
            setDestination(randomCity);
            toast.success("Position détectée !");
          } catch (error) {
            toast.error("Erreur de géolocalisation");
          }
          setLoading(false);
        },
        (error) => {
          toast.error("Géolocalisation non disponible");
          setLoading(false);
        }
      );
    } else {
      toast.error("Géolocalisation non supportée");
      setLoading(false);
    }
  };

  const handleContinue = () => {
    if (!destination.trim()) {
      toast.error("Veuillez entrer une destination");
      return;
    }
    localStorage.setItem('triptease_destination', destination);
    navigate('/profile');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-100 via-pink-50 to-purple-100">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-12">
          <h1 className="text-6xl font-bold text-gray-800 mb-4 font-serif">
            TRIP<span className="text-orange-500">TEASE</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto font-light">
            Découvrez des expériences uniques adaptées à vos envies de voyage
          </p>
        </div>

        <div className="max-w-2xl mx-auto">
          <Card className="shadow-2xl border-0 bg-white/80 backdrop-blur-sm">
            <CardHeader className="text-center pb-4">
              <CardTitle className="text-2xl text-gray-800 flex items-center justify-center gap-2">
                <Compass className="h-6 w-6 text-orange-500" />
                Où souhaitez-vous voyager ?
              </CardTitle>
              <CardDescription>
                Entrez votre destination de rêve ou utilisez votre position
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-4">
                <Input
                  placeholder="Ex: Paris, France ou Tokyo, Japon"
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                  className="text-lg py-6 border-2 border-gray-200 focus:border-orange-400 rounded-xl"
                />
                
                <Button
                  onClick={handleUseLocation}
                  disabled={loading}
                  variant="outline"
                  className="w-full py-6 text-lg border-2 border-orange-200 hover:border-orange-400 hover:bg-orange-50 rounded-xl"
                >
                  <MapPin className="h-5 w-5 mr-2" />
                  {loading ? "Localisation en cours..." : "Utiliser ma position"}
                </Button>
              </div>
              
              <Button
                onClick={handleContinue}
                className="w-full py-6 text-lg bg-gradient-to-r from-orange-500 to-pink-500 hover:from-orange-600 hover:to-pink-600 border-0 rounded-xl font-semibold"
              >
                Continuer l'aventure
              </Button>
            </CardContent>
          </Card>

          {/* Hero Images Grid */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-12">
            {[
              "https://images.unsplash.com/photo-1614088459293-5669fadc3448?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwxfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
              "https://images.unsplash.com/photo-1584467541268-b040f83be3fd?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwyfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
              "https://images.unsplash.com/photo-1525849306000-cc26ceb5c1d7?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwzfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
              "https://images.unsplash.com/photo-1682685797857-97de838c192e?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHw0fHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85"
            ].map((img, i) => (
              <div key={i} className="relative h-32 rounded-xl overflow-hidden shadow-lg hover:shadow-xl transition-shadow">
                <img
                  src={img}
                  alt={`Destination ${i + 1}`}
                  className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
                />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

const ProfilePage = () => {
  const [profile, setProfile] = useState({
    travelers_count: 2,
    has_children: false,
    interests: []
  });
  const navigate = useNavigate();

  const interestOptions = [
    { id: 'culture', label: 'Culture & Histoire', icon: '🏛️' },
    { id: 'gastronomie', label: 'Gastronomie', icon: '🍴' },
    { id: 'sport', label: 'Sport & Aventure', icon: '⛷️' },
    { id: 'nature', label: 'Nature & Paysages', icon: '🌲' },
    { id: 'détente', label: 'Détente & Spa', icon: '🧘‍♀️' },
    { id: 'vie nocturne', label: 'Vie Nocturne', icon: '🌃' }
  ];

  const handleInterestToggle = (interestId) => {
    setProfile(prev => ({
      ...prev,
      interests: prev.interests.includes(interestId)
        ? prev.interests.filter(id => id !== interestId)
        : [...prev.interests, interestId]
    }));
  };

  const handleSubmit = () => {
    if (profile.interests.length === 0) {
      toast.error("Veuillez sélectionner au moins un centre d'intérêt");
      return;
    }
    localStorage.setItem('triptease_profile', JSON.stringify(profile));
    navigate('/results');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-100 via-pink-50 to-purple-100">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-gray-800 mb-2">Parlez-nous de vous</h1>
            <p className="text-gray-600">Personnalisons votre expérience de voyage</p>
          </div>

          <Card className="shadow-2xl border-0 bg-white/80 backdrop-blur-sm">
            <CardContent className="p-8 space-y-8">
              {/* Travelers Count */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <Users className="h-5 w-5 text-orange-500" />
                  Nombre de voyageurs
                </h3>
                <div className="grid grid-cols-4 gap-3">
                  {[1, 2, 3, '4+'].map((count) => (
                    <Button
                      key={count}
                      variant={profile.travelers_count === count ? "default" : "outline"}
                      onClick={() => setProfile(prev => ({ ...prev, travelers_count: count }))}
                      className={`py-6 ${profile.travelers_count === count ? 'bg-orange-500 hover:bg-orange-600' : 'hover:bg-orange-50'} rounded-xl`}
                    >
                      {count}
                    </Button>
                  ))}
                </div>
              </div>

              {/* Children */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <Baby className="h-5 w-5 text-orange-500" />
                  Voyagez-vous avec des enfants ?
                </h3>
                <div className="grid grid-cols-2 gap-3">
                  <Button
                    variant={profile.has_children ? "default" : "outline"}
                    onClick={() => setProfile(prev => ({ ...prev, has_children: true }))}
                    className={`py-6 ${profile.has_children ? 'bg-orange-500 hover:bg-orange-600' : 'hover:bg-orange-50'} rounded-xl`}
                  >
                    Oui
                  </Button>
                  <Button
                    variant={!profile.has_children ? "default" : "outline"}
                    onClick={() => setProfile(prev => ({ ...prev, has_children: false }))}
                    className={`py-6 ${!profile.has_children ? 'bg-orange-500 hover:bg-orange-600' : 'hover:bg-orange-50'} rounded-xl`}
                  >
                    Non
                  </Button>
                </div>
              </div>

              {/* Interests */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <Star className="h-5 w-5 text-orange-500" />
                  Centres d'intérêt (sélection multiple)
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {interestOptions.map((interest) => (
                    <Button
                      key={interest.id}
                      variant={profile.interests.includes(interest.id) ? "default" : "outline"}
                      onClick={() => handleInterestToggle(interest.id)}
                      className={`py-6 text-left justify-start ${
                        profile.interests.includes(interest.id) 
                          ? 'bg-orange-500 hover:bg-orange-600' 
                          : 'hover:bg-orange-50'
                      } rounded-xl`}
                    >
                      <span className="mr-3 text-xl">{interest.icon}</span>
                      {interest.label}
                    </Button>
                  ))}
                </div>
              </div>

              <Button
                onClick={handleSubmit}
                className="w-full py-6 text-lg bg-gradient-to-r from-orange-500 to-pink-500 hover:from-orange-600 hover:to-pink-600 border-0 rounded-xl font-semibold"
              >
                Découvrir mes activités
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

const ResultsPage = () => {
  const [activities, setActivities] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [mapCenter, setMapCenter] = useState([48.8566, 2.3522]); // Paris default
  const navigate = useNavigate();

  const userSession = getUserSession();

  useEffect(() => {
    loadActivities();
    loadFavorites();
  }, []);

  const loadActivities = async () => {
    try {
      const destination = localStorage.getItem('triptease_destination');
      const profileStr = localStorage.getItem('triptease_profile');
      
      if (!destination || !profileStr) {
        navigate('/');
        return;
      }

      const profile = JSON.parse(profileStr);
      
      // Convert "4+" to integer 4 for backend compatibility
      const sanitizedProfile = {
        ...profile,
        travelers_count: profile.travelers_count === '4+' ? 4 : profile.travelers_count
      };
      
      const response = await axios.post(`${API}/generate-activities`, {
        destination,
        profile: sanitizedProfile
      });

      setActivities(response.data.activities);
      
      // Set map center to first activity location
      if (response.data.activities.length > 0) {
        setMapCenter(response.data.activities[0].coordinates);
      }
    } catch (error) {
      console.error('Error loading activities:', error);
      toast.error("Erreur lors du chargement des activités");
    } finally {
      setLoading(false);
    }
  };

  const loadFavorites = async () => {
    try {
      const response = await axios.get(`${API}/favorites/${userSession}`);
      setFavorites(response.data.favorites);
    } catch (error) {
      console.error('Error loading favorites:', error);
    }
  };

  const toggleFavorite = async (activityId) => {
    try {
      const isFavorite = favorites.includes(activityId);
      
      if (isFavorite) {
        await axios.delete(`${API}/favorites/${activityId}?user_session=${userSession}`);
        setFavorites(prev => prev.filter(id => id !== activityId));
        toast.success("Retiré des favoris");
      } else {
        await axios.post(`${API}/favorites/${activityId}?user_session=${userSession}`);
        setFavorites(prev => [...prev, activityId]);
        toast.success("Ajouté aux favoris");
      }
    } catch (error) {
      console.error('Error toggling favorite:', error);
      toast.error("Erreur lors de la mise à jour");
    }
  };

  const getCategoryColor = (category) => {
    const colors = {
      culture: 'bg-blue-100 text-blue-800',
      gastronomie: 'bg-red-100 text-red-800',
      sport: 'bg-green-100 text-green-800',
      nature: 'bg-emerald-100 text-emerald-800',
      détente: 'bg-purple-100 text-purple-800',
      'vie nocturne': 'bg-yellow-100 text-yellow-800'
    };
    return colors[category] || 'bg-gray-100 text-gray-800';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-orange-100 via-pink-50 to-purple-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-orange-500 mx-auto mb-4"></div>
          <p className="text-lg text-gray-600">Génération de vos activités personnalisées...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-100 via-pink-50 to-purple-100">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">Vos activités personnalisées</h1>
          <p className="text-gray-600">
            {localStorage.getItem('triptease_destination')} • {activities.length} activités trouvées
          </p>
          <Button
            onClick={() => navigate('/')}
            variant="outline"
            className="mt-4 hover:bg-orange-50 border-orange-200"
          >
            Nouvelle recherche
          </Button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Activities List */}
          <div className="lg:col-span-2 space-y-6">
            {activities.map((activity) => (
              <Card key={activity.id} className="shadow-xl border-0 bg-white/90 backdrop-blur-sm overflow-hidden">
                <div className="flex">
                  <div className="w-48 h-48 flex-shrink-0">
                    <img
                      src={activity.image_url}
                      alt={activity.title}
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <div className="flex-1 p-6">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <h3 className="text-xl font-bold text-gray-800 mb-1">{activity.title}</h3>
                        <Badge className={`${getCategoryColor(activity.category)} mb-2`}>
                          {activity.category}
                        </Badge>
                      </div>
                      <Button
                        onClick={() => toggleFavorite(activity.id)}
                        variant="ghost"
                        className="p-2 hover:bg-red-50"
                      >
                        <Heart
                          className={`h-6 w-6 ${
                            favorites.includes(activity.id) 
                              ? 'fill-red-500 text-red-500' 
                              : 'text-gray-400'
                          }`}
                        />
                      </Button>
                    </div>
                    <p className="text-gray-600 mb-3">{activity.description}</p>
                    <div className="flex items-center text-sm text-gray-500">
                      <MapPin className="h-4 w-4 mr-1" />
                      {activity.distance_from_center} km du centre-ville
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>

          {/* Map */}
          <div className="lg:col-span-1">
            <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-sm sticky top-8">
              <CardHeader>
                <CardTitle className="text-lg">Localisation des activités</CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <div className="h-96 rounded-b-lg overflow-hidden">
                  <MapContainer
                    center={mapCenter}
                    zoom={12}
                    className="h-full w-full"
                  >
                    <TileLayer
                      url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                      attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    />
                    {activities.map((activity) => (
                      <Marker key={activity.id} position={activity.coordinates}>
                        <Popup>
                          <div className="text-center">
                            <h4 className="font-semibold">{activity.title}</h4>
                            <p className="text-sm text-gray-600">{activity.category}</p>
                          </div>
                        </Popup>
                      </Marker>
                    ))}
                  </MapContainer>
                </div>
              </CardContent>
            </Card>

            {/* Favorites Summary */}
            {favorites.length > 0 && (
              <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-sm mt-6">
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Heart className="h-5 w-5 text-red-500" />
                    Mes favoris ({favorites.length})
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {activities
                      .filter(activity => favorites.includes(activity.id))
                      .map(activity => (
                        <div key={activity.id} className="text-sm text-gray-600 flex items-center gap-2">
                          <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                          {activity.title}
                        </div>
                      ))
                    }
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/results" element={<ResultsPage />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;