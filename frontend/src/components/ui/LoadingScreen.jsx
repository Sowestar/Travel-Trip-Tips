import React, { useEffect, useState, useRef } from 'react';
import { useTranslation } from 'react-i18next';

/**
 * LoadingScreen - Écran de chargement immersif
 * 
 * États : "video" → "carousel" → "ready"
 * 
 * Comportement :
 * - Détection continent instantanée
 * - Vidéo démarre en < 200ms avec preload
 * - Fond bleu si vidéo pas prête
 * - Fallback carrousel si autoplay bloqué (< 1s)
 * - Transitions fluides entre états
 */

// Mapping continent → vidéo Cloudinary
const CONTINENT_VIDEOS = {
  'Europe': 'https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/europe.mp4',
  'America': 'https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/america.mp4',
  'Asia': 'https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/asia.mp4',
  'Oceania': 'https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/oceania.mp4',
  'Africa': 'https://res.cloudinary.com/dtzdckq9h/video/upload/loading_globes/africa.mp4'
};

// Détection continent ultra-rapide (< 50ms)
const detectContinent = (destination) => {
  if (!destination) return 'Europe';
  
  const dest = destination.toLowerCase();
  
  // Europe
  if (dest.includes('france') || dest.includes('paris') || dest.includes('lyon') ||
      dest.includes('germany') || dest.includes('berlin') || dest.includes('munich') ||
      dest.includes('italy') || dest.includes('rome') || dest.includes('milan') ||
      dest.includes('spain') || dest.includes('madrid') || dest.includes('barcelona') ||
      dest.includes('uk') || dest.includes('london') || dest.includes('manchester') ||
      dest.includes('portugal') || dest.includes('lisbon') ||
      dest.includes('greece') || dest.includes('athens') ||
      dest.includes('netherlands') || dest.includes('amsterdam') ||
      dest.includes('belgium') || dest.includes('brussels') ||
      dest.includes('switzerland') || dest.includes('zurich') ||
      dest.includes('austria') || dest.includes('vienna') ||
      dest.includes('poland') || dest.includes('warsaw')) {
    return 'Europe';
  }
  
  // Asia
  if (dest.includes('japan') || dest.includes('tokyo') || dest.includes('osaka') ||
      dest.includes('china') || dest.includes('beijing') || dest.includes('shanghai') ||
      dest.includes('korea') || dest.includes('seoul') ||
      dest.includes('thailand') || dest.includes('bangkok') ||
      dest.includes('vietnam') || dest.includes('hanoi') ||
      dest.includes('singapore') ||
      dest.includes('india') || dest.includes('delhi') || dest.includes('mumbai') ||
      dest.includes('indonesia') || dest.includes('jakarta') ||
      dest.includes('malaysia') || dest.includes('kuala lumpur') ||
      dest.includes('philippines') || dest.includes('manila') ||
      dest.includes('hong kong') || dest.includes('taiwan') || dest.includes('dubai') ||
      dest.includes('israel') || dest.includes('tel aviv') || dest.includes('turkey') || dest.includes('istanbul')) {
    return 'Asia';
  }
  
  // America
  if (dest.includes('usa') || dest.includes('united states') || dest.includes('new york') || dest.includes('los angeles') ||
      dest.includes('canada') || dest.includes('toronto') || dest.includes('montreal') ||
      dest.includes('mexico') || dest.includes('mexico city') ||
      dest.includes('brazil') || dest.includes('rio') || dest.includes('sao paulo') ||
      dest.includes('argentina') || dest.includes('buenos aires') ||
      dest.includes('chile') || dest.includes('santiago') ||
      dest.includes('colombia') || dest.includes('bogota') ||
      dest.includes('peru') || dest.includes('lima')) {
    return 'America';
  }
  
  // Oceania
  if (dest.includes('australia') || dest.includes('sydney') || dest.includes('melbourne') ||
      dest.includes('new zealand') || dest.includes('auckland')) {
    return 'Oceania';
  }
  
  // Africa
  if (dest.includes('egypt') || dest.includes('cairo') ||
      dest.includes('morocco') || dest.includes('marrakech') ||
      dest.includes('south africa') || dest.includes('cape town') ||
      dest.includes('kenya') || dest.includes('nairobi') ||
      dest.includes('tunisia') || dest.includes('tunis')) {
    return 'Africa';
  }
  
  // Default
  return 'Europe';
};

const LoadingScreen = ({ 
  destination, 
  progress = 0,
  onTransitionToActivities 
}) => {
  const { t } = useTranslation();
  
  // États
  const [loadingState, setLoadingState] = useState('video'); // "video" | "carousel" | "ready"
  const [videoUrl, setVideoUrl] = useState(null);
  const [videoReady, setVideoReady] = useState(false);
  const [carouselImages, setCarouselImages] = useState([]);
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  
  const videoRef = useRef(null);
  const autoplayFailedRef = useRef(false);
  const carouselIntervalRef = useRef(null);
  
  // Détection continent + chargement vidéo IMMÉDIAT
  useEffect(() => {
    const continent = detectContinent(destination);
    const url = CONTINENT_VIDEOS[continent] || CONTINENT_VIDEOS['Europe'];
    
    console.log(`🌍 Continent détecté: ${continent} en < 50ms`);
    console.log(`🎬 URL vidéo: ${url}`);
    
    setVideoUrl(url);
  }, [destination]);
  
  // Préchargement carrousel en arrière-plan + image de fond immédiate
  useEffect(() => {
    // Image de fond générique IMMÉDIATE pour éviter écran bleu
    const continent = detectContinent(destination);
    const defaultImage = {
      url: `https://source.unsplash.com/1920x1080/?travel,${continent}`,
      color: '#1a1a2e',
      description: destination
    };
    setCarouselImages([defaultImage]);
    
    const loadCarousel = async () => {
      try {
        const API = process.env.REACT_APP_BACKEND_URL || '';
        const language = localStorage.getItem('language') || 'fr';
        
        const response = await fetch(
          `${API}/api/loading-intelligence?city=${encodeURIComponent(destination)}&language=${language}`,
          { timeout: 10000 }
        );
        
        if (response.ok) {
          const data = await response.json();
          if (data.photos && data.photos.length > 0) {
            console.log(`📸 Carrousel préchargé: ${data.photos.length} photos`);
            setCarouselImages(data.photos);
          }
        }
      } catch (error) {
        console.warn('⚠️ Erreur préchargement carrousel:', error);
        // Garder l'image par défaut
      }
    };
    
    loadCarousel();
  }, [destination]);
  
  // Gestion événements vidéo
  useEffect(() => {
    const video = videoRef.current;
    if (!video || !videoUrl) return;
    
    const handleCanPlay = () => {
      console.log('✅ Vidéo prête à jouer');
      setVideoReady(true);
      
      // Tenter lecture
      const playPromise = video.play();
      if (playPromise !== undefined) {
        playPromise
          .then(() => {
            console.log('▶️ Vidéo en lecture');
          })
          .catch((error) => {
            console.warn('⚠️ Autoplay bloqué:', error.name);
            autoplayFailedRef.current = true;
            // Fallback immédiat vers carrousel
            setTimeout(() => {
              if (loadingState === 'video') {
                console.log('📸 Bascule vers carrousel (autoplay bloqué)');
                setLoadingState('carousel');
              }
            }, 100);
          });
      }
    };
    
    const handleEnded = () => {
      console.log('🎬 Vidéo terminée → transition carrousel');
      setLoadingState('carousel');
    };
    
    const handleError = (e) => {
      console.error('❌ Erreur vidéo:', e);
      autoplayFailedRef.current = true;
      setLoadingState('carousel');
    };
    
    video.addEventListener('canplay', handleCanPlay);
    video.addEventListener('ended', handleEnded);
    video.addEventListener('error', handleError);
    
    // Timeout sécurité: si vidéo ne démarre pas → carrousel
    // 500ms sur mobile (autoplay souvent bloqué), 1000ms sur desktop
    const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
    const fallbackDelay = isMobile ? 500 : 1000;
    
    const fallbackTimer = setTimeout(() => {
      if (loadingState === 'video' && !videoReady) {
        console.log(`⏱️ Timeout vidéo (${fallbackDelay}ms) → carrousel`);
        setLoadingState('carousel');
      }
    }, fallbackDelay);
    
    return () => {
      video.removeEventListener('canplay', handleCanPlay);
      video.removeEventListener('ended', handleEnded);
      video.removeEventListener('error', handleError);
      clearTimeout(fallbackTimer);
    };
  }, [videoUrl, loadingState, videoReady]);
  
  // Rotation carrousel
  useEffect(() => {
    if (loadingState === 'carousel' && carouselImages.length > 1) {
      carouselIntervalRef.current = setInterval(() => {
        setCurrentImageIndex((prev) => (prev + 1) % carouselImages.length);
      }, 3000);
      
      return () => {
        if (carouselIntervalRef.current) {
          clearInterval(carouselIntervalRef.current);
        }
      };
    }
  }, [loadingState, carouselImages]);
  
  // Détection activités prêtes (via progress)
  useEffect(() => {
    if (progress >= 100 && loadingState === 'carousel') {
      console.log('✅ Activités prêtes → transition finale');
      setTimeout(() => {
        setLoadingState('ready');
        if (onTransitionToActivities) {
          onTransitionToActivities();
        }
      }, 300);
    }
  }, [progress, loadingState, onTransitionToActivities]);
  
  const currentImage = carouselImages[currentImageIndex] || { url: '', color: '#1a1a2e' };
  
  // 🔍 DEBUG: Log état pour troubleshooting
  console.log('🔍 LoadingScreen state:', {
    loadingState,
    videoUrl: videoUrl ? 'SET' : 'NULL',
    videoReady,
    carouselImagesCount: carouselImages.length,
    currentImageUrl: currentImage.url ? 'SET' : 'EMPTY',
    progress
  });
  
  // 🔧 FORCE DISPLAY: Log to see if component renders at all
  console.log('🎬 LoadingScreen RENDERING - Component mounted and executing return statement');
  
  return (
    <div 
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{
        backgroundColor: currentImage.color || '#1a1a2e',
        transition: 'background-color 0.5s ease'
      }}
      data-testid="loading-screen-visible"
    >
      {/* 🔧 DEBUG: Show current state in top corner */}
      <div 
        className="absolute top-10 left-10 z-50 bg-black bg-opacity-80 text-white p-4 text-xl font-mono"
        style={{ 
          border: '3px solid yellow',
          minWidth: '300px'
        }}
      >
        <div>STATE: {loadingState}</div>
        <div>VIDEO URL: {videoUrl ? 'YES' : 'NO'}</div>
        <div>VIDEO READY: {videoReady ? 'YES' : 'NO'}</div>
        <div>PROGRESS: {progress}%</div>
      </div>

      {/* 🔧 FORCE DISPLAY: Show both video and carousel divs ALWAYS */}
      <div 
        className="absolute inset-0 z-0"
        style={{
          opacity: loadingState === 'video' ? 1 : 0,
          transition: 'opacity 0.3s ease',
          backgroundColor: '#00FF00', // GREEN
          pointerEvents: 'none'
        }}
      >
        <div className="absolute top-1/4 left-1/2 transform -translate-x-1/2 text-white text-4xl font-bold bg-black bg-opacity-50 p-4 z-10">
          VIDEO DIV - State: {loadingState}
        </div>
        
        {videoUrl && (
          <video
            ref={videoRef}
            className="w-full h-full object-cover"
            muted
            playsInline
            autoPlay
            preload="auto"
            webkit-playsinline="true"
            x5-playsinline="true"
            x5-video-player-type="h5"
            x5-video-player-fullscreen="false"
          >
            <source src={videoUrl} type="video/mp4" />
          </video>
        )}
        <div className="absolute inset-0 bg-black bg-opacity-20"></div>
      </div>
      
      <div 
        className="absolute inset-0 z-0 bg-cover bg-center"
        style={{
          opacity: loadingState === 'carousel' ? 1 : 0,
          backgroundImage: currentImage.url ? `url(${currentImage.url})` : 'none',
          backgroundColor: '#FF00FF', // MAGENTA
          animation: loadingState === 'carousel' ? 'fadeIn 0.3s ease' : 'none',
          pointerEvents: 'none'
        }}
      >
        <div className="absolute inset-0 bg-black bg-opacity-30 backdrop-blur-sm"></div>
        
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-white text-4xl font-bold bg-black bg-opacity-50 p-4">
          CAROUSEL DIV - State: {loadingState}
        </div>
      </div>

      {/* OLD CONDITIONAL CODE - REMOVED */}
      {/* {loadingState === 'video' && (
        <div 
          className="absolute inset-0 z-0"
          style={{
            opacity: 1,
            transition: 'opacity 0.3s ease',
            backgroundColor: '#00FF00' // 🔧 DEBUG: Vert ultra visible pour tester
          }}
        >
          {/* 🔧 DEBUG: Texte pour confirmer que vidéo div est rendue */}
          <div className="absolute top-1/4 left-1/2 transform -translate-x-1/2 text-white text-4xl font-bold bg-black bg-opacity-50 p-4 z-10">
            VIDEO DIV ACTIF
          </div>
          
          {videoUrl && (
            <video
              ref={videoRef}
              className="w-full h-full object-cover"
              muted
              playsInline
              autoPlay
              preload="auto"
              webkit-playsinline="true"
              x5-playsinline="true"
              x5-video-player-type="h5"
              x5-video-player-fullscreen="false"
            >
              <source src={videoUrl} type="video/mp4" />
            </video>
          )}
          <div className="absolute inset-0 bg-black bg-opacity-20"></div>
        </div>
      )}
      
      {/* Carrousel */}
      {loadingState === 'carousel' && (
        <div 
          className="absolute inset-0 z-0 bg-cover bg-center"
          style={{
            backgroundImage: currentImage.url ? `url(${currentImage.url})` : 'none',
            backgroundColor: '#FF00FF', // 🔧 DEBUG: Magenta ultra visible pour tester
            animation: 'fadeIn 0.3s ease'
          }}
        >
          <div className="absolute inset-0 bg-black bg-opacity-30 backdrop-blur-sm"></div>
          
          {/* 🔧 DEBUG: Texte pour confirmer que carousel est rendu */}
          <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-white text-4xl font-bold bg-black bg-opacity-50 p-4">
            CAROUSEL ACTIF
          </div>
        </div>
      )}
      
      {/* Overlay contenu */}
      <div className="relative z-10 text-center px-6 max-w-2xl">
        {/* Icône */}
        <span 
          role="img" 
          aria-label="sparkles" 
          className="text-6xl mb-6 inline-block animate-pulse"
          style={{
            border: 'none',
            outline: 'none',
            boxShadow: 'none !important',
            backgroundColor: 'transparent',
            borderColor: 'transparent',
            outlineColor: 'transparent',
            textShadow: 'none'
          }}
        >✨</span>
        
        {/* Titre */}
        <h1 className="text-4xl md:text-5xl font-bold text-white mb-4 mt-6">
          {t('loading.exploring')} {destination}...
        </h1>
        
        {/* Message */}
        <p className="text-xl text-white text-opacity-90 mb-8">
          {loadingState === 'video' && t('loading.preparing', { defaultValue: 'Préparation de votre voyage...' })}
          {loadingState === 'carousel' && t('loading.analyzing_experiences', { defaultValue: 'Analyse des meilleures expériences...' })}
        </p>
        
        {/* Barre de progression */}
        <div className="w-full max-w-md mx-auto">
          <div className="h-2 bg-white bg-opacity-20 rounded-full overflow-hidden">
            <div 
              className="h-full bg-gradient-to-r from-blue-400 to-purple-500 transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            >
              <div className="h-full w-full bg-gradient-to-r from-transparent via-white to-transparent opacity-50 animate-shimmer"></div>
            </div>
          </div>
          <p className="text-white text-sm mt-2">{Math.round(progress)}%</p>
        </div>
      </div>
      
      <style jsx>{`
        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }
        
        @keyframes shimmer {
          0% { transform: translateX(-100%); }
          100% { transform: translateX(100%); }
        }
        
        .animate-shimmer {
          animation: shimmer 2s infinite;
        }
        
        /* Force remove all borders and shadows from sparkles icon */
        span[role="img"][aria-label="sparkles"] {
          box-shadow: none !important;
          text-shadow: none !important;
          border: none !important;
          outline: none !important;
          background: transparent !important;
        }
        
        /* Ensure no white flashes during state transitions */
        .absolute.inset-0 {
          background-color: #1a1a2e;
        }
      `}</style>
    </div>
  );
};

export default LoadingScreen;
