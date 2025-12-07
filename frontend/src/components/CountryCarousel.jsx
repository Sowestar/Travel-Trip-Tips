import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { ChevronLeft, ChevronRight, MapPin } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

/**
 * 🌍 Carrousel d'images par pays
 * 
 * Affiche un carrousel d'images emblématiques pour un pays donné.
 * Utilisé pour les villes hors top 50 où on n'a pas de carrousel spécifique.
 * 
 * @param {string} country - Nom du pays (français ou anglais)
 * @param {string} cityName - Nom de la ville (optionnel, pour l'affichage)
 */
const CountryCarousel = ({ country, cityName }) => {
  const [carousel, setCarousel] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchCarousel = async () => {
      if (!country) {
        setError('No country specified');
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        const response = await axios.get(`${API}/country-carousel/${country}`);
        setCarousel(response.data);
        setError(null);
      } catch (err) {
        console.error('Error loading country carousel:', err);
        setError(err.response?.data?.detail || 'Failed to load carousel');
      } finally {
        setLoading(false);
      }
    };

    fetchCarousel();
  }, [country]);

  const nextImage = () => {
    if (carousel && carousel.images) {
      setCurrentIndex((prev) => (prev + 1) % carousel.images.length);
    }
  };

  const prevImage = () => {
    if (carousel && carousel.images) {
      setCurrentIndex((prev) => (prev - 1 + carousel.images.length) % carousel.images.length);
    }
  };

  const goToImage = (index) => {
    setCurrentIndex(index);
  };

  // Ne rien afficher si erreur ou pas de données
  if (error || !carousel || loading) {
    return null;
  }

  // Badge de priorité
  const getPriorityBadge = (priority) => {
    if (priority === 1) {
      return (
        <span className="inline-flex items-center px-2 py-1 text-xs font-medium bg-gradient-to-r from-yellow-500 to-orange-500 text-white rounded-full">
          ⭐ Prioritaire
        </span>
      );
    } else if (priority === 2) {
      return (
        <span className="inline-flex items-center px-2 py-1 text-xs font-medium bg-blue-500 text-white rounded-full">
          🌍 Top Destination
        </span>
      );
    }
    return null;
  };

  const currentImage = carousel.images[currentIndex];

  return (
    <div className="mb-8 animate-fade-in">
      {/* En-tête */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <MapPin className="h-6 w-6 text-blue-500" />
          <div>
            <h2 className="text-xl font-bold text-gray-900">
              {cityName ? `Explorer ${cityName}` : `Découvrez ${carousel.country}`}
            </h2>
            <p className="text-sm text-gray-600">
              Les lieux emblématiques de {carousel.country}
            </p>
          </div>
        </div>
        {getPriorityBadge(carousel.priority)}
      </div>

      {/* Carrousel */}
      <div className="relative rounded-2xl overflow-hidden shadow-2xl group bg-gray-900">
        {/* Image principale */}
        <div className="relative aspect-[16/9] md:aspect-[21/9]">
          <img
            src={currentImage.url}
            alt={currentImage.title}
            className="w-full h-full object-cover transition-opacity duration-500"
          />
          
          {/* Overlay gradient */}
          <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent" />
          
          {/* Titre de l'image */}
          <div className="absolute bottom-0 left-0 right-0 p-6">
            <div className="flex items-center gap-2 mb-2">
              <span className="px-3 py-1 bg-white/20 backdrop-blur-sm text-white text-xs font-medium rounded-full">
                {currentImage.category}
              </span>
            </div>
            <h3 className="text-white text-2xl md:text-3xl font-bold drop-shadow-lg">
              {currentImage.title}
            </h3>
          </div>
        </div>

        {/* Boutons de navigation */}
        {carousel.images.length > 1 && (
          <>
            <button
              onClick={prevImage}
              className="absolute left-4 top-1/2 -translate-y-1/2 bg-white/90 hover:bg-white text-gray-900 rounded-full p-3 shadow-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 hover:scale-110 transform"
              aria-label="Image précédente"
            >
              <ChevronLeft className="h-6 w-6" />
            </button>
            
            <button
              onClick={nextImage}
              className="absolute right-4 top-1/2 -translate-y-1/2 bg-white/90 hover:bg-white text-gray-900 rounded-full p-3 shadow-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 hover:scale-110 transform"
              aria-label="Image suivante"
            >
              <ChevronRight className="h-6 w-6" />
            </button>
          </>
        )}

        {/* Indicateurs (dots) */}
        {carousel.images.length > 1 && (
          <div className="absolute bottom-20 left-0 right-0 flex justify-center gap-2 px-4">
            {carousel.images.map((_, index) => (
              <button
                key={index}
                onClick={() => goToImage(index)}
                className={`h-2 rounded-full transition-all duration-300 ${
                  index === currentIndex
                    ? 'bg-white w-8'
                    : 'bg-white/50 hover:bg-white/75 w-2'
                }`}
                aria-label={`Aller à l'image ${index + 1}`}
              />
            ))}
          </div>
        )}
      </div>

      {/* Miniatures (optionnel, si plus de 2 images) */}
      {carousel.images.length > 2 && (
        <div className="mt-4 flex gap-2 overflow-x-auto pb-2">
          {carousel.images.map((image, index) => (
            <button
              key={index}
              onClick={() => goToImage(index)}
              className={`relative flex-shrink-0 w-24 h-16 rounded-lg overflow-hidden transition-all duration-300 ${
                index === currentIndex
                  ? 'ring-4 ring-blue-500 scale-105'
                  : 'opacity-60 hover:opacity-100'
              }`}
            >
              <img
                src={image.url}
                alt={image.title}
                className="w-full h-full object-cover"
              />
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

export default CountryCarousel;
