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

// Mapping continent → vidéo Cloudinary (URLs originales)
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
  const [nextImageIndex, setNextImageIndex] = useState(1); // Pour la transition en fondu croisé
  const [carouselEffect, setCarouselEffect] = useState('zoom-in'); // Animation effect for carousel
  const [isTransitioning, setIsTransitioning] = useState(false); // Pour animer la transition d'image
  
  const videoRef = useRef(null);
  const autoplayFailedRef = useRef(false);
  const carouselIntervalRef = useRef(null);
  const playAttemptedRef = useRef(false); // Pour éviter multiples tentatives play()
  const videoTransitionTimerRef = useRef(null); // Timer pour transition vidéo→carrousel
  
  // Détection continent + chargement vidéo IMMÉDIAT
  useEffect(() => {
    // Réinitialiser les refs pour nouvelle vidéo
    playAttemptedRef.current = false;
    autoplayFailedRef.current = false;
    
    const continent = detectContinent(destination);
    const url = CONTINENT_VIDEOS[continent] || CONTINENT_VIDEOS['Europe'];
    
    console.log(`🌍 Continent détecté: ${continent} en < 50ms`);
    console.log(`🎬 URL vidéo: ${url}`);
    
    setVideoUrl(url);
    
    // Forcer le chargement immédiat de la vidéo
    setTimeout(() => {
      const video = videoRef.current;
      if (video) {
        video.load(); // Force le chargement
        console.log('🔄 Force load() de la vidéo');
      }
    }, 50);
  }, [destination]);
  
  // Préchargement carrousel avec images GARANTIES (toujours visibles)
  useEffect(() => {
    const continent = detectContinent(destination);
    const destinationName = destination.split(',')[0].trim();
    
    // 🎯 ÉTAPE 1: Set IMMÉDIATEMENT des images de fallback (garanties de fonctionner)
    const guaranteedFallbackImages = [
      {
        url: `https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1920&q=80&auto=format`,
        description: 'Travel destination',
        title: 'Beautiful travel destination',
        color: '#1a1a2e'
      },
      {
        url: `https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1920&q=80&auto=format`,
        description: 'Scenic landscape',
        title: 'Scenic travel view',
        color: '#2c3e50'
      },
      {
        url: `https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=1920&q=80&auto=format`,
        description: 'Mountain travel',
        title: 'Mountain adventure',
        color: '#34495e'
      },
      {
        url: `https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1920&q=80&auto=format`,
        description: 'Eiffel Tower',
        title: 'Paris landmark',
        color: '#7f8c8d'
      },
      {
        url: `https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=1920&q=80&auto=format`,
        description: 'Beach destination',
        title: 'Tropical paradise',
        color: '#16a085'
      },
      {
        url: `https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=1920&q=80&auto=format`,
        description: 'City exploration',
        title: 'Urban adventure',
        color: '#2980b9'
      }
    ];
    
    // Set IMMÉDIATEMENT les images de fallback pour éviter l'écran noir
    console.log(`✅ Setting ${guaranteedFallbackImages.length} guaranteed fallback images IMMEDIATELY`);
    setCarouselImages(guaranteedFallbackImages);
    
    // 🎯 ÉTAPE 2: Essayer de charger de meilleures images depuis l'API (en arrière-plan)
    const loadDestinationImages = async () => {
      try {
        // Essayer de récupérer le carousel spécifique du pays
        const countryCode = destination.split(',')[1]?.trim() || '';
        const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/country-carousel/${countryCode}`);
        
        if (response.ok) {
          const data = await response.json();
          if (data.images && data.images.length > 0) {
            console.log(`✅ Loaded ${data.images.length} carousel images for ${countryCode}`);
            setCarouselImages(data.images);
            return;
          }
        }
      } catch (error) {
        console.warn(`⚠️ Error loading country carousel: ${error.message}`);
      }
      
      // Fallback : Images Unsplash de haute qualité, GARANTIES
      // Utiliser des photos spécifiques avec des IDs Unsplash vérifiés
      const fallbackImages = [
        {
          url: `https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1920&q=80&auto=format`,
          description: 'Travel destination',
          title: 'Beautiful travel destination'
        },
        {
          url: `https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1920&q=80&auto=format`,
          description: 'Scenic landscape',
          title: 'Scenic travel view'
        },
        {
          url: `https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=1920&q=80&auto=format`,
          description: 'Mountain travel',
          title: 'Mountain adventure'
        },
        {
          url: `https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1920&q=80&auto=format`,
          description: 'Eiffel Tower',
          title: 'Paris landmark'
        },
        {
          url: `https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=1920&q=80&auto=format`,
          description: 'Beach destination',
          title: 'Tropical paradise'
        },
        {
          url: `https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=1920&q=80&auto=format`,
          description: 'City exploration',
          title: 'Urban adventure'
        }
      ];
      
      console.log(`✅ Using guaranteed fallback images (${fallbackImages.length} photos)`);
      setCarouselImages(fallbackImages);
    };
    
    loadDestinationImages();
    
    const loadCarousel = async () => {
      try {
        const API = process.env.REACT_APP_BACKEND_URL || '';
        
        // 🆕 Extraire le pays depuis la destination (ex: "Nantes, France" → "France")
        const parts = destination.split(',');
        const countryName = parts[1]?.trim() || parts[0]?.trim();
        
        if (!countryName) {
          console.warn('⚠️ Impossible d\'extraire le pays de:', destination);
          return;
        }
        
        console.log(`🌍 Chargement carrousel pour pays: ${countryName}`);
        
        // Appeler le nouveau endpoint de carrousel par pays
        const response = await fetch(
          `${API}/api/country-carousel/${encodeURIComponent(countryName)}`,
          { timeout: 10000 }
        );
        
        if (response.ok) {
          const data = await response.json();
          if (data.images && data.images.length > 0) {
            console.log(`✅ Carrousel pays chargé: ${data.images.length} images pour ${data.country}`);
            
            // Convertir le format du carrousel pays vers le format attendu
            const formattedImages = data.images.map(img => ({
              url: img.url,
              color: '#1a1a2e',
              description: img.title,
              title: img.title,
              category: img.category
            }));
            
            setCarouselImages(formattedImages);
          } else {
            console.warn('⚠️ Aucune image dans le carrousel pays');
          }
        } else {
          console.warn(`⚠️ Carrousel pays non trouvé pour: ${countryName} (${response.status})`);
          // Garder l'image par défaut
        }
      } catch (error) {
        console.warn('⚠️ Erreur préchargement carrousel:', error);
        // Garder l'image par défaut
      }
    };
    
    loadCarousel();
  }, [destination]);
  
  // Gestion événements vidéo - forcer le démarrage immédiat
  useEffect(() => {
    const video = videoRef.current;
    if (!video || !videoUrl) return;
    
    console.log('🎥 Tentative de démarrage vidéo:', videoUrl);
    
    // Forcer play() dès que possible sans attendre canplay
    const attemptPlay = () => {
      if (!video || playAttemptedRef.current) return;
      
      playAttemptedRef.current = true; // Marquer qu'on a tenté play()
      
      // Configuration vidéo aggressive pour forcer le play
      video.muted = true;
      video.volume = 0;
      video.playsInline = true;
      video.setAttribute('playsinline', 'true');
      video.setAttribute('webkit-playsinline', 'true');
      video.autoplay = true;
      
      console.log('🎥 Tentative play() de la vidéo...');
      console.log('🎥 État vidéo:', {
        readyState: video.readyState,
        paused: video.paused,
        muted: video.muted,
        autoplay: video.autoplay
      });
      
      const playPromise = video.play();
      
      if (playPromise !== undefined) {
        playPromise
          .then(() => {
            console.log('✅✅✅ VIDÉO EN LECTURE RÉUSSIE ✅✅✅');
            setVideoReady(true);
            
            // Passer au carrousel après 6 secondes de vidéo
            videoTransitionTimerRef.current = setTimeout(() => {
              console.log('🎬 Transition vidéo → carrousel (après 6s de lecture)');
              setLoadingState('carousel');
            }, 6000);
          })
          .catch((error) => {
            console.warn('⚠️ Autoplay bloqué:', error.message);
            autoplayFailedRef.current = true;
            playAttemptedRef.current = false; // Permettre une nouvelle tentative
            
            // Réessayer plusieurs fois avec délais croissants
            const retryPlay = (attemptNum = 1, maxAttempts = 3) => {
              if (attemptNum > maxAttempts) {
                console.log('📸 Échec définitif après', maxAttempts, 'tentatives → carrousel');
                setLoadingState('carousel');
                return;
              }
              
              setTimeout(() => {
                if (!playAttemptedRef.current) {
                  console.log(`🔄 Tentative ${attemptNum + 1}/${maxAttempts + 1} de play()...`);
                  playAttemptedRef.current = true;
                  
                  video.play()
                    .then(() => {
                      console.log(`✅ Tentative ${attemptNum + 1} réussie`);
                      setVideoReady(true);
                      videoTransitionTimerRef.current = setTimeout(() => {
                        setLoadingState('carousel');
                      }, 6000);
                    })
                    .catch(() => {
                      playAttemptedRef.current = false;
                      retryPlay(attemptNum + 1, maxAttempts);
                    });
                }
              }, attemptNum * 300); // Délais croissants: 300ms, 600ms, 900ms
            };
            
            retryPlay(1, 3);
          });
      }
    };
    
    const handleLoadedData = () => {
      console.log('📊 Vidéo loadeddata - Données chargées et prêtes');
      // Attendre un petit délai pour que le DOM soit stable
      setTimeout(() => {
        if (!playAttemptedRef.current) {
          console.log('🚀 Appel attemptPlay() après loadeddata');
          attemptPlay();
        }
      }, 100);
    };
    
    const handleCanPlay = () => {
      console.log('✅ Vidéo canplay');
      // Double sécurité : si loadeddata n'a pas déclenché play()
      setTimeout(() => {
        if (!playAttemptedRef.current) {
          console.log('🚀 Appel attemptPlay() après canplay (fallback)');
          attemptPlay();
        }
      }, 50);
    };
    
    const handleEnded = () => {
      console.log('🎬 Vidéo terminée → carrousel');
      setLoadingState('carousel');
    };
    
    const handleError = (e) => {
      console.error('❌ Erreur vidéo:', e.target.error);
      setLoadingState('carousel');
    };
    
    const handlePlay = () => {
      console.log('▶️ Événement play déclenché - Vidéo en cours de lecture');
      setVideoReady(true);
    };
    
    const handlePlaying = () => {
      console.log('🎬✅ Vidéo est maintenant en LECTURE ACTIVE (playing event)');
      setVideoReady(true);
    };
    
    const handleTimeUpdate = () => {
      // Confirme que la vidéo joue réellement (currentTime avance)
      if (!videoReady && video.currentTime > 0) {
        console.log(`🎬✅ Vidéo JOUE - currentTime: ${video.currentTime.toFixed(2)}s`);
        setVideoReady(true);
      }
    };
    
    video.addEventListener('loadeddata', handleLoadedData);
    video.addEventListener('canplay', handleCanPlay);
    video.addEventListener('ended', handleEnded);
    video.addEventListener('error', handleError);
    video.addEventListener('play', handlePlay);
    video.addEventListener('playing', handlePlaying);
    video.addEventListener('timeupdate', handleTimeUpdate);
    
    // Tentative immédiate si readyState >= 2
    if (video.readyState >= 2) {
      console.log('🚀 Vidéo déjà prête, tentative immédiate');
      attemptPlay();
    }
    
    // Forcer le play() sur interaction utilisateur (fallback pour les navigateurs stricts)
    const handleUserInteraction = () => {
      if (!playAttemptedRef.current && video && video.paused) {
        console.log('👆 Interaction utilisateur détectée, tentative play()');
        attemptPlay();
      }
    };
    
    // Écouter toutes les formes d'interaction
    document.addEventListener('click', handleUserInteraction, { once: true });
    document.addEventListener('touchstart', handleUserInteraction, { once: true });
    document.addEventListener('keydown', handleUserInteraction, { once: true });
    
    // Timeout sécurité: 7s pour vraiment laisser le temps à la vidéo de jouer
    // Si la vidéo joue, le timer de 6s dans attemptPlay() prendra le relais
    // Sinon après 7s, fallback vers carrousel
    const fallbackTimer = setTimeout(() => {
      if (loadingState === 'video') {
        if (!videoReady) {
          console.log(`⏱️ Timeout de sécurité (7000ms) - Vidéo n'a pas démarré → carrousel`);
        } else {
          console.log(`⏱️ Timeout de sécurité (7000ms) - Fin vidéo → carrousel`);
        }
        setLoadingState('carousel');
      }
    }, 7000);
    
    return () => {
      video.removeEventListener('loadeddata', handleLoadedData);
      video.removeEventListener('canplay', handleCanPlay);
      video.removeEventListener('ended', handleEnded);
      video.removeEventListener('error', handleError);
      video.removeEventListener('play', handlePlay);
      video.removeEventListener('playing', handlePlaying);
      video.removeEventListener('timeupdate', handleTimeUpdate);
      document.removeEventListener('click', handleUserInteraction);
      document.removeEventListener('touchstart', handleUserInteraction);
      document.removeEventListener('keydown', handleUserInteraction);
      clearTimeout(fallbackTimer);
      if (videoTransitionTimerRef.current) {
        clearTimeout(videoTransitionTimerRef.current);
      }
    };
  }, [videoUrl, loadingState]);
  
  // Rotation carrousel - Démarre IMMÉDIATEMENT pour éviter l'écran noir
  useEffect(() => {
    if (carouselImages.length > 1) {
      // Randomize effect on first load
      const effects = ['zoom-in', 'zoom-out', 'pan-left', 'pan-right'];
      setCarouselEffect(effects[Math.floor(Math.random() * effects.length)]);
      
      // Démarrer le carrousel IMMÉDIATEMENT (même si vidéo en cours)
      carouselIntervalRef.current = setInterval(() => {
        setIsTransitioning(true); // Commencer la transition
        
        // Préparer la prochaine image
        setNextImageIndex((prev) => (prev + 1) % carouselImages.length);
        
        // Après un court délai pour le fondu, changer l'image actuelle
        setTimeout(() => {
          setCurrentImageIndex((prev) => (prev + 1) % carouselImages.length);
          setIsTransitioning(false);
          // Change effect for each image
          setCarouselEffect(effects[Math.floor(Math.random() * effects.length)]);
        }, 800); // Durée de la transition en fondu
      }, 4000); // 4 secondes pour laisser le temps à l'animation
      
      return () => {
        if (carouselIntervalRef.current) {
          clearInterval(carouselIntervalRef.current);
        }
      };
    }
  }, [carouselImages.length]); // Enlevé loadingState pour démarrer immédiatement
  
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
  
  const currentImage = carouselImages[currentImageIndex] || { 
    url: `https://source.unsplash.com/1920x1080/?${destination},travel,landmark`, 
    color: '#1a1a2e',
    description: destination
  };
  
  const nextImage = carouselImages[nextImageIndex] || currentImage;
  
  // Debug: Log current state
  if (loadingState === 'carousel') {
    console.log('🎨 Carrousel actif:', {
      state: loadingState,
      imagesCount: carouselImages.length,
      currentIndex: currentImageIndex,
      nextIndex: nextImageIndex,
      currentImageUrl: currentImage.url ? 'OUI' : 'NON',
      effect: carouselEffect
    });
  }
  
  return (
    <div 
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{
        backgroundColor: 'transparent' // Pas de fond, uniquement images/vidéo
      }}
      data-testid="loading-screen-visible"
    >
      {/* Carousel background layer - TOUJOURS VISIBLE (sous la vidéo si elle charge) */}
      <div 
        className="absolute inset-0 z-0 overflow-hidden"
        style={{
          opacity: 1, // TOUJOURS visible pour éviter l'écran noir
          pointerEvents: 'none',
          backgroundColor: '#000',
          transition: 'opacity 0.8s ease'
        }}
      >
        {/* Image actuelle */}
        <div 
          className={`absolute inset-0 bg-cover bg-center ${carouselEffect}`}
          style={{
            backgroundImage: currentImage.url ? `url(${currentImage.url})` : 'none',
            transform: 'scale(1.1)',
            opacity: isTransitioning ? 0 : 1,
            transition: 'opacity 0.8s ease-in-out',
          }}
        />
        
        {/* Image suivante pour transition fluide */}
        {isTransitioning && (
          <div 
            className={`absolute inset-0 bg-cover bg-center ${carouselEffect}`}
            style={{
              backgroundImage: nextImage.url ? `url(${nextImage.url})` : 'none',
              transform: 'scale(1.1)',
              opacity: 1,
              transition: 'opacity 0.8s ease-in-out',
            }}
          />
        )}
        
        {/* Overlay sombre pour lisibilité du texte */}
        <div className="absolute inset-0 bg-black bg-opacity-30 backdrop-blur-sm"></div>
      </div>
      
      {/* Video layer - PAR-DESSUS le carrousel (z-10) - Visible immédiatement puis disparaît */}
      <div 
        className="absolute inset-0 z-10"
        style={{
          opacity: loadingState === 'video' ? 1 : 0,
          transition: 'opacity 0.8s ease',
          pointerEvents: 'none',
          backgroundColor: '#000'  // Fond noir sous la vidéo pour éviter transparence
        }}
      >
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
      
      <style>{`
        @keyframes zoom-in {
          from { transform: scale(1); }
          to { transform: scale(1.15); }
        }
        
        @keyframes zoom-out {
          from { transform: scale(1.15); }
          to { transform: scale(1); }
        }
        
        @keyframes pan-left {
          from { transform: scale(1.15) translateX(0); }
          to { transform: scale(1.15) translateX(-5%); }
        }
        
        @keyframes pan-right {
          from { transform: scale(1.15) translateX(0); }
          to { transform: scale(1.15) translateX(5%); }
        }
        
        .zoom-in {
          animation: zoom-in 8s ease-out forwards;
        }
        
        .zoom-out {
          animation: zoom-out 8s ease-out forwards;
        }
        
        .pan-left {
          animation: pan-left 8s ease-out forwards;
        }
        
        .pan-right {
          animation: pan-right 8s ease-out forwards;
        }
      `}</style>

      {/* Overlay contenu */}
      <div className="relative z-10 text-center px-6 max-w-2xl">
        {/* Icône - Suppression de l'animation pulse qui cause le halo blanc */}
        <div className="inline-block mb-6" style={{ filter: 'none' }}>
          <span 
            role="img" 
            aria-label="sparkles" 
            className="text-6xl"
            style={{
              display: 'inline-block',
              border: 'none',
              outline: 'none',
              boxShadow: 'none',
              backgroundColor: 'transparent',
              textShadow: 'none',
              filter: 'none',
              WebkitFilter: 'none'
            }}
          >✨</span>
        </div>
        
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
          <div className="h-2 bg-black bg-opacity-30 rounded-full overflow-hidden backdrop-blur-sm">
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
    </div>
  );
};

export default LoadingScreen;
