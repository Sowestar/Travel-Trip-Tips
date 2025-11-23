import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './PhotoCarousel.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/**
 * Carrousel de photos de destination pendant le chargement des activités
 * Affiche 10+ photos de la ville recherchée avec transitions automatiques
 */
const PhotoCarousel = ({ city, isLoading }) => {
  const [photos, setPhotos] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [error, setError] = useState(null);
  const [isTransitioning, setIsTransitioning] = useState(false);

  useEffect(() => {
    if (isLoading && city) {
      fetchDestinationPhotos();
    }
  }, [city, isLoading]);

  useEffect(() => {
    if (photos.length > 0 && isLoading) {
      // Changer de photo toutes les 4 secondes (plus fluide)
      const interval = setInterval(() => {
        setIsTransitioning(true);
        setTimeout(() => {
          setCurrentIndex((prev) => (prev + 1) % photos.length);
          setIsTransitioning(false);
        }, 300); // Durée de la transition fade
      }, 4000);

      return () => clearInterval(interval);
    }
  }, [photos.length, isLoading]);

  const fetchDestinationPhotos = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/destination-photos`, {
        params: {
          city: city,
          count: 12
        }
      });

      if (response.data.success && response.data.photos.length > 0) {
        setPhotos(response.data.photos);
      } else {
        setError('Aucune photo disponible');
      }
    } catch (err) {
      console.error('Error fetching destination photos:', err);
      setError('Erreur lors du chargement des photos');
    }
  };

  if (!isLoading || photos.length === 0) {
    return null;
  }

  const currentPhoto = photos[currentIndex];

  return (
    <div className="photo-carousel">
      <div className="photo-carousel-container">
        {/* Image principale */}
        <div className="photo-carousel-image-wrapper">
          <img
            src={currentPhoto.url}
            alt={currentPhoto.alt || city}
            className={`photo-carousel-image ${isTransitioning ? 'transitioning' : ''}`}
            loading="eager"
          />
          <div className="photo-carousel-overlay"></div>
        </div>

        {/* Informations sur la photo */}
        <div className="photo-carousel-info">
          <div className="photo-carousel-city">{city.split(',')[0]}</div>
          <div className="photo-carousel-photographer">
            📸 {currentPhoto.photographer}
          </div>
        </div>

        {/* Indicateurs de progression */}
        <div className="photo-carousel-indicators">
          {photos.map((_, index) => (
            <div
              key={index}
              className={`photo-carousel-indicator ${
                index === currentIndex ? 'active' : ''
              }`}
              onClick={() => setCurrentIndex(index)}
            />
          ))}
        </div>

        {/* Compteur */}
        <div className="photo-carousel-counter">
          {currentIndex + 1} / {photos.length}
        </div>
      </div>
    </div>
  );
};

export default PhotoCarousel;
