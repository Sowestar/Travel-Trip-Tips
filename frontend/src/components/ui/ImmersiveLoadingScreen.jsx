import React, { useEffect, useState, useRef, useCallback } from 'react';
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
  const hasLoadedPhotos = useRef(false); // Track if photos have been loaded
  const hasInitialized = useRef(false); // Track if component has initialized
  
  // Détection mobile pour ajustements spécifiques
  const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
  
  // Log pour débogage
  useEffect(() => {
    console.log('📱 Mobile Detection:', isMobile ? 'YES' : 'NO');
    console.log('📱 User Agent:', navigator.userAgent);
  }, [isMobile]);

  // Default loading messages (fallback)
  const defaultLoadingMessages = [
    t('loading.searching_activities'),
    t('loading.analyzing_experiences'),
    t('loading.optimizing_results'),
    t('loading.finding_hidden_gems'),
    t('loading.personalizing_recommendations')
  ];

  // Note: Le backend fournit maintenant toutes les photos via le cache pré-configuré
  // Plus besoin de charger des photos supplémentaires en arrière-plan
  
  // Fonction pour charger les photos en arrière-plan (villes rares)
  const fetchPhotosInBackground = useCallback(async (city, language, backendUrl) => {
    try {
      console.log(`📸 Loading photos for rare city: ${city}`);
      
      const response = await axios.get(
        `${backendUrl}/api/pexels/photos`,
        {
          params: {
            query: city,
            count: 8,
            language: language
          },
          timeout: 15000
        }
      );
      
      if (response.data && response.data.photos && response.data.photos.length > 0) {
        const photos = response.data.photos.map(photo => ({
          url: photo.url,
          alt: photo.alt || city,
          source: photo.source || 'pexels',
          color: '#1a1a2e'
        }));
        
        console.log(`✅ Loaded ${photos.length} photos for ${city}`);
        setImages(photos);
        setIsImagesLoaded(true);
      } else {
        console.warn(`⚠️ No photos found for ${city}`);
        setImages([]);
        setIsImagesLoaded(true);
      }
    } catch (error) {
      console.error(`❌ Error loading photos for ${city}:`, error.message);
      setImages([]);
      setIsImagesLoaded(true);
    }
  }, []);

  // Fetch destination images with validation from Loading Intelligence API
  useEffect(() => {
    const fetchLoadingIntelligence = async () => {
      // Guard: ne charger qu'une seule fois
      if (hasInitialized.current || !destination) return;
      
      hasInitialized.current = true;

      try {
        const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';
        const language = localStorage.getItem('language') || 'fr';
        
        console.log(`🔍 Fetching loading intelligence for: ${destination}`);
        
        const response = await axios.get(
          `${BACKEND_URL}/api/loading-intelligence`,
          {
            params: {
              city: destination,
              language: language
            },
            timeout: 30000
          }
        );

        if (response.data && response.data.photos && response.data.photos.length > 0) {
          // Précharger les images pour éviter les "?" sur mobile
          const preloadImage = (url) => {
            return new Promise((resolve) => {
              const img = new Image();
              img.onload = () => resolve({ url, valid: true });
              img.onerror = () => {
                console.warn('❌ Failed to load image:', url);
                resolve({ url, valid: false });
              };
              img.src = url;
              // Timeout après 3 secondes
              setTimeout(() => resolve({ url, valid: false }), 3000);
            });
          };
          
          // Précharger toutes les images en parallèle
          const imagePromises = response.data.photos.map(img => preloadImage(img.url));
          Promise.all(imagePromises).then(results => {
            // Garder seulement les images valides
            const validImages = results
              .filter(result => result.valid)
              .map((result, index) => ({
                url: result.url,
                alt: response.data.photos[index].description || destination,
                source: response.data.photos[index].source,
                color: '#1a1a2e'
              }));
            
            if (validImages.length > 0) {
              console.log(`✅ Preloaded ${validImages.length}/${response.data.photos.length} valid images`);
              setImages(validImages);
            } else {
              console.warn('⚠️ No valid images after preload, using fallback color');
              setImages([{ url: '', alt: destination, color: '#1a1a2e' }]);
            }
            setIsImagesLoaded(true);
          });
          
          // Afficher immédiatement avec toutes les images (validation en cours)
          const fallbackImages = response.data.photos.map(img => ({
            url: img.url,
            alt: img.description || destination,
            source: img.source,
            color: '#1a1a2e'
          }));
          setImages(fallbackImages);
          
          // Vidéo du globe spécifique au continent
          if (response.data.globe_video_url) {
            setGlobeVideoUrl(response.data.globe_video_url);
            setShowVideo(true);
            console.log(`🎬 Globe video loaded: ${response.data.continent} → ${response.data.globe_video_url}`);
            if (isMobile) {
              console.log('📱 Mobile detected: Video will play for 5-6 seconds');
            }
          }
          
          // Messages split-flap type aéroport
          if (response.data.split_flap_messages && response.data.split_flap_messages.length > 0) {
            setLoadingMessages(response.data.split_flap_messages);
          } else {
            setLoadingMessages(defaultLoadingMessages);
          }
          
          console.log(`✅ Loaded ${fallbackImages.length} photos from Loading Intelligence (city-specific cache)`);
          
          // Note : Plus besoin de fetchRealPhotos() car le backend retourne déjà les bonnes photos via le cache
        } else {
          // Si pas de photos du backend, charger en arrière-plan pendant la vidéo
          console.warn('⚠️ No photos in cache, preparing carousel during video...');
          
          // Afficher un message "Préparation en cours..."
          setLoadingMessages([
            t('loading.preparing_destination', { defaultValue: 'Préparation en cours...' }),
            t('loading.loading_photos', { defaultValue: 'Chargement des photos...' }),
            t('loading.almost_ready', { defaultValue: 'Presque prêt...' })
          ]);
          
          // Charger les photos pendant la vidéo (si vidéo présente)
          if (response.data && response.data.globe_video_url) {
            // Vidéo + photos en parallèle
            setGlobeVideoUrl(response.data.globe_video_url);
            setShowVideo(true);
            fetchPhotosInBackground(destination, language, BACKEND_URL);
            if (isMobile) {
              console.log('📱 Mobile detected: Video will play for 5-6 seconds');
            }
          } else {
            // Pas de vidéo : charger carrousel immédiatement
            fetchPhotosInBackground(destination, language, BACKEND_URL);
          }
        }
      } catch (error) {
        console.error('Error fetching loading intelligence:', error);
        // En cas d'erreur, essayer de charger des photos quand même
        const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';
        const language = localStorage.getItem('language') || 'fr';
        fetchPhotosInBackground(destination, language, BACKEND_URL);
        setLoadingMessages(defaultLoadingMessages);
      }
    };

    fetchLoadingIntelligence();
  }, [destination, t, fetchPhotosInBackground]);
  
  // Initialize with default messages if not loaded yet
  useEffect(() => {
    if (loadingMessages.length === 0) {
      setLoadingMessages(defaultLoadingMessages);
    }
  }, [defaultLoadingMessages, loadingMessages.length]);

  // Supprimer cet useEffect car showVideo est déjà mis à true dans fetchLoadingIntelligence

  // Timer de 6 secondes - NE DÉMARRE QUE quand la vidéo est chargée et en lecture (UNE SEULE FOIS)
  useEffect(() => {
    if (videoLoaded && showVideo) {
      console.log('🎬 Video is loaded and playing, starting 6-second timer...');
      const videoTimer = setTimeout(() => {
        console.log('⏰ 6 seconds elapsed, switching to photos');
        setShowVideo(false);
        setVideoLoaded(false); // Reset pour éviter de retriggerer
      }, 6000);
      
      return () => clearTimeout(videoTimer);
    }
  }, [videoLoaded, showVideo]);

  // FALLBACK TIMER: Si la vidéo ne démarre pas, passer au carrousel
  // IMPORTANT: Give React time to mount the video element before starting the timer
  useEffect(() => {
    if (showVideo && !videoLoaded) {
      // Wait 100ms for React to mount the video element
      const mountDelay = setTimeout(() => {
        // Now start the actual fallback timer
        const timeout = isMobile ? 3000 : 4000; // Increased from 1500/2000
        console.log(`⏱️ Starting fallback timer (${timeout}ms)...`);
        
        const fallbackTimer = setTimeout(() => {
          if (!videoLoaded && showVideo) {
            console.warn(`⚠️ Video failed to start after ${timeout}ms, switching to carousel`);
            if (isMobile) {
              console.log('📱 Mobile detected: Autoplay likely blocked, showing carousel');
            }
            setShowVideo(false);
            setVideoLoaded(false);
          }
        }, timeout);
        
        return () => clearTimeout(fallbackTimer);
      }, 100); // Give React 100ms to mount the element
      
      return () => clearTimeout(mountDelay);
    }
  }, [showVideo, videoLoaded, isMobile]);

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

  const currentImage = images[currentImageIndex] || { url: '', alt: '', color: '#1a1a2e' };

  // Debug logs to understand why video doesn't show
  if (globeVideoUrl) {
    console.log('🎬 RENDER CHECK: globeVideoUrl =', globeVideoUrl);
    console.log('🎬 RENDER CHECK: showVideo =', showVideo);
    console.log('🎬 RENDER CHECK: Will render video?', globeVideoUrl && showVideo);
  }

  return (
    <div className="immersive-loading-container">
      {/* Globe Video Background (shown for 6 seconds only, plays ONCE) */}
      {globeVideoUrl && showVideo && (
        <div className="globe-video-container">
          <video
            ref={videoRef}
            autoPlay
            muted
            playsInline
            webkit-playsinline="true"
            x5-playsinline="true"
            preload="auto"
            className="globe-video"
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            onLoadedMetadata={() => {
              // Metadata loaded, try to play immediately
              if (videoRef.current && !videoLoaded) {
                console.log('📹 Video metadata loaded, attempting to play...');
                videoRef.current.muted = true;
                videoRef.current.volume = 0;
                
                const playPromise = videoRef.current.play();
                if (playPromise !== undefined) {
                  playPromise
                    .then(() => {
                      console.log('🎬 Video playing successfully');
                      setVideoLoaded(true);
                    })
                    .catch(error => {
                      console.warn('⚠️ Autoplay prevented:', error.name);
                      // Skip video on autoplay failure (common on iOS)
                      setShowVideo(false);
                      setVideoLoaded(false);
                    });
                }
              }
            }}
            onLoadedData={() => {
              // Data loaded, additional play attempt
              if (videoRef.current && !videoLoaded) {
                console.log('✅ Video data fully loaded');
                videoRef.current.muted = true;
                videoRef.current.volume = 0;
                videoRef.current.play().catch(() => {
                  console.warn('⚠️ Video play failed, switching to carousel');
                  setShowVideo(false);
                  setVideoLoaded(false);
                });
              }
            }}
            onPlaying={() => {
              // Video is actually playing
              if (!videoLoaded) {
                console.log('▶️ Video is now playing');
                setVideoLoaded(true);
              }
            }}
            onCanPlay={() => {
              // Can play handler for additional browser support
              if (videoRef.current && !videoLoaded) {
                videoRef.current.muted = true;
                videoRef.current.volume = 0;
                videoRef.current.play().catch(() => {
                  setShowVideo(false);
                  setVideoLoaded(false);
                });
              }
            }}
            onEnded={() => {
              console.log('🎬 Video ended naturally, switching to photos');
              setShowVideo(false);
              setVideoLoaded(false);
            }}
            onError={(e) => {
              console.error('❌ Error loading video:', e);
              setShowVideo(false);
              setVideoLoaded(false);
            }}
          >
            <source src={globeVideoUrl} type="video/mp4" />
          </video>
          <div className="globe-video-overlay"></div>
        </div>
      )}

      {/* Background Image with Blur (shown after video) */}
      {(!showVideo || !globeVideoUrl) && images.length > 0 && (
        <div 
          className="immersive-loading-background"
          style={{
            backgroundImage: currentImage.url ? `url(${currentImage.url})` : 'none',
            backgroundColor: currentImage.color || '#1a1a2e'
          }}
          onError={(e) => {
            console.warn('⚠️ Image failed to load:', currentImage.url);
            // Fallback to solid color on error
            e.target.style.backgroundImage = 'none';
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
