import React, { useState, useEffect } from 'react';
import './CityPhotoCarousel.css';

const CityPhotoCarousel = ({ city, isVisible }) => {
  const [currentIndex, setCurrentIndex] = useState(0);
  
  // 10 photos génériques de voyage (Unsplash)
  const photos = [
    'https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=800&q=80',
    'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&q=80',
    'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&q=80',
    'https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=800&q=80',
    'https://images.unsplash.com/photo-1488085061387-422e29b40080?w=800&q=80',
    'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=800&q=80',
    'https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=800&q=80',
    'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=800&q=80',
    'https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=800&q=80',
    'https://images.unsplash.com/photo-1504150558240-0b4fd8946624?w=800&q=80'
  ];

  useEffect(() => {
    if (!isVisible) return;

    const interval = setInterval(() => {
      setCurrentIndex((prev) => (prev + 1) % photos.length);
    }, 2000); // Change toutes les 2 secondes

    return () => clearInterval(interval);
  }, [isVisible, photos.length]);

  if (!isVisible) return null;

  return (
    <div className="carousel-overlay">
      <div className="carousel-container">
        <div className="carousel-header">
          <h2>Préparation de vos activités à {city}...</h2>
          <div className="carousel-loader">
            <div className="spinner"></div>
          </div>
        </div>
        
        <div className="carousel-images">
          {photos.map((photo, index) => (
            <img
              key={index}
              src={photo}
              alt={`Voyage ${index + 1}`}
              className={`carousel-image ${index === currentIndex ? 'active' : ''}`}
            />
          ))}
        </div>
        
        <div className="carousel-dots">
          {photos.map((_, index) => (
            <span
              key={index}
              className={`dot ${index === currentIndex ? 'active' : ''}`}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

export default CityPhotoCarousel;