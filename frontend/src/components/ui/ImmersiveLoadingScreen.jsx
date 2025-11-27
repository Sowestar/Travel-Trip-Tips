import React, { useEffect, useState, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import axios from 'axios';

/**
 * Immersive Loading Screen with Destination Image Carousel
 * Replaces AdSense loading ad with beautiful destination images
 * 
 * Features:
 * - Auto-scrolling destination images from Unsplash
 * - Animated loading messages
 * - Smooth transitions
 * - Progress bar
 * - Fully translated
 */
const ImmersiveLoadingScreen = ({ 
  destination = '', 
  progress = 0,
  onComplete = null
}) => {
  const { t } = useTranslation();
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [images, setImages] = useState([]);
  const [loadingMessage, setLoadingMessage] = useState(0);
  const [isImagesLoaded, setIsImagesLoaded] = useState(false);
  const [loadingMessages, setLoadingMessages] = useState([]);
  const [globeVideoUrl, setGlobeVideoUrl] = useState(null);
  const [showVideo, setShowVideo] = useState(false);
  const [videoLoaded, setVideoLoaded] = useState(false); // Timer ne démarre que quand vidéo est chargée
  const carouselInterval = useRef(null);
  const messageInterval = useRef(null);
  const videoRef = useRef(null);

  // Default loading messages (fallback)
  const defaultLoadingMessages = [
    t('loading.searching_activities'),
    t('loading.analyzing_experiences'),
    t('loading.optimizing_results'),
    t('loading.finding_hidden_gems'),
    t('loading.personalizing_recommendations')
  ];

  // Fallback images for when Unsplash fails or no results
  const getFallbackImages = () => [
    {
      url: 'https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1200&q=80',
      alt: 'Travel destination',
      color: '#4a90e2'
    },
    {
      url: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=80',
      alt: 'Scenic view',
      color: '#e67e22'
    },
    {
      url: 'https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=1200&q=80',
      alt: 'City landscape',
      color: '#3498db'
    },
    {
      url: 'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1200&q=80',
      alt: 'Beach destination',
      color: '#16a085'
    },
    {
      url: 'https://images.unsplash.com/photo-1519904981063-b0cf448d479e?w=1200&q=80',
      alt: 'Mountain view',
      color: '#95a5a6'
    }
  ];

  // Fonction pour charger les vraies photos en arrière-plan
  const fetchRealPhotos = async (destination) => {
    try {
      const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';
      const language = localStorage.getItem('language') || 'fr';
      
      console.log(`🔄 Fetching real photos for: ${destination}`);
      
      const response = await axios.get(
        `${BACKEND_URL}/api/real-photos`,
        {
          params: {
            city: destination,
            language: language
          },
          timeout: 30000
        }
      );

      if (response.data && response.data.photos && response.data.photos.length > 0) {
        const realImages = response.data.photos.map(img => ({
          url: img.url,
          alt: img.description || destination,
          source: img.source,
          color: '#1a1a2e'
        }));
        
        // Remplacer les images de fallback par les vraies photos
        setTimeout(() => {
          setImages(realImages);
          console.log(`✅ Replaced with ${realImages.length} real photos`);
        }, 3000); // Attendre 3 secondes pour laisser la vidéo jouer
      }
    } catch (error) {
      console.error('Error fetching real photos:', error);
      // Garder les images de fallback en cas d'erreur
    }
  };

  // Fetch destination images with validation from Loading Intelligence API
  useEffect(() => {
    const fetchLoadingIntelligence = async () => {
      if (!destination) return;

      try {
        const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';
        const language = localStorage.getItem('language') || 'fr';
        
        // Vérifier que destination n'est pas vide
        if (!destination || destination === '') {
          console.error('❌ Destination is empty! Cannot fetch loading intelligence');
          setImages(getFallbackImages());
          setLoadingMessages(defaultLoadingMessages);
          setIsImagesLoaded(true);
          return;
        }
        
        console.log(`🔍 Fetching loading intelligence for: ${destination}`);
        
        const response = await axios.get(
          `${BACKEND_URL}/api/loading-intelligence`,
          {
            params: {
              city: destination,
              language: language
            },
            timeout: 30000 // Augmenter à 30 secondes
          }
        );

        if (response.data && response.data.photos && response.data.photos.length > 0) {
          // Images de fallback initiales (affichage immédiat)
          const fallbackImages = response.data.photos.map(img => ({
            url: img.url,
            alt: img.description || destination,
            source: img.source,
            color: '#1a1a2e'
          }));
          setImages(fallbackImages);
          setIsImagesLoaded(true);
          
          // Vidéo du globe spécifique au continent
          if (response.data.globe_video_url) {
            setGlobeVideoUrl(response.data.globe_video_url);
            setShowVideo(true);
            console.log(`🎬 Globe video loaded: ${response.data.continent} → ${response.data.globe_video_url}`);
          }
          
          // Messages split-flap type aéroport
          if (response.data.split_flap_messages && response.data.split_flap_messages.length > 0) {
            setLoadingMessages(response.data.split_flap_messages);
          } else {
            setLoadingMessages(defaultLoadingMessages);
          }
          
          console.log(`✅ Loaded ${fallbackImages.length} fallback photos + ${response.data.split_flap_messages?.length || 0} messages from Loading Intelligence`);
          
          // 🔄 CHARGER LES VRAIES PHOTOS EN ARRIÈRE-PLAN (pendant que la vidéo joue)
          fetchRealPhotos(destination);
        } else {
          // Fallback to generic travel images
          setImages(getFallbackImages());
          setLoadingMessages(defaultLoadingMessages);
          setIsImagesLoaded(true);
        }
      } catch (error) {
        console.error('Error fetching loading intelligence:', error);
        setImages(getFallbackImages());
        setLoadingMessages(defaultLoadingMessages);
        setIsImagesLoaded(true);
      }
    };

    fetchLoadingIntelligence();
  }, [destination]);
  
  // Initialize with default messages if not loaded yet
  useEffect(() => {
    if (loadingMessages.length === 0) {
      setLoadingMessages(defaultLoadingMessages);
    }
  }, [defaultLoadingMessages, loadingMessages.length]);

  // Fallback images for when Unsplash fails or no results
  const getFallbackImages = () => [
    {
      url: 'https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1200&q=80',
      alt: 'Travel destination',
      color: '#4a90e2'
    },
    {
      url: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=80',
      alt: 'Scenic view',
      color: '#e67e22'
    },
    {
      url: 'https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=1200&q=80',
      alt: 'City landscape',
      color: '#3498db'
    },
    {
      url: 'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1200&q=80',
      alt: 'Beach destination',
      color: '#16a085'
    },
    {
      url: 'https://images.unsplash.com/photo-1519904981063-b0cf448d479e?w=1200&q=80',
      alt: 'Mountain view',
      color: '#95a5a6'
    }
  ];

  // Fonction pour charger les vraies photos en arrière-plan
  const fetchRealPhotos = async (destination) => {
    try {
      const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';
      const language = localStorage.getItem('language') || 'fr';
      
      console.log(`🔄 Fetching real photos for: ${destination}`);
      
      const response = await axios.get(
        `${BACKEND_URL}/api/real-photos`,
        {
          params: {
            city: destination,
            language: language
          },
          timeout: 30000
        }
      );

      if (response.data && response.data.photos && response.data.photos.length > 0) {
        const realImages = response.data.photos.map(img => ({
          url: img.url,
          alt: img.description || destination,
          source: img.source,
          color: '#1a1a2e'
        }));
        
        // Remplacer les images de fallback par les vraies photos
        setTimeout(() => {
          setImages(realImages);
          console.log(`✅ Replaced with ${realImages.length} real photos`);
        }, 3000); // Attendre 3 secondes pour laisser la vidéo jouer
      }
    } catch (error) {
      console.error('Error fetching real photos:', error);
      // Garder les images de fallback en cas d'erreur
    }
  };

  // Afficher la vidéo dès que l'URL est disponible
  useEffect(() => {
    if (globeVideoUrl && !showVideo) {
      console.log('🎬 Globe video URL available, showing video element...');
      setShowVideo(true);
    }
  }, [globeVideoUrl]);

  // Timer de 6 secondes - NE DÉMARRE QUE quand la vidéo est chargée et en lecture
  useEffect(() => {
    if (videoLoaded) {
      console.log('🎬 Video is loaded and playing, starting 6-second timer...');
      const videoTimer = setTimeout(() => {
        console.log('⏰ 6 seconds elapsed, switching to photos');
        setShowVideo(false);
      }, 6000); // Réduit de 8s à 6s
      
      return () => clearTimeout(videoTimer);
    }
  }, [videoLoaded]);

  // Auto-scroll images (only when not showing video)
  useEffect(() => {
    if (images.length === 0 || showVideo) return;

    carouselInterval.current = setInterval(() => {
      setCurrentImageIndex((prev) => (prev + 1) % images.length);
    }, 3000); // Change image every 3 seconds

    return () => {
      if (carouselInterval.current) {
        clearInterval(carouselInterval.current);
      }
    };
  }, [images, showVideo]);

  // Rotate loading messages
  useEffect(() => {
    messageInterval.current = setInterval(() => {
      setLoadingMessage((prev) => (prev + 1) % loadingMessages.length);
    }, 2500); // Change message every 2.5 seconds

    return () => {
      if (messageInterval.current) {
        clearInterval(messageInterval.current);
      }
    };
  }, [loadingMessages.length]);

  // Cleanup on unmount or completion
  useEffect(() => {
    if (progress >= 100 && onComplete) {
      const timer = setTimeout(() => {
        onComplete();
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [progress, onComplete]);

  const currentImage = images[currentImageIndex] || getFallbackImages()[0];

  return (
    <div className="immersive-loading-container">
      {/* Globe Video Background (shown first 8 seconds) */}
      {globeVideoUrl && showVideo && (
        <div className="globe-video-container">
          <video
            ref={videoRef}
            autoPlay
            muted
            loop
            playsInline
            className="globe-video"
            onLoadedData={() => {
              console.log('✅ Globe video loaded and playing');
              setVideoLoaded(true); // Démarrer le timer maintenant
            }}
            onError={(e) => {
              console.error('❌ Error loading video:', e);
              setShowVideo(false); // Passer aux photos si erreur
            }}
          >
            <source src={globeVideoUrl} type="video/mp4" />
          </video>
          <div className="globe-video-overlay"></div>
        </div>
      )}

      {/* Background Image with Blur (shown after video) */}
      {(!showVideo || !globeVideoUrl) && (
        <div 
          className="immersive-loading-background"
          style={{
            backgroundImage: `url(${currentImage.url})`,
            backgroundColor: currentImage.color
          }}
        >
          <div className="immersive-loading-overlay"></div>
        </div>
      )}

      {/* Content */}
      <div className="immersive-loading-content">
        {/* Destination Title */}
        <div className="immersive-loading-title">
          <div className="loading-icon">✨</div>
          <h1>{t('loading.exploring')} {destination}...</h1>
        </div>

        {/* Rotating Loading Message */}
        <div className="immersive-loading-message">
          <p key={loadingMessage} className="fade-in">
            {loadingMessages[loadingMessage]}
          </p>
        </div>

        {/* Progress Bar */}
        <div className="immersive-loading-progress">
          <div className="progress-bar-container">
            <div 
              className="progress-bar-fill"
              style={{ width: `${progress}%` }}
            >
              <div className="progress-bar-shimmer"></div>
            </div>
          </div>
          <p className="progress-text">{Math.round(progress)}%</p>
        </div>

        {/* Image Attribution (subtle) */}
        {currentImage.photographer && (
          <div className="image-attribution">
            Photo by {currentImage.photographer}
          </div>
        )}

        {/* Animated Dots */}
        <div className="loading-dots">
          <span className="dot dot-1"></span>
          <span className="dot dot-2"></span>
          <span className="dot dot-3"></span>
        </div>
      </div>

      {/* CSS Styles */}
      <style jsx>{`
        .immersive-loading-container {
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          width: 100vw;
          height: 100vh;
          z-index: 9999;
          display: flex;
          align-items: center;
          justify-content: center;
          overflow: hidden;
        }

        .globe-video-container {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          width: 100%;
          height: 100%;
          animation: fadeIn 1s ease-in;
        }

        .globe-video {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .globe-video-overlay {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: linear-gradient(
            180deg,
            rgba(0, 0, 0, 0.4) 0%,
            rgba(0, 0, 0, 0.5) 50%,
            rgba(0, 0, 0, 0.7) 100%
          );
        }

        @keyframes fadeIn {
          from {
            opacity: 0;
          }
          to {
            opacity: 1;
          }
        }

        .immersive-loading-background {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background-size: cover;
          background-position: center;
          animation: zoomIn 20s ease-in-out infinite alternate;
          transition: background-image 1s ease-in-out;
        }

        @keyframes zoomIn {
          0% {
            transform: scale(1);
          }
          100% {
            transform: scale(1.1);
          }
        }

        .immersive-loading-overlay {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: linear-gradient(
            180deg,
            rgba(0, 0, 0, 0.3) 0%,
            rgba(0, 0, 0, 0.6) 50%,
            rgba(0, 0, 0, 0.8) 100%
          );
          backdrop-filter: blur(2px);
        }

        .immersive-loading-content {
          position: relative;
          z-index: 2;
          text-align: center;
          color: white;
          max-width: 600px;
          padding: 2rem;
          animation: fadeInUp 1s ease-out;
        }

        @keyframes fadeInUp {
          from {
            opacity: 0;
            transform: translateY(30px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .immersive-loading-title {
          margin-bottom: 2rem;
        }

        .loading-icon {
          font-size: 4rem;
          margin-bottom: 1rem;
          animation: pulse 2s ease-in-out infinite;
        }

        @keyframes pulse {
          0%, 100% {
            transform: scale(1);
            opacity: 1;
          }
          50% {
            transform: scale(1.1);
            opacity: 0.8;
          }
        }

        .immersive-loading-title h1 {
          font-size: 2.5rem;
          font-weight: 700;
          text-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
          margin: 0;
          line-height: 1.2;
        }

        @media (max-width: 768px) {
          .immersive-loading-title h1 {
            font-size: 1.8rem;
          }
        }

        .immersive-loading-message {
          min-height: 60px;
          margin-bottom: 2rem;
          position: relative;
        }

        .immersive-loading-message p {
          font-size: 1.2rem;
          font-weight: 500;
          text-shadow: 0 2px 8px rgba(0, 0, 0, 0.4);
          margin: 0;
          position: absolute;
          width: 100%;
          left: 0;
        }

        .fade-in {
          animation: fadeInMessage 2.5s ease-in-out;
        }

        @keyframes fadeInMessage {
          0% {
            opacity: 0;
            transform: translateY(10px);
          }
          20% {
            opacity: 1;
            transform: translateY(0);
          }
          80% {
            opacity: 1;
            transform: translateY(0);
          }
          100% {
            opacity: 0;
            transform: translateY(-10px);
          }
        }

        .immersive-loading-progress {
          margin-top: 3rem;
        }

        .progress-bar-container {
          width: 100%;
          height: 8px;
          background: rgba(255, 255, 255, 0.2);
          border-radius: 10px;
          overflow: hidden;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
          margin-bottom: 1rem;
        }

        .progress-bar-fill {
          height: 100%;
          background: linear-gradient(
            90deg,
            #3b82f6 0%,
            #8b5cf6 50%,
            #ec4899 100%
          );
          border-radius: 10px;
          transition: width 0.5s ease-out;
          position: relative;
          overflow: hidden;
        }

        .progress-bar-shimmer {
          position: absolute;
          top: 0;
          left: -100%;
          width: 100%;
          height: 100%;
          background: linear-gradient(
            90deg,
            transparent 0%,
            rgba(255, 255, 255, 0.3) 50%,
            transparent 100%
          );
          animation: shimmer 1.5s infinite;
        }

        @keyframes shimmer {
          0% {
            left: -100%;
          }
          100% {
            left: 100%;
          }
        }

        .progress-text {
          font-size: 1.5rem;
          font-weight: 700;
          text-shadow: 0 2px 8px rgba(0, 0, 0, 0.4);
          margin: 0.5rem 0 0 0;
        }

        .image-attribution {
          position: absolute;
          bottom: 1rem;
          right: 1rem;
          font-size: 0.75rem;
          color: rgba(255, 255, 255, 0.6);
          text-shadow: 0 1px 4px rgba(0, 0, 0, 0.5);
        }

        .loading-dots {
          display: flex;
          justify-content: center;
          align-items: center;
          gap: 0.5rem;
          margin-top: 2rem;
        }

        .dot {
          width: 12px;
          height: 12px;
          background: white;
          border-radius: 50%;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
          animation: bounce 1.4s infinite ease-in-out both;
        }

        .dot-1 {
          animation-delay: -0.32s;
        }

        .dot-2 {
          animation-delay: -0.16s;
        }

        @keyframes bounce {
          0%, 80%, 100% {
            transform: scale(0);
            opacity: 0.5;
          }
          40% {
            transform: scale(1);
            opacity: 1;
          }
        }
      `}</style>
    </div>
  );
};

export default ImmersiveLoadingScreen;
